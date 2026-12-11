"""Washington ADU permit counts from the OFM April 1 postcensal permits workbook (scripted fetch + parse).

Source: Washington Office of Financial Management, "Reported Permits, Completions, and Demolitions by Structure
Type", ofm_april1_postcensal_permits_1990-present.xlsx (robots.txt allows the path). Sheet 2 holds one row per
county x jurisdiction x estimate year; an estimate year runs Apr 2 of the prior year to Apr 1. Unincorporated
county areas have City Name "Unincorporated". Cities in two counties (e.g. Auburn) have one row per county part;
the parts are summed.

Series (ids as in missing_middleware.comparison.statewide_states.SERIES):
- WA_inc_exSeattle: incorporated cities and towns, Seattle excluded, EY2011-2026.
- WA_statewide: all jurisdictions, EY2021-2026 only (unincorporated areas report ADUs only from EY2021).
- WA_spokane: City Name = Spokane, EY2011-2026.
"""
from __future__ import annotations

import urllib.request
from collections import defaultdict
from pathlib import Path

from missing_middleware.comparison.madison_like import OFM_ADU_COL, read_xlsx_sheet
from missing_middleware.comparison.other_cities import _record

URL = ("https://ofm.wa.gov/wp-content/uploads/sites/default/files/public/dataresearch/pop/april1/hseries/"
       "ofm_april1_postcensal_permits_1990-present.xlsx")
FILENAME = URL.rsplit("/", 1)[1]
UA = "missing-middleware-research/1.0 (public data)"
SHEET = "xl/worksheets/sheet2.xml"
UNINCORPORATED = "Unincorporated"

YEARS = {
    "WA_inc_exSeattle": range(2011, 2027),
    "WA_statewide": range(2021, 2027),
    "WA_spokane": range(2011, 2027),
}


def fetch(raw_dir: Path) -> Path:
    """Download the workbook to raw_dir/<filename>; record url, accessed date, bytes and sha256 in
    raw_dir/_downloads.json."""
    raw_dir = Path(raw_dir)
    raw_dir.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=300) as r:
        data = r.read()
    if not data.startswith(b"PK"):
        raise ValueError("OFM download is not an xlsx (zip) file")
    path = raw_dir / FILENAME
    path.write_bytes(data)
    from missing_middleware.comparison.me_ut_fetch import _record as _record_any_layout  # list or dict manifests
    _record_any_layout(raw_dir, FILENAME, URL, {"publisher": "Washington Office of Financial Management"})
    return path


def counts(xlsx: Path) -> dict[str, dict[int, int]]:
    """{series id: {estimate year: permitted ADUs}} for WA_inc_exSeattle, WA_statewide and WA_spokane.
    A blank ADU cell in any row a series uses raises (missing is not zero)."""
    rows = read_xlsx_sheet(Path(xlsx), SHEET)
    h = rows[0]
    i_city, i_year, i_adu = h.index("City Name"), h.index("Estimate Year"), h.index(OFM_ADU_COL)
    out: dict[str, dict[int, float]] = {k: defaultdict(float) for k in YEARS}
    for r in rows[1:]:
        if not r:
            continue
        r = r + [""] * (len(h) - len(r))
        year, city = int(r[i_year]), r[i_city]
        hit = [k for k, yrs in YEARS.items() if year in yrs and (
            k == "WA_statewide"
            or (k == "WA_inc_exSeattle" and city not in (UNINCORPORATED, "Seattle"))
            or (k == "WA_spokane" and city == "Spokane"))]
        if not hit:
            continue
        if r[i_adu] == "":
            raise ValueError(f"blank ADU cell: {city} EY{year}")
        v = float(r[i_adu])
        for k in hit:
            out[k][year] += v
    res = {}
    for k, yrs in YEARS.items():
        missing = [y for y in yrs if y not in out[k]]
        if missing:
            raise ValueError(f"{k}: no rows for estimate years {missing}")
        if any(v != int(v) for v in out[k].values()):
            raise ValueError(f"{k}: non-integer count")
        res[k] = {y: int(out[k][y]) for y in yrs}
    return res
