"""Wikidata station items (opening year, inception, station class, line) around the TOD stop-table stations, and the
committed snapshot the builds read. Closes gap 5 of the 2026-12-04 rules check for Wikidata.

    uv run python scripts/fetch_tod_wikidata.py --extract   # rewrite reference/tod_wikidata_stations.csv from data/raw
    uv run python scripts/fetch_tod_wikidata.py --fetch     # query Wikidata again (one query a minute), then --extract

Wikidata changes every day, so a new fetch gives today's items. The version the tool's numbers used is the committed
snapshot reference/tod_wikidata_stations.csv (Wikidata, CC0 1.0), one row per query result row, duplicates dropped,
fetched 2026-11-02. scripts/build_tod_stop_extra_traits.py wikidata_items() reads that snapshot.

Query: items with coordinates in the box of the city's stop-table stations widened by 0.01 degrees, that are an
instance of a subclass of station (Q12819564); P1619 opening, P571 inception, P3730 closed, P81 line, P31 class.
New York is split into 3 x 3 tiles (one query times out). The Wisconsin places with no rail or rapid stop
(Shorewood Hills, Sun Prairie, Wauwatosa) are skipped, as in the 2026-11-02 fetch.
Raw results and a manifest (URL, date, bytes, sha256, query) go to data/raw/tod_stop_table/wikidata/ (git-ignored).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from missing_middleware.paths import RAW, REFERENCE  # noqa: E402

OUT = RAW / "tod_stop_table" / "wikidata"
SNAPSHOT = REFERENCE / "tod_wikidata_stations.csv"
STOPS = REFERENCE / "tod_stop_table.csv"
SKIP = ("Shorewood Hills", "Sun Prairie", "Wauwatosa")
LICENCE = "Wikidata CC0 1.0 (https://www.wikidata.org/wiki/Wikidata:Licensing)"
UA = {"User-Agent": "missing-middleware-research/1.0 (housing policy tool; public data)",
      "Accept": "application/sparql-results+json"}
Q = """SELECT ?item ?itemLabel ?coord ?open ?incep ?inst ?instLabel ?line ?lineLabel ?closed ?altLabel WHERE {
  SERVICE wikibase:box { ?item wdt:P625 ?coord . bd:serviceParam wikibase:cornerWest "Point(%f %f)"^^geo:wktLiteral . bd:serviceParam wikibase:cornerEast "Point(%f %f)"^^geo:wktLiteral . }
  ?item wdt:P31 ?inst .
  ?inst wdt:P279* wd:Q12819564 .
  OPTIONAL { ?item wdt:P1619 ?open }
  OPTIONAL { ?item wdt:P571 ?incep }
  OPTIONAL { ?item wdt:P3730 ?closed }
  OPTIONAL { ?item wdt:P81 ?line }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}"""
COLS = ["file", "qid", "label", "lon", "lat", "open", "incep", "closed", "inst", "line"]


def boxes() -> list[tuple[str, tuple[float, float, float, float]]]:
    """(file stem, (west, north, east, south)) per query."""
    T = pd.read_csv(STOPS, usecols=["city", "lon", "lat"], low_memory=False)
    out = []
    for city, g in T.groupby("city"):
        if city in SKIP:
            continue
        w, e, s, n = g.lon.min() - .01, g.lon.max() + .01, g.lat.min() - .01, g.lat.max() + .01
        stem = "wd_" + city.replace(" ", "_").lower()
        if city == "New York":
            xs = [w + (e - w) * i / 3 for i in range(4)]
            ys = [s + (n - s) * i / 3 for i in range(4)]
            out += [(f"{stem}_{3 * i + j + 1}", (xs[i], ys[j + 1], xs[i + 1], ys[j])) for i in range(3) for j in range(3)]
        else:
            out.append((stem, (w, n, e, s)))
    return out


def fetch() -> list[str]:
    OUT.mkdir(parents=True, exist_ok=True)
    mp = OUT / "manifest.json"
    man = json.loads(mp.read_text()) if mp.exists() else {"source_id": "tod_stop_table_wikidata", "files": {}}
    man["fetched_by"] = "scripts/fetch_tod_wikidata.py (one query a minute: Wikidata query service rate limit)"
    failed = []
    for stem, box in boxes():
        q = Q % box
        url = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": q, "format": "json"})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                    b = r.read()
                json.loads(b)
                break
            except (OSError, ValueError) as ex:
                print(f"  {stem}: retry ({ex})", flush=True)
                time.sleep(70)
        else:
            failed.append(stem)
            continue
        (OUT / f"{stem}.json").write_bytes(b)
        man["files"][f"{stem}.json"] = {
            "url": "https://query.wikidata.org/sparql (query text in note)",
            "accessed_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(), "licence": LICENCE,
            "note": "Query: " + q.replace("\n", " ")}
        mp.write_text(json.dumps(man, indent=1) + "\n")
        print(f"  {stem}: {len(json.loads(b)['results']['bindings'])} rows", flush=True)
        time.sleep(65)
    return failed


def extract(raw_dir: Path = OUT) -> pd.DataFrame:
    """One row per query result row with the fields the builds use; exact duplicates dropped, order kept."""
    rows = []
    for f in sorted(raw_dir.glob("wd_*.json")):
        for b in json.loads(f.read_text())["results"]["bindings"]:
            g = lambda k: b.get(k, {}).get("value")  # noqa: E731
            m = re.match(r"Point\((-?[\d.]+) (-?[\d.]+)\)", g("coord") or "")
            if not m:
                continue
            rows.append({"file": f.stem, "qid": g("item").rsplit("/", 1)[-1], "label": g("itemLabel"),
                         "lon": m.group(1), "lat": m.group(2), "open": (g("open") or "")[:4],
                         "incep": (g("incep") or "")[:4], "closed": (g("closed") or "")[:4],
                         "inst": g("instLabel") or "", "line": g("lineLabel") or ""})
    return pd.DataFrame(rows, columns=COLS).drop_duplicates().reset_index(drop=True)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--fetch", action="store_true", help="query Wikidata again (about 25 minutes)")
    ap.add_argument("--extract", action="store_true", help="rewrite the committed snapshot from data/raw")
    a = ap.parse_args(argv)
    if not (a.fetch or a.extract):
        ap.error("give --fetch and/or --extract")
    if a.fetch:
        failed = fetch()
        if failed:
            print("failed:", ", ".join(failed))
            return 1
    D = extract()
    D.to_csv(SNAPSHOT, index=False)
    print(f"wrote {SNAPSHOT.relative_to(ROOT)} ({len(D):,} rows, {D.qid.nunique():,} items)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
