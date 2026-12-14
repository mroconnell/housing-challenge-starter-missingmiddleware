"""Fetch steps for raw inputs of scripts/build_madison_like.py that were downloaded once
with no fetch code (owner rule: the ADU model may only use data fetched by a script).

Each function re-downloads the same query recorded in the folder's `_downloads.json`
(URL, layer, `where`, fields), using the shared helpers in other_cities.py:

  data/raw/madison_like/portland_demolition/residential_demolition_permits.csv  PortlandMaps layer 126 CSV
  data/raw/madison_like/denver_demolition/demolition_permits.csv                 Denver ArcGIS layer 318
  data/raw/madison_like/minneapolis_ccs/res_new_permits.csv                      Minneapolis CCS_Permits, Res/New
  data/raw/madison_like/minneapolis_ccs/wrecking_permits.csv                     Minneapolis CCS_Permits, Wrecking
  data/raw/madison_like/ipeds/HD2023.zip (+ HD2023.csv extracted)                NCES IPEDS directory file
  data/raw/statewide_states/or/hb4006_*.pdf                                      Oregon DLCD HB 4006 summaries
                                                                                 (State Library digital collections)
The Census 2020 place-code files are in census_place_codes.py.

Every other data/raw input of build_madison_like.py / build_other_cities.py already has a
fetch step (ACS: foundation/sources.py and ca_regression.py; OFM: wa_ofm.py; HCD A2:
ca_sources.py; city permits and the OPCD PDF: build_other_cities.py --fetch).

Network only; nothing here runs in tests. Hosts' robots.txt checked 2026-12-11:
gis-pdx.opendata.arcgis.com allows /api/download/ (crawl-delay 60; one request here);
digitalcollections.library.oregon.gov allows /assets/displaypdf/; nces.ed.gov allows
/ipeds/datacenter/; services*.arcgis.com serve no robots.txt.
"""
from __future__ import annotations

import contextlib
import datetime as dt
import hashlib
import json
import zipfile
from pathlib import Path

from missing_middleware.comparison import other_cities as oc

UA = "missing-middleware-research/1.0 (public data)"

PDX_DEMO_URL = ("https://gis-pdx.opendata.arcgis.com/api/download/v1/items/"
                "6e7e1ea24d254e93b010ebb9eaa2ae4b/csv?layers=126")
PDX_LICENSE = "City of Portland open data (PortlandMaps); no license stated on item"

DEN_DEMO_LAYER = ("https://services1.arcgis.com/zdB7qR0BtYrg0Xpl/arcgis/rest/services/"
                  "ODC_DEV_DEMOLITIONPERMIT_P/FeatureServer/318")
DEN_DEMO_FIELDS = "OBJECTID,DATE_ISSUED,PERMIT_NUM,CLASS,UNITS,CANCEL,SCHEDNUM,STAT_CODE_1,STAT_CODE_2,STAT_CODE_3"
DEN_LICENSE = "City and County of Denver open data, use constraints as stated (no warranty)"

MSP_LAYER = "https://services.arcgis.com/afSMGVsC7QlRK1kZ/arcgis/rest/services/CCS_Permits/FeatureServer/0"
MSP_FIELDS = ("OBJECTID,APN,permitNumber,dwellingUnitsNew,dwellingUnitsEliminated,permitType,"
              "occupancyType,workType,status,issueDate")
MSP_LICENSE = "City of Minneapolis open data"
MSP_QUERIES = {"res_new_permits.csv": "permitType='Res' AND workType='New'",
               "wrecking_permits.csv": "permitType='Wrecking'"}

IPEDS_URL = "https://nces.ed.gov/ipeds/datacenter/data/HD2023.zip"
IPEDS_LICENSE = "US public domain (Census Bureau / NCES)"



@contextlib.contextmanager
def _user_agent(ua: str = UA):
    """other_cities._get reads oc.UA at call time; set it for the duration of a fetch."""
    old = oc.UA
    oc.UA = ua
    try:
        yield
    finally:
        oc.UA = old


def fetch_portland_demolitions(folder: Path, log=print) -> Path:
    with _user_agent():
        return oc.fetch_url(folder, "residential_demolition_permits.csv", PDX_DEMO_URL, PDX_LICENSE, log=log)


def fetch_denver_demolitions(folder: Path, log=print) -> Path:
    with _user_agent():
        return oc.fetch_arcgis(folder, "demolition_permits.csv", DEN_DEMO_LAYER, "1=1", DEN_DEMO_FIELDS,
                               DEN_LICENSE, log=log)


def fetch_minneapolis_ccs(folder: Path, log=print) -> dict[str, Path]:
    out = {}
    with _user_agent():
        for name, where in MSP_QUERIES.items():
            out[name] = oc.fetch_arcgis(folder, name, MSP_LAYER, where, MSP_FIELDS, MSP_LICENSE, log=log)
    return out


def fetch_ipeds_hd2023(ml_dir: Path, log=print) -> Path:
    """HD2023.zip into ml_dir/ipeds, HD2023.csv extracted beside it. Recorded in ml_dir/_downloads.json
    under 'ipeds/HD2023.zip', the key the existing manifest uses."""
    (ml_dir / "ipeds").mkdir(parents=True, exist_ok=True)
    with _user_agent():
        z = oc.fetch_url(ml_dir, "ipeds/HD2023.zip", IPEDS_URL, IPEDS_LICENSE, log=log)
    with zipfile.ZipFile(z) as zf:
        member = next(n for n in zf.namelist() if n.lower() == "hd2023.csv")
        (ml_dir / "ipeds" / "HD2023.csv").write_bytes(zf.read(member))
    return ml_dir / "ipeds" / "HD2023.csv"


def fetch_all(raw: Path, log=print) -> None:
    """Re-fetch every input above into `raw` (a data/raw-shaped root)."""
    ml_dir = raw / "madison_like"
    fetch_portland_demolitions(ml_dir / "portland_demolition", log=log)
    fetch_denver_demolitions(ml_dir / "denver_demolition", log=log)
    fetch_minneapolis_ccs(ml_dir / "minneapolis_ccs", log=log)
    fetch_ipeds_hd2023(ml_dir, log=log)
    # Oregon HB 4006 PDFs: or_dlcd.fetch (scripts/build_state_series.py).
