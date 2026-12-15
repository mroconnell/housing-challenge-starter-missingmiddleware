"""Fetch Census 2020 place-code files (st<fips>_<abbr>_place2020.txt).

Read by scripts/build_madison_like.py (data/raw/madison_like/census_place_codes/, via
madison_like.read_place_codes) and by scripts/build_statewide_states.py,
build_adu_predictive_panel.py, run_pooled_regression.py and middle_or_cutoff_mde.py
(data/raw/statewide_states/census_place_codes/). Until this module there was no fetch step.

Two manifest layouts exist and both are kept:
  * statewide_states/census_place_codes/_downloads.json, keyed by file name
    (fetch_place_codes(raw_dir=<that folder>));
  * madison_like/_downloads.json, keyed 'census_place_codes/<file>'
    (fetch_place_codes(raw_dir=<madison_like>/census_place_codes, manifest_dir=<madison_like>)).
Entries follow other_cities._record: url, accessed, bytes, sha256, plus license.
"""
from __future__ import annotations

from pathlib import Path

from missing_middleware.comparison import other_cities as oc
from missing_middleware.comparison.city_demolitions_fetch import _user_agent

BASE = "https://www2.census.gov/geo/docs/reference/codes2020/place/"
LICENSE = "US Census Bureau, public domain"
STATES = {"04": "az", "06": "ca", "08": "co", "23": "me", "30": "mt", "41": "or",
          "44": "ri", "50": "vt", "53": "wa"}


def file_name(fips: str) -> str:
    return f"st{fips}_{STATES[fips]}_place2020.txt"


def url_for(fips: str) -> str:
    return BASE + file_name(fips)


def fetch_place_codes(raw_dir: Path, states, manifest_dir: Path | None = None, log=print) -> list[Path]:
    """Download the place-code file for each state FIPS code in `states` into raw_dir and record
    url/date/bytes/sha256 in manifest_dir/_downloads.json (default raw_dir)."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    man = manifest_dir or raw_dir
    prefix = raw_dir.relative_to(man).as_posix() + "/" if manifest_dir else ""
    out = []
    with _user_agent():
        for fips in states:
            name, url = file_name(fips), url_for(fips)
            log(f"fetching {url}")
            data = oc._get(url, timeout=120)
            if not data.startswith(b"STATE|STATEFP|PLACEFP"):
                raise ValueError(f"{url}: unexpected header {data[:40]!r}")
            (raw_dir / name).write_bytes(data)
            oc._record(man, prefix + name, url, {"license": LICENSE})
            out.append(raw_dir / name)
    return out
