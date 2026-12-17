"""TOD diagnostic: each study case's city source of new homes against the Census Building Permits Survey (BPS), by
before/after window (docs/tod/METHOD_DETAILS_2026-12-14.md, section 1). Rebuilds
reference/tod_census_permit_check_2026-12-14.csv.

Diagnostic only: it changes no data, no tool number, and no code uses a ratio as a threshold. Network fetches are
disabled while it runs (every source is read from data/raw). One row per case and window, plus extra source rows for
Chicago (city permits; comparison suburbs) and Austin (all cleaned permits). No parcel ids, owners or addresses.

Parts (run in this order; each reuses the code named in its code_ref column):
    north    Seattle (Othello, Mount Baker, Roosevelt), Saint Paul, Charlotte: cluster_north.census_check(), as is
    chicago  station_cases/chicago.checks() part (b) for the counted windows, plus a comparison-suburb row (new)
    west     Denver, Portland, Salt Lake City, Austin: the cluster_west.build() diagnostic (new_<window>_all vs bps())
             without rebuilding the lot tables
    nycphl   New York (5 boroughs) and Philadelphia: nyc_phl.nyc_permits_bbl() / city_permits("phl") vs read_bps
    sf       San Francisco: run_tod_sf_candidates_check.permit_coverage(), yearly, summed over each window

Windows are each case's before/after years in build_tod_station_lot_table (CASES and adapter_cases()).

    uv run --all-extras python scripts/report_tod_census_permit_check.py [--out PATH] [--parts north,chicago,...]
"""
from __future__ import annotations

import argparse
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "scripts" / "station_cases"))
from missing_middleware.paths import RAW, REFERENCE  # noqa: E402

OUT_FILE = REFERENCE / "tod_census_permit_check_2026-12-14.csv"
PARTS = ("north", "chicago", "west", "nycphl", "sf")
SET3_ADDED = ("seattle_roosevelt_2012", "sf_balboa_park_2009", "sf_glen_park_2012")
KIND = "diagnostic only (changes no data; no threshold in code)"
COLS = ["set", "place", "case", "window", "years", "source_homes", "source_scope", "bps_units", "bps_scope", "ratio",
        "code_ref", "kind", "note"]


def _no_net(*a, **k):
    raise RuntimeError("network disabled in this check")


def windows() -> dict:
    """case -> {"before": (y0, y1), "after": (y0, y1)}."""
    import build_tod_station_lot_table as B
    A = {**B.CASES, **{k: v for k, (_, v) in B.adapter_cases().items()}}
    return {k: {"before": tuple(v["before"]), "after": tuple(v["after"])} for k, v in A.items()}


class Rows:
    def __init__(self, bps: pd.DataFrame, win: dict):
        self.bps, self.win, self.rows = bps, win, []

    def bsum(self, mask, y0, y1) -> float:
        return float(self.bps[mask & self.bps.year.between(y0, y1)].units.sum())

    def add(self, place, case, win, y0, y1, src, src_scope, bmask, bscope, ref, note=""):
        b = self.bsum(bmask, y0, y1)
        self.rows.append(dict(place=place, case=case, window=win, years=f"{y0}-{y1}", source_homes=round(float(src), 1),
                              source_scope=src_scope, bps_units=b, bps_scope=bscope,
                              ratio=round(src / b, 3) if b else np.nan, code_ref=ref, note=note))


def part_north(R: Rows) -> None:
    import cluster_north as CN
    scope = {"Seattle": "King County Assessor year built x homes (res, apartment, condo records), Seattle city, all lots "
                        "(counted source; counted path re-times 96% to SDCI permit years)",
             "Saint Paul": "Saint Paul city parcel file, YearBuilt x LivingUnit, hotels/nursing out (counted source)",
             "Charlotte": "Mecklenburg County building permits, county-wide file, staged permits deduplicated (counted source)"}
    place = {"seattle_othello_2012": "Seattle Othello", "seattle_mount_baker_2014": "Seattle Mount Baker",
             "seattle_roosevelt_2012": "Seattle Roosevelt", "stpaul_2011": "Saint Paul", "charlotte_2019": "Charlotte"}
    for case in place:
        t = CN.census_check(case)
        city = CN.META[case]["city"]
        for r in t.itertuples():
            note = (f"source shifted 2 years later: {r.source_shifted_2y:.0f}, ratio {r.ratio_shifted:.2f}"
                    if r.source_shifted_2y == r.source_shifted_2y else "")
            note += "; set 3 only" if case == "seattle_roosevelt_2012" else ""
            note += "; before window is one year (2010)" if case == "stpaul_2011" and r.window == "before" else ""
            R.rows.append(dict(place=place[case], case=case, window=r.window, years=r.years, source_homes=r.source_homes,
                               source_scope=scope[city], bps_units=r.census_permits,
                               bps_scope="BPS place: " + r.bps_name
                               + (" (county-wide permit office; city not separate)" if city == "Charlotte" else ""),
                               ratio=round(r.ratio, 3), code_ref="cluster_north.census_check() (run as is)", note=note))


