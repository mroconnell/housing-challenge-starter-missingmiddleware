"""Fetch the Maine and Utah ADU source PDFs from their official URLs and read the model's counts from them.

The ADU model may only use data fetched by code. This module downloads the two states' reports from the
publishers (robots.txt allows both hosts), records url / accessed date / bytes / sha256 in
raw_dir/_downloads.json, and runs the existing parsers on the fresh files:

* Maine: missing_middleware/comparison/maine_moca.read_2025 (MOCA 2025 Statewide Housing Data Collection).
* Utah: scripts/extract_ut_mih_adu.py (2023-2025 Moderate Income Housing report PDFs), then
  statewide_states.ut_reporting_lists / ut_reporting_share for the reporting shares.

The parsers were written for the former rehosted copies; their checksums stay in reference/source_checksums/me, /ut, checked against a
.meta.json sidecar. Here that check is swapped for one against raw_dir/_downloads.json, so no sidecar files
are needed and the parser code is not changed.

Suggested raw dirs: data/raw/statewide_states/me and data/raw/statewide_states/ut.
Text extraction needs poppler's pdftotext (a system tool).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import importlib.util
import json
import tempfile
import urllib.request
from contextlib import contextmanager
from pathlib import Path
from unittest import mock

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
UA = "missing-middleware-research/1.0 (public data)"

MAINE_URL = ("https://mobile.maine.gov/moca/sites/maine.gov.moca/files/"
             "2025%20Statewide%20Housing%20Data%20Collection%20Results%20Summary%20FINAL.pdf")
MAINE_FILE = "me_2025_housing_data_summary.pdf"
UTAH_URLS = {
    2023: "https://housing.utah.gov/wp-content/uploads/2023-Submitted-MIH-Reports_FINAL.pdf",
    2024: "https://housing.utah.gov/wp-content/uploads/2024-Submitted-MIH-Reports.pdf",
    2025: "https://housing.utah.gov/wp-content/uploads/2025-Submitted-MIH-Reports-COMPLETE-COMBINED.pdf",
}
UTAH_FILES = {y: f"mih_{y}_combined.pdf" for y in UTAH_URLS}

DEFAULT_ME_DIR = ROOT / "data" / "raw" / "statewide_states" / "me"
DEFAULT_UT_DIR = ROOT / "data" / "raw" / "statewide_states" / "ut"
DEFAULT_GAZETTEER = ROOT / "data" / "raw" / "census_gazetteer_2024" / "2024_Gaz_place_national.zip"
DEFAULT_B25024 = ROOT / "data" / "raw" / "census_acs5_2024_tbsf" / "acsdt5y2024-b25024.dat"


# ---------------------------------------------------------------------------------------------
# Download and record (after other_cities._get / _record)
# ---------------------------------------------------------------------------------------------
def _get(url: str, timeout: int = 600) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _record(folder: Path, name: str, url: str, extra: dict | None = None) -> None:
    """Add or replace `name` in folder/_downloads.json. Keeps the file's existing layout: a dict keyed by file
    name (other_cities.py) or a list of {"file": ...} entries (the older data/raw/statewide_states manifests)."""
    man_path = folder / "_downloads.json"
    man = json.loads(man_path.read_text()) if man_path.exists() else {}
    p = folder / name
    entry = {"url": url, "accessed": dt.date.today().isoformat(), "bytes": p.stat().st_size,
             "sha256": _sha256(p), **(extra or {})}
    if isinstance(man, list):
        man = [e for e in man if e.get("file") != name] + [{"file": name, **entry}]
        man_path.write_text(json.dumps(man, indent=1))
    else:
        man[name] = entry
        man_path.write_text(json.dumps(man, indent=2, sort_keys=True))


def _manifest_entry(folder: Path, name: str) -> dict:
    man_path = folder / "_downloads.json"
    if not man_path.exists():
        raise FileNotFoundError(f"{man_path} missing: run the fetch first")
    man = json.loads(man_path.read_text())
    entry = man.get(name) if isinstance(man, dict) else next((e for e in man if e.get("file") == name), None)
    if entry is None:
        raise KeyError(f"{name} not recorded in {man_path}")
    return entry


def check_against_manifest(folder: Path, name: str) -> str:
    """sha256 of folder/name; raises unless it equals the one recorded at download."""
    got = _sha256(folder / name)
    want = _manifest_entry(folder, name)["sha256"]
    if got != want:
        raise ValueError(f"{name}: sha256 {got} does not match _downloads.json ({want})")
    return got


def _fetch(folder: Path, name: str, url: str, log=print) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    log(f"fetching {url}")
    data = _get(url)
    if not data.startswith(b"%PDF"):
        raise ValueError(f"{url}: response is not a PDF")
    path = folder / name
    path.write_bytes(data)
    _record(folder, name, url, {"license": "public government report (fetched, not rehosted)"})
    return path


def fetch_maine(raw_dir: Path = DEFAULT_ME_DIR, log=print) -> Path:
    return _fetch(Path(raw_dir), MAINE_FILE, MAINE_URL, log)


def fetch_utah(raw_dir: Path = DEFAULT_UT_DIR, log=print) -> dict[int, Path]:
    return {y: _fetch(Path(raw_dir), UTAH_FILES[y], u, log) for y, u in UTAH_URLS.items()}


# ---------------------------------------------------------------------------------------------
# Parse with the existing parsers
# ---------------------------------------------------------------------------------------------
def maine_count(raw_dir: Path = DEFAULT_ME_DIR) -> dict:
    """maine_moca.read_2025 on raw_dir's PDF: {municipalities, adus, population_share}."""
    from missing_middleware.comparison import maine_moca
    raw_dir = Path(raw_dir)
    with mock.patch.object(maine_moca, "check_sha256", lambda pdf: check_against_manifest(raw_dir, MAINE_FILE)):
        return maine_moca.read_2025(raw_dir / MAINE_FILE)


