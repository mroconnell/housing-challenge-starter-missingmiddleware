"""Fetch the ACS 2020-2024 tables behind the 20 place variables for county subdivisions (towns) in Maine,
Massachusetts, Rhode Island, Utah and Vermont (docs/adu/PLACE_VARIABLES_PLAN.md). Places, counties, states and
Wisconsin towns are already cached by scripts/build_adu_predictive_panel.py --fetch; this adds only the towns.

    set -a; source .env; set +a      # CENSUS_API_KEY, never written to any file or log
    uv run python scripts/fetch_adu_place_variables.py

Writes data/raw/acs_api_adu/acs/<TABLE>_<chunk>_cousub<FIPS>.json (git-ignored) and records each URL without the
key in that folder's _downloads.json.
"""
from __future__ import annotations

import os
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import build_adu_predictive_panel as bp  # noqa: E402

STATES = ("23", "25", "44", "49", "50")
TABLES = ("B25032 B25041 B25018 B25034 B25001 B25064 B25077 B25070 B25002 B11007 B11016 B11005 B15002 B25081 "
          "B25088 B19001 B25024 B25044 B19013").split()


def main():
    key = os.environ.get("CENSUS_API_KEY")
    if not key:
        raise SystemExit("CENSUS_API_KEY is not set (run: set -a; source .env; set +a)")
    folder = bp.ADIR / "acs"
    n_new = 0
    for t in TABLES:
        vs = bp.table_vars(t)
        for i in range(0, len(vs), 48):
            chunk = vs[i:i + 48]
            for st in STATES:
                name = f"{t}_{i // 48}_cousub{st}.json"
                q = {"get": ",".join(chunk), "for": "county subdivision:*", "in": f"state:{st}"}
                url = f"{bp.API}?{urllib.parse.urlencode(q, safe=':*,')}"
                path = folder / name
                if not (path.exists() and path.stat().st_size > 0):
                    path.write_bytes(bp._get(f"{url}&key={key}"))
                    n_new += 1
                bp._record(folder, name, url, {"dataset": "ACS 2020-2024 5-year detailed tables (Census Data API)",
                                               "license": "Public domain (17 U.S.C. 105); Census API terms of service"})
    print(f"fetched {n_new} new files")


if __name__ == "__main__":
    main()