def part_chicago(R: Rows) -> None:
    import chicago as CH
    from missing_middleware import geom_extra_station as X
    BPS = R.bps
    pl = X.read_vector(RAW / "census_cb_2024" / "cb_2024_us_place_500k.zip", columns=["GEOID", "NAME", "STATEFP"],
                       geometry=False)
    name = dict(zip(pl[pl.STATEFP == "17"].GEOID, pl[pl.STATEFP == "17"].NAME))
    rec = CH.records()
    U = pd.read_csv(CH.fetch()["universe"], dtype=str, usecols=["pin10", "census_place_geoid"]).drop_duplicates("pin10")
    rec["place"] = rec.pin10.map(dict(zip(U.pin10, U.census_place_geoid))).map(name)
    P = CH.chicago_permits()
    chi = (BPS.state == "17") & BPS.name.str.fullmatch(r"Chicago(\s*city)?", case=False)
    il = BPS[BPS.state == "17"].copy()
    il["base"] = il.name.str.replace(r"\s+(village|city|town)$", "", regex=True)
    comp = set(CH.COMPARISON_PLACES)
    compm = (BPS.state == "17") & BPS.index.isin(il.index[il.base.isin(comp)])
    found = sorted(set(il.base[il.base.isin(comp)]))
    for k, (y0, y1) in R.win["chicago_2015"].items():
        yb = rec[(rec.place == "Chicago") & rec.yb.between(y0, y1)].units.sum()
        R.add("Chicago", "chicago_2015", k, y0, y1, yb,
              "Cook County Assessor year built x homes (res + condo + apartment sheets), Chicago city (COUNTED source, both sides)",
              chi, "BPS place: Chicago", "reproduced: station_cases/chicago.checks() part (b), counted windows")
        R.add("Chicago", "chicago_2015", k, y0, y1, P.units[P.year.between(y0, y1)].sum(),
              "City of Chicago permits, units parsed from text, staged merged (check column only, not counted)",
              chi, "BPS place: Chicago", "station_cases/chicago.checks() part (b)")
        ybc = rec[rec.place.isin(comp) & rec.yb.between(y0, y1)].units.sum()
        R.add("Chicago", "chicago_2015", k, y0, y1, ybc,
              f"Cook County Assessor year built, the {len(comp)} comparison suburbs (COUNTED source, comparison side)",
              compm, f"BPS places matched by name: {len(found)} of {len(comp)}", "NEW in this check (not in the code)",
              "comparison side; suburbs not matched by name in BPS: " + "; ".join(sorted(comp - set(found))))


def part_west(R: Rows) -> None:
    import cluster_west as CW
    BPS = R.bps
    lab = {"denver_2018": "Denver building permits (ADUs out), city file, permit year",
           "portland_2020": "Portland building permits (ADUs and hotels out), city file, permit year",
           "slc_2010": "WFRC/UGRC housing unit inventory, year built x units, city file",
           "austin_2009": "Austin permits (cleaned) with coordinates, Travis County part of the city, issue year"}
    for case in ("denver_2018", "portland_2020", "slc_2010", "austin_2009"):
        log: dict = {}
        poly = CW.coverage_poly(case)
        if case == "austin_2009":
            P = CW.austin_permits(CW.austin_lots(), log)
            P = P[poly.contains(P.x.values, P.y.values)].reset_index(drop=True)
        else:
            P = {"denver_2018": CW.denver_permits, "portland_2020": CW.portland_permits, "slc_2010": CW.slc_inventory}[case]()
        Pn = P[~P["adu"].values] if "adu" in P else P
        place, _, st, bn = CW.CITY[case]
        bm = (BPS.state == st) & (BPS.name == bn)
        for k, (y0, y1) in R.win[case].items():
            R.add(place, case, k, y0, y1, Pn.units[Pn.year.between(y0, y1)].sum(), lab[case] + " (placed and unplaced)",
                  bm, f"BPS place: {bn}", "reproduced: cluster_west.build() diagnostics (log new_<window>_all vs bps())")
            if case == "austin_2009":
                R.add(place, case, k, y0, y1, float(log["austin_all_by_year"].loc[y0:y1].sum()),
                      "Austin permits (cleaned), all, incl. no coordinates and the Williamson/Hays part", bm,
                      f"BPS place: {bn}", "reproduced: cluster_west.build() diagnostics ('all cleaned city permits')")


