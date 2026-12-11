"""ACS 5-year B25034 newest year-built group (estimate and margin) for every place and county subdivision, releases
2015-2019 and 2024 (docs/shared/BASELINE_ACS_GATE_PLAN.md). Needs CENSUS_API_KEY.

    uv run python scripts/fetch_acs_gate_b25034.py
Writes data/raw/acs_gate_b25034/b25034_{release}_{place|cousub}.csv (cached; re-run skips files present).
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.request
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from missing_middleware.paths import RAW  # noqa: E402

OUT = RAW / "acs_gate_b25034"
RELEASES = (2015, 2016, 2017, 2018, 2019, 2024)
STATES = ["01", "02", "04", "05", "06", "08", "09", "10", "11", "12", "13", "15", "16", "17", "18", "19", "20", "21",
          "22", "23", "24", "25", "26", "27", "28", "29", "30", "31", "32", "33", "34", "35", "36", "37", "38", "39",
          "40", "41", "42", "44", "45", "46", "47", "48", "49", "50", "51", "53", "54", "55", "56"]


def get(url: str) -> list:
    for k in range(5):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return json.load(r)
        except Exception:  # noqa: BLE001
            time.sleep(2 ** k)
    raise RuntimeError(url.split("&key=")[0])


def main() -> None:
    key = os.environ.get("CENSUS_API_KEY", "")
    if not key:
        raise SystemExit("CENSUS_API_KEY is not set")
    OUT.mkdir(parents=True, exist_ok=True)
    for y in RELEASES:
        base = f"https://api.census.gov/data/{y}/acs/acs5?get=NAME,B25034_002E,B25034_002M&key={key}"
        lab = get(f"https://api.census.gov/data/{y}/acs/acs5/variables/B25034_002E.json")["label"]
        for geo, f in (("place", "place:*"), ("cousub", "county%20subdivision:*")):
            p = OUT / f"b25034_{y}_{geo}.csv"
            if p.exists():
                continue
            rows = []
            for st in STATES:
                d = get(f"{base}&for={f}&in=state:{st}" + ("&in=county:*" if geo == "cousub" else ""))
                rows.append(pd.DataFrame(d[1:], columns=d[0]))
            a = pd.concat(rows, ignore_index=True).assign(release=y, newest_group=lab)
            a.to_csv(p, index=False)
            print(y, geo, len(a), lab)


if __name__ == "__main__":
    main()
