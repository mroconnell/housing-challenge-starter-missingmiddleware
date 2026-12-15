"""Download the raw public inputs for middle housing Test 1 (docs/middle/TEST_PLAN_LOCKED.md; rebuild steps in
docs/REBUILD.md). No API key.

    uv run python scripts/fetch_middle_inputs.py            # skips files already on disk
    uv run python scripts/fetch_middle_inputs.py --force    # downloads again
    uv run python scripts/fetch_middle_inputs.py --verify   # downloads nothing; checks files against the logged sha256

Writes, each folder with a _downloads.json log (url, access date, bytes, sha256, licence):
  - data/raw/census_bps_place_us/{ne,mw,so,we}{2012..2025}a.txt  Census Building Permits Survey, place files, all
    four Census regions (U.S. Census Bureau, public domain). The parking study reads the same files.
  - data/raw/census_county_adjacency/county_adjacency2023.txt  Census county adjacency file, 2023 (public domain).

Census files are re-issued now and then; --verify shows whether a fresh download still matches the logged checksum.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from missing_middleware.paths import RAW  # noqa: E402

BPS_DIR = RAW / "census_bps_place_us"
ADJ_DIR = RAW / "census_county_adjacency"
REGIONS = {"ne": "Northeast%20Region", "mw": "Midwest%20Region", "so": "South%20Region", "we": "West%20Region"}
BPS_YEARS = range(2012, 2026)
ADJ_URL = "https://www2.census.gov/geo/docs/reference/county_adjacency/county_adjacency2023.txt"
LICENCE = "Public domain (U.S. Census Bureau)"
UA = {"User-Agent": "missing-middleware-research/1.0 (public data)"}


def bps_targets(years=BPS_YEARS) -> list[tuple[Path, str]]:
    return [(BPS_DIR / f"{r}{y}a.txt", f"https://www2.census.gov/econ/bps/Place/{folder}/{r}{y}a.txt")
            for r, folder in REGIONS.items() for y in years]


def adjacency_targets() -> list[tuple[Path, str]]:
    return [(ADJ_DIR / "county_adjacency2023.txt", ADJ_URL)]


def fetch(targets: list[tuple[Path, str]], force: bool = False) -> int:
    """Download each (file, url) not already on disk; log url, date, bytes, sha256 and licence. Returns files written."""
    n = 0
    by_dir: dict[Path, list[tuple[Path, str]]] = {}
    for f, url in targets:
        by_dir.setdefault(f.parent, []).append((f, url))
    for d, items in by_dir.items():
        d.mkdir(parents=True, exist_ok=True)
        log_path = d / "_downloads.json"
        log = json.loads(log_path.read_text()) if log_path.exists() else {}
        for f, url in items:
            if f.exists() and f.stat().st_size and not force:
                continue
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
            f.write_bytes(data)
            log[f.name] = {**log.get(f.name, {}), "accessed": dt.date.today().isoformat(), "bytes": len(data),
                           "sha256": hashlib.sha256(data).hexdigest(), "url": url, "licence": LICENCE}
            n += 1
        log_path.write_text(json.dumps(dict(sorted(log.items())), indent=2) + "\n")
    return n


def verify(targets: list[tuple[Path, str]]) -> list[str]:
    """Problems found: missing files, files not in the log, and checksum mismatches."""
    bad = []
    logs: dict[Path, dict] = {}
    for f, _ in targets:
        lp = f.parent / "_downloads.json"
        if lp not in logs:
            logs[lp] = json.loads(lp.read_text()) if lp.exists() else {}
        if not f.exists():
            bad.append(f"missing: {f}")
            continue
        want = logs[lp].get(f.name, {}).get("sha256")
        if not want:
            bad.append(f"not in log: {f}")
        elif hashlib.sha256(f.read_bytes()).hexdigest() != want:
            bad.append(f"checksum differs from log: {f}")
    return bad


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--force", action="store_true", help="download again even if the file is on disk")
    ap.add_argument("--verify", action="store_true", help="download nothing; check files against the logged sha256")
    a = ap.parse_args(argv)
    targets = bps_targets() + adjacency_targets()
    if a.verify:
        bad = verify(targets)
        print("\n".join(bad) if bad else f"all {len(targets)} files match their logged checksums")
        return 1 if bad else 0
    print(f"wrote {fetch(targets, a.force)} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