def part_nycphl(R: Rows) -> None:
    import nyc_phl as NP
    BPS = R.bps
    boro = (BPS.state == "36") & BPS.name.isin(["Bronx borough", "Brooklyn borough", "Manhattan borough",
                                                 "Queens borough", "Staten Island borough"])
    P = NP.nyc_permits_bbl()
    for case in sorted(c for c in R.win if c.startswith("nyc_")):
        for k, (y0, y1) in R.win[case].items():
            R.add("New York", case, k, y0, y1, P.units[P.year.between(y0, y1)].sum(),
                  "DOB new-building jobs, all 5 boroughs, fully-permitted year, after nyc_phl fit-and-fix rules (placed and unplaced)",
                  boro, "BPS place files: 5 borough rows summed",
                  "reproduced: nyc_phl.nyc_permits_bbl() vs control_cities.read_bps (no check exists for the station-area path)")
    Q = NP.city_permits("phl")
    phl = (BPS.state == "42") & (BPS.name == "Philadelphia")
    for case in sorted(c for c in R.win if c.startswith("phl_")):
        for k, (y0, y1) in R.win[case].items():
            R.add("Philadelphia", case, k, y0, y1, Q.units[Q.year.between(y0, y1)].sum(),
                  "L&I new-construction permits, citywide, issue year, whole-building types, hotels/dorms/ADUs out, staged merged (placed and unplaced)",
                  phl, "BPS place: Philadelphia",
                  "reproduced: nyc_phl.city_permits('phl') vs read_bps (no check exists for the station-area path)")


def part_sf(R: Rows) -> None:
    import run_tod_sf_candidates_check as K
    pc = K.permit_coverage().set_index("year")
    for case in ("sf_balboa_park_2009", "sf_glen_park_2012"):
        for k, (y0, y1) in R.win[case].items():
            s = pc.loc[y0:y1]
            src, b = float(s.proposed_units_issued.sum()), float(s.census_bps_units_authorized_sf_county.sum())
            R.rows.append(dict(place="San Francisco", case=case, window=k, years=f"{y0}-{y1}", source_homes=src,
                               source_scope="DBI new-construction permits, proposed units, issued year, citywide",
                               bps_units=b, bps_scope="BPS county file: San Francisco County 06075",
                               ratio=round(src / b, 3),
                               code_ref="run_tod_sf_candidates_check.permit_coverage() (yearly), summed over the window",
                               note="set 3 only"))


def build(parts=PARTS) -> pd.DataFrame:
    from missing_middleware.tod.control_cities import read_bps
    real = urllib.request.urlopen
    urllib.request.urlopen = _no_net
    try:
        R = Rows(read_bps(RAW / "tod_control_cities" / "bps", years=range(2000, 2026)), windows())
        fns = {"north": part_north, "chicago": part_chicago, "west": part_west, "nycphl": part_nycphl, "sf": part_sf}
        for p in PARTS:
            if p in parts:
                fns[p](R)
                print(f"{p}: {len(R.rows)} rows so far", flush=True)
    finally:
        urllib.request.urlopen = real
    out = pd.DataFrame(R.rows)
    out["set"] = np.where(out.case.isin(SET3_ADDED), "set 3 added", "set 1")
    out["kind"] = KIND
    return out[COLS]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT_FILE)
    ap.add_argument("--parts", default=",".join(PARTS), help="comma list of " + ", ".join(PARTS))
    a = ap.parse_args()
    parts = tuple(p.strip() for p in a.parts.split(",") if p.strip())
    bad = set(parts) - set(PARTS)
    if bad:
        ap.error(f"unknown parts: {sorted(bad)}")
    out = build(parts)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(a.out, index=False)
    print(f"{len(out)} rows -> {a.out}")


if __name__ == "__main__":
    main()
