"""TOD diagnostic: where lot acres (acres_land) come from and how much is census-filled, per place and side
(docs/tod/METHOD_DETAILS_2026-12-14.md, section 3). Rebuilds reference/tod_acres_fill_2026-12-14.csv.

Reads the counted lot tables of the 2026-12-11 study-set run (run_tod_study_set_2026_12_11.case_sources(): originals
in the counted folder, Austin from the land-use swap, Seattle Roosevelt from candidates, San Francisco from
run_2026-12-11/sf__santarosa_in). Quarter-mile band, implausible lots dropped. Changes no data and no tool number;
writes only the CSV (no parcel ids, owners or addresses).

Columns:
    lots                  lot records in the band (New York / Philadelphia: summed over rezonings)
    lots_stacked_split    records whose recorded acres exceed acres_land (stacked records, land split; not a fill)
    lots_census_filled    records filled by census_fill_city_share (scripts/fix_tod_station_acres.py)
    lots_no_land          records still without acres_land
    lot_acres_counted     sum of acres_land
    acres_census_filled   sum of acres_land on census-filled records
    acres_raw_recorded    sum of the recorded acres column, before splitting
    share_acres_filled    acres_census_filled / lot_acres_counted
    distinct_lot_points   New York / Philadelphia only: unique lot points (1 m) across rezonings
    distinct_lot_acres    New York / Philadelphia only: acres_land of the first record at each unique point, cases
                          in name order. A point's acres can differ a little between rezonings (stacked records split
                          differently), so "first" depends on case order. The 2026-12-14 file took the cases in
                          directory-listing order: New York comparison 26,575.6 acres, against 26,577.7 in name order
                          (+2.1 acres, 0.008%). --listing-order repeats that order on the same disk.

    uv run --all-extras python scripts/report_tod_acres_fill.py [--out PATH] [--listing-order]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from missing_middleware.paths import REFERENCE  # noqa: E402

OUT_FILE = REFERENCE / "tod_acres_fill_2026-12-14.csv"
FILL = "census_fill_city_share"
SET3_ADDED = ("seattle_roosevelt_2012", "sf_balboa_park_2009", "sf_glen_park_2012")
NAME = {"austin_2009": "Austin 2009 (swap)", "charlotte_2019": "Charlotte 2019", "chicago_2015": "Chicago 2015",
        "denver_2018": "Denver 2018", "portland_2020": "Portland 2020",
        "seattle_mount_baker_2014": "Seattle Mount Baker 2014", "seattle_othello_2012": "Seattle Othello 2012",
        "slc_2010": "Salt Lake City 2010", "stpaul_2011": "Saint Paul 2011",
        "seattle_roosevelt_2012": "Seattle Roosevelt 2012", "sf_balboa_park_2009": "SF Balboa Park 2009",
        "sf_glen_park_2012": "SF Glen Park 2012"}
SOURCE = {"New York": "MapPLUTO 18v1 lotarea (old-vintage lots folded in)",
          "Philadelphia": "Water Dept parcel polygon area",
          "Chicago 2015": "Cook Assessor land sq ft (res/condo/commercial sheets); <200 sq ft or >2,000 ac set empty",
          "Denver 2018": "Denver parcels LAND_AREA", "Portland 2020": "Metro RLIS taxlots A_T_ACRES",
          "Salt Lake City 2010": "Salt Lake County PARCEL_ACRES", "Saint Paul 2011": "Ramsey County ParcelSquareFeet",
          "Charlotte 2019": "Mecklenburg gisacres", "Austin 2009 (swap)": "City Land Use Inventory polygon area",
          "Seattle Mount Baker 2014": "King County Assessor LOTSQFT", "Seattle Othello 2012": "King County Assessor LOTSQFT",
          "Seattle Roosevelt 2012": "King County Assessor LOTSQFT",
          "SF Balboa Park 2009": "SF parcel polygon area (condo set = one lot)",
          "SF Glen Park 2012": "SF parcel polygon area (condo set = one lot)"}
DISTINCT_PLACES = ("New York", "Philadelphia")
NOTE = ("band 0-1/4 mile, implausible lots dropped; counted run 2026-12-11 tables; NY/PHL lots and acres summed over "
        "rezonings (distinct = unique lot point, 1 m)")
COLS = ["group", "band", "acres", "acres_land", "acres_land_source", "implausible", "x", "y"]


def sources() -> dict:
    import run_tod_study_set_2026_12_11 as S
    return S.case_sources(S.M.AUSTIN_SWAP, S.RUN / "sf__santarosa_in", roosevelt=True)


def read_case(case: str, folder: Path) -> pd.DataFrame:
    f = folder / f"lots_{case}.parquet"
    have = pq.read_schema(f).names
    D = pd.read_parquet(f, columns=[c for c in COLS if c in have])
    import run_tod_study_set_2026_12_11 as S
    return D[~D.implausible.fillna(False) & (D.band == S.BAND)]


def place_of(case: str) -> str:
    import run_tod_station_model as M
    return NAME.get(case) or M.city_of(case)


def build(src: dict | None = None, listing_order: bool = False) -> pd.DataFrame:
    src = sources() if src is None else src
    rows, pts = [], {}
    for case, folder in sorted(src.items()):
        D = read_case(case, folder)
        place = place_of(case)
        for g, G in D.groupby("group"):
            s = G.acres_land_source.astype(str) if "acres_land_source" in G else pd.Series([""] * len(G), index=G.index)
            a = G.acres_land.astype(float)
            ra = pd.to_numeric(G.acres, errors="coerce")
            rows.append(dict(set="3 (added)" if case in SET3_ADDED else "1", place=place, group=g, case=case,
                             lots=len(G), lots_stacked_split=int(((ra / a) > 1.0001).sum()),
                             lots_census_filled=int((s == FILL).sum()), lots_no_land=int(a.isna().sum()),
                             lot_acres_counted=round(float(a.sum()), 2),
                             acres_census_filled=round(float(a[s == FILL].sum()), 2),
                             acres_raw_recorded=round(float(ra.sum()), 2)))
        if place in DISTINCT_PLACES:
            pts[case] = (pd.DataFrame({"place": place, "group": D.group.values,
                                     "pt": list(zip(D.x.round(0), D.y.round(0))), "acres_land": D.acres_land.values}))
    R = pd.DataFrame(rows)
    g = R.groupby(["set", "place", "group"], sort=False).agg(
        cases=("case", "nunique"), lots=("lots", "sum"), lots_stacked_split=("lots_stacked_split", "sum"),
        lots_census_filled=("lots_census_filled", "sum"), lots_no_land=("lots_no_land", "sum"),
        lot_acres_counted=("lot_acres_counted", "sum"), acres_census_filled=("acres_census_filled", "sum"),
        acres_raw_recorded=("acres_raw_recorded", "sum")).reset_index()
    g["share_acres_filled"] = (g.acres_census_filled / g.lot_acres_counted).round(4)
    g["acres_source"] = g.place.map(SOURCE)
    for c in ("lot_acres_counted", "acres_census_filled", "acres_raw_recorded"):
        g[c] = g[c].round(2)
    dist = {}
    if pts:
        order = sorted(pts)
        if listing_order:
            order = [f.stem.removeprefix("lots_") for f in src[order[0]].glob("lots_*.parquet")]
            order = [c for c in order if c in pts] + [c for c in sorted(pts) if c not in order]
        P = pd.concat([pts[c] for c in order], ignore_index=True)
        for (p, q), H in P.groupby(["place", "group"], sort=False):
            dist[(p, q)] = (float(H.pt.nunique()), round(float(H.drop_duplicates("pt").acres_land.sum()), 1))
    g["distinct_lot_points"] = [dist.get((p, q), (None, None))[0] for p, q in zip(g.place, g.group)]
    g["distinct_lot_acres"] = [dist.get((p, q), (None, None))[1] for p, q in zip(g.place, g.group)]
    g["note"] = NOTE
    return g


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=OUT_FILE)
    ap.add_argument("--listing-order", action="store_true",
                    help="New York / Philadelphia distinct acres in directory-listing order, as the 2026-12-14 file")
    a = ap.parse_args()
    g = build(listing_order=a.listing_order)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    g.to_csv(a.out, index=False)
    print(f"{len(g)} rows -> {a.out}")


if __name__ == "__main__":
    main()
