"""Massachusetts EOHLC ADU Tracker municipality file: fetch, then compute the 2025 count and reporting share.

- `fetch` tries the official mass.gov file first. mass.gov answers scripts with HTTP 403, so the build falls back
  to the copy rehosted in this repository (owner decision 2026-12-10, 18:31 UTC: rehost Massachusetts), read by
  script and checked against its recorded SHA-256. Nothing is done to get around the block.
- `count_2025`: ADU building permits approved in 2025 (column Approved_25) summed over the towns that answered
  (Source_25 = "End-of-year" or "Mid-year"): 1,230 in 294 towns.
- `reporting_share_2025`: one-unit detached homes (ACS 2020-2024 B25024_002) in the towns that answered, with
  the mid-year-only towns at half weight (they cover January-June), divided by all of Massachusetts' (AQ-064):
  0.7208 + 0.5 x 0.1764 = 0.8090.
"""
from __future__ import annotations

import hashlib
import json
import re
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
FILENAME = "ADUSurvey2026Midyear_DownloadableComposite.csv"
URL = "https://www.mass.gov/files/csv/2026-08/" + FILENAME
REHOSTED = ROOT / "reference" / "rehosted" / "ma" / FILENAME
UA = "missing-middleware-research/1.0 (public data)"
STATE_FIPS = "25"
ANSWERED = ("End-of-year", "Mid-year")


def _check_rehosted(path: Path = REHOSTED) -> str:
    meta = json.loads(path.with_name(path.name + ".meta.json").read_text())
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != meta["sha256"]:
        raise ValueError(f"{path.name}: sha256 {got} does not match the recorded {meta['sha256']}")
    return got


def fetch(raw_dir: Path, log=print) -> tuple[Path, str]:
    """Official file if mass.gov serves it to a script; otherwise the rehosted copy. Returns (path, how)."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    try:
        req = urllib.request.Request(URL, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r:
            body = r.read()
        if not body.lstrip(b"\xef\xbb\xbf").startswith(b"muni_id,"):
            raise ValueError("mass.gov did not return the tracker CSV")
        p = raw_dir / FILENAME
        p.write_bytes(body)
        log(f"Massachusetts: fetched {URL}")
        return p, "official"
    except (urllib.error.URLError, ValueError, TimeoutError) as e:
        log(f"Massachusetts: official file not served to scripts ({e}); using the rehosted copy")
        _check_rehosted()
        return REHOSTED, "rehosted"


def read(path: Path) -> pd.DataFrame:
    d = pd.read_csv(path, dtype=str, encoding="utf-8-sig")
    d["Approved_25"] = pd.to_numeric(d["Approved_25"], errors="coerce")
    return d


def count_2025(path: Path) -> dict:
    d = read(path)
    ans = d[d["Source_25"].isin(ANSWERED)]
    if ans["Approved_25"].isna().any():
        raise ValueError("Massachusetts: a town that answered has no Approved_25 value")
    return dict(count=int(ans["Approved_25"].sum()), towns=len(ans),
                full_year=int(d["Source_25"].eq("End-of-year").sum()), mid_year=int(d["Source_25"].eq("Mid-year").sum()),
                towns_total=len(d))


def _norm(name: str) -> str:
    n = re.sub(r" (town|city|Town city|city of)$", "", name.strip())
    return re.sub(r"[^a-z]", "", n.lower())


def town_homes(gazetteer_cousubs_zip: Path, b25024: Path) -> tuple[dict[str, float], float]:
    """One-unit detached homes by Massachusetts town (county subdivision, Gazetteer name) and for the state."""
    names: dict[str, str] = {}
    with zipfile.ZipFile(gazetteer_cousubs_zip) as z, z.open(z.namelist()[0]) as f:
        header = f.readline().decode("utf-8").rstrip("\r\n").split("\t")
        iu, ig, iname = header.index("USPS"), header.index("GEOID"), header.index("NAME")
        for raw in f:
            p = raw.decode("utf-8").rstrip("\r\n").split("\t")
            if p[iu] == "MA" and "not defined" not in p[iname]:
                names[p[ig]] = _norm(p[iname])
    homes: dict[str, float] = {}
    state = None
    with open(b25024, encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split("|")
        k = header.index("B25024_E002")
        for line in f:
            if line.startswith(f"0400000US{STATE_FIPS}|"):
                state = float(line.split("|")[k])
            elif line.startswith(f"0600000US{STATE_FIPS}"):
                p = line.rstrip("\n").split("|")
                gid = p[0][9:]
                if gid in names:
                    homes[names[gid]] = homes.get(names[gid], 0.0) + float(p[k])
    if state is None:
        raise ValueError("Massachusetts homes: state row not found")
    return homes, state


def reporting_share_2025(path: Path, gazetteer_cousubs_zip: Path, b25024: Path) -> dict:
    d = read(path)
    homes, state = town_homes(gazetteer_cousubs_zip, b25024)
    keys = d["muni_name"].map(_norm)
    missing = sorted(set(d.loc[~keys.isin(homes.keys()), "muni_name"]))
    if missing:
        raise ValueError(f"Massachusetts towns not matched to the Gazetteer: {missing}")
    h = keys.map(homes)
    full = float(h[d["Source_25"].eq("End-of-year")].sum()) / state
    mid = float(h[d["Source_25"].eq("Mid-year")].sum()) / state
    return dict(share=full + 0.5 * mid, full_year_share=full, mid_year_share=mid, homes_state=state)