def _load_ut_extractor():
    spec = importlib.util.spec_from_file_location("extract_ut_mih_adu", ROOT / "scripts" / "extract_ut_mih_adu.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@contextmanager
def _ut_extracts(raw_dir: Path):
    """Run scripts/extract_ut_mih_adu.py's build() on raw_dir's PDFs; yield a temp dir holding both extracts."""
    ex = _load_ut_extractor()
    raw_dir = Path(raw_dir)
    pdfs = {y: raw_dir / n for y, n in UTAH_FILES.items()}

    def check():
        for n in UTAH_FILES.values():
            check_against_manifest(raw_dir, n)

    with mock.patch.object(ex, "PDFS", pdfs), mock.patch.object(ex, "check_pdfs", check):
        files = ex.build()
    with tempfile.TemporaryDirectory(prefix="ut_mih_fresh_") as d:
        for name, text in files.items():
            (Path(d) / name).write_bytes(text.encode("utf-8"))
        yield Path(d)


def _ut_counts_from(ext_dir: Path) -> dict[int, int]:
    """Summed ADU building-permit answers, with the exclusions of statewide_states.ut_reporting_lists
    (the 2023 "Amendment" re-submission; Cedar Hills 2025, a typo)."""
    j = json.loads((ext_dir / "ut_mih_2023_adu_extracted.json").read_text())
    c = pd.read_csv(ext_dir / "ut_mih_adu_building_permits_2024_2025_extracted.csv")
    return {2023: int(sum(x["bp_num"] for x in j
                          if x["bp_num"] is not None and not x["juris"].startswith("Amendment"))),
            2024: int(c["bp_2024"].sum()),
            2025: int(c.loc[~c["juris"].str.startswith("Cedar Hills"), "bp_2025"].sum())}


def utah_counts(raw_dir: Path = DEFAULT_UT_DIR, gazetteer_zip: Path | None = DEFAULT_GAZETTEER,
                b25024: Path | None = DEFAULT_B25024) -> dict:
    """{"counts": {year: ADU permits}, "shares": DataFrame from ut_reporting_share (None without ACS files),
    "extracts_match_rehosted": list of differences from the recorded extract checksums (empty = same)}."""
    from missing_middleware.comparison import statewide_states as ss
    with _ut_extracts(raw_dir) as ext_dir:
        counts = _ut_counts_from(ext_dir)
        shares = None
        if gazetteer_zip is not None and b25024 is not None and Path(gazetteer_zip).exists() and Path(b25024).exists():
            shares = ss.ut_reporting_share(ext_dir, Path(gazetteer_zip), Path(b25024))
        ex = _load_ut_extractor()
        # read_bytes, not read_text: the CSV has \r\n line ends that read_text would translate
        diffs = ex.compare({n: (ext_dir / n).read_bytes().decode("utf-8") for n in
                            (ex.JSON_NAME, ex.CSV_NAME)})
    return {"counts": counts, "shares": shares, "extracts_match_rehosted": diffs}


def compare_with_rehosted(me_dir: Path = DEFAULT_ME_DIR, ut_dir: Path = DEFAULT_UT_DIR) -> dict[str, bool]:
    """{file name: fetched sha256 == reference/source_checksums .meta.json sha256}."""
    out = {}
    for folder, sub, name in [(me_dir, "me", MAINE_FILE)] + [(ut_dir, "ut", n) for n in UTAH_FILES.values()]:
        meta = json.loads((ROOT / "reference" / "source_checksums" / sub / (name + ".meta.json")).read_text())
        out[name] = _sha256(Path(folder) / name) == meta["sha256"]
    return out


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Fetch Maine/Utah ADU PDFs and read the counts")
    ap.add_argument("--me-dir", type=Path, default=DEFAULT_ME_DIR)
    ap.add_argument("--ut-dir", type=Path, default=DEFAULT_UT_DIR)
    ap.add_argument("--no-fetch", action="store_true", help="parse files already in the dirs")
    a = ap.parse_args()
    if not a.no_fetch:
        fetch_maine(a.me_dir)
        fetch_utah(a.ut_dir)
    print("same bytes as rehosted:", compare_with_rehosted(a.me_dir, a.ut_dir))
    print("Maine:", maine_count(a.me_dir))
    u = utah_counts(a.ut_dir)
    print("Utah counts:", u["counts"])
    print("Utah extracts vs rehosted:", u["extracts_match_rehosted"] or "identical")
    if u["shares"] is not None:
        print(u["shares"].to_string(index=False))
