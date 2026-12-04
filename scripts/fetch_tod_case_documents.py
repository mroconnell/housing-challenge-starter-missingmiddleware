"""Fetch the reform documents and the Austin reform map for two of the 11 TOD district places (Austin 2009,
Chicago 2015/2022), and list the documents that are cited but cannot be fetched by script. Closes gap 1 of the 2026-12-04 rules check (audit/tod_contest_rules_check_2026-12-04.md).

    uv run python scripts/fetch_tod_case_documents.py            # skips files already on disk
    uv run python scripts/fetch_tod_case_documents.py --force    # downloads again
    uv run python scripts/fetch_tod_case_documents.py --verify   # downloads nothing; checks files against the log

Writes data/raw/tod_case_documents/ (git-ignored) with manifest.json (url, access date, bytes, sha256, licence):
  - austin/regulating_plan_subdistricts.geojson  City of Austin regulating-plan subdistricts for the three 2008-09
    TOD plans (Plaza Saltillo PS, MLK, Lamar/Justin LJ), ArcGIS service PLANNINGCADASTRE_regulating_plan_subdistrict.
    reference/tod_austin_dayone_regulating_plans.geojson is this file; --check-reference compares them feature by
    feature (identical on 2026-12-04: 566 of 566).

The Austin station area plans and regulating plans and the Chicago ordinance summary are cited, not fetched: see
CITED below (`--cited` prints the list).
The Cook County Assessor files for Chicago are fetched by scripts/station_cases/chicago.py fetch(), which logs them in
data/raw/tod_radius_programs/cook/manifest.json.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from missing_middleware.paths import RAW, REFERENCE  # noqa: E402

OUT = RAW / "tod_case_documents"
UA = {"User-Agent": "missing-middleware-research/1.0 (public data)"}
AUSTIN_LIC = "City of Austin open data: public domain unless noted, attribution asked (terms read 2026-12-04)"

AUSTIN_MAP_URL = ("https://services.arcgis.com/0L95CJ0VTaxqcmED/arcgis/rest/services/PLANNINGCADASTRE_regulating_plan_subdistrict/"
                  "FeatureServer/0/query?" + urllib.parse.urlencode({
                      "where": "PLAN_NAME IN ('PS','MLK','LJ')",
                      "outFields": "PLAN_NAME,SUBDISTRICT_MAP,MAX_HEIGHT_BY_RIGHT,MAX_FAR_BY_RIGHT,MAXIMUM_DENSITY",
                      "returnGeometry": "true", "outSR": "4326", "f": "geojson", "orderByFields": "OBJECTID"}))
DOCS = [  # fetched: (folder, file name, url, licence)
    ("austin", "regulating_plan_subdistricts.geojson", AUSTIN_MAP_URL, AUSTIN_LIC),
]
# Cited, not fetched: both cities' document hosts (austin.widen.net, chicago.gov) refuse scripted downloads (HTTP 403,
# 2026-12-04), and no number is read from these files. They are the sources of hand-coded facts (owner decision D6): adoption
# dates, subdistrict names and bonus rules. Links from austintexas.gov/planning/transit-oriented-development-tod.
W = "https://austin.widen.net/view/pdf/"
CITED = [
    ("Plaza Saltillo TOD Station Area Plan (adopted Dec 2008)", W + "ylswjv1ix9/Plaza_Saltillo_Final_SAP_Lo_Res.pdf"),
    ("MLK Jr. Blvd. TOD Station Area Plan (2009)", W + "yxglvrwzi0/MLK_Jr._Blvd._Final_SAP_Low_Res.pdf"),
    ("Lamar Blvd./Justin Lane TOD Station Area Plan (2008)", W + "sbcnnkv6u0/Lamar-Justin_Final_SAP_Lo_Res.pdf"),
    ("Plaza Saltillo TOD Regulating Plan (current)", W + "ulzhc3fkxb/SaltilloRegPlan_June2023.pdf"),
    ("MLK Jr. Blvd. TOD Regulating Plan (current)", W + "spwqfatnkv/mlk_regplan_revised_1.pdf"),
    ("Lamar Blvd./Justin Lane TOD Regulating Plan (current)", W + "4iwx120vgq/Lamar-Justin-Regulating-Plan.pdf"),
    ("Chicago Connected Communities ordinance, the City's two-page summary (2022; owner's copy sha256 "
     "032de78b68c72c3c9303272878970584b34a0216d0720d7a8b2aa5514aed3e4f, 299,717 bytes)",
     "https://www.chicago.gov/content/dam/city/sites/etod/Pdfs/Connected-Communities-Ordinance.pdf"),
]


def targets() -> list[tuple[Path, str, str]]:
    return [(OUT / folder / name, url, lic) for folder, name, url, lic in DOCS]


def manifest() -> dict:
    p = OUT / "manifest.json"
    return json.loads(p.read_text()) if p.exists() else {"source_id": "tod_case_documents", "files": {}}


def key(path: Path) -> str:
    return path.relative_to(OUT).as_posix()


def looks_right(path: Path, data: bytes) -> bool:
    """A saved error page is not a document: PDFs must start with %PDF, GeoJSON must parse with features."""
    if path.suffix == ".pdf":
        return data[:4] == b"%PDF"
    try:
        return len(json.loads(data).get("features", [])) > 0
    except ValueError:
        return False


def fetch(force: bool = False) -> list[str]:
    m, bad = manifest(), []
    for path, url, lic in targets():
        if path.exists() and not force:
            continue
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
                data = r.read()
        except OSError as e:
            bad.append(f"{key(path)}: {e}")
            continue
        if not looks_right(path, data):
            bad.append(f"{key(path)}: the server did not return a {path.suffix[1:]} file")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        m["files"][key(path)] = {"url": url, "accessed_utc": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                                 "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "licence": lic}
        print(f"  {key(path)}: {len(data):,} bytes")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "manifest.json").write_text(json.dumps(m, indent=1) + "\n")
    return bad


def verify() -> list[str]:
    m, bad = manifest()["files"], []
    for path, _, _ in targets():
        if not path.exists():
            bad.append(f"{key(path)}: missing")
        elif key(path) not in m:
            bad.append(f"{key(path)}: not in the manifest")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != m[key(path)]["sha256"]:
            bad.append(f"{key(path)}: sha256 differs from the log")
    return bad


def same_features(a: dict, b: dict) -> bool:
    norm = lambda d: sorted(json.dumps({"type": f["type"], "geometry": f["geometry"], "properties": f["properties"]},  # noqa: E731
                                       sort_keys=True) for f in d["features"])
    return norm(a) == norm(b)


def check_reference() -> bool:
    got = json.loads((OUT / "austin" / "regulating_plan_subdistricts.geojson").read_text())
    ref = json.loads((REFERENCE / "tod_austin_dayone_regulating_plans.geojson").read_text())
    ok = same_features(got, ref)
    print(f"Austin reform map: fetched {len(got['features'])} features, committed {len(ref['features'])}; "
          f"{'identical' if ok else 'DIFFERENT (the city has edited the map since 2026-11-01)'}")
    return ok


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--check-reference", action="store_true", help="compare the Austin map with the committed copy")
    ap.add_argument("--cited", action="store_true", help="print the cited documents and stop")
    a = ap.parse_args(argv)
    if a.cited:
        for name, url in CITED:
            print(f"{name}\n  {url}")
        return 0
    bad = verify() if a.verify else fetch(a.force)
    for b in bad:
        print("  problem:", b)
    ok = not bad
    if a.check_reference or not a.verify:
        ok = check_reference() and ok
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
