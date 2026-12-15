"""Seattle Roosevelt unit check (docs/tod/STUDY_SET_RUN_2026-12-11.md, "Set 3 on hold", method steps 1-12).

Roosevelt's own counts only; no reform-minus-comparison effect is computed or printed.

1. Lot-table count: candidates/lots_seattle_roosevelt_2012.parquet, reform group, band 0-1/4, not implausible, after-window
   homes recomputed on the counted path (run_tod_station_model.event_windows, mode permit_est, R1-R4, no AI-helper rows),
   exactly as run_tod_study_set_2026_12_11.load_case reads it.
2. Permit count: SDCI Building Permits (76t5-zqzr, data/raw/tod_cases/seattle/permits_new_units.csv, already filtered to
   permittypemapped = Building and housingunitsadded > 0), issued in the after window (2013-2017), de-duplicated by
   permit number, units = housingunitsadded, kept where the permit point falls inside the polygon of a lot in the same
   area (City of Seattle Zoned Development Capacity parcel polygons, 2016 layer, PIN = lot key; 2010 layer where the
   2016 layer lacks the PIN).

    uv run --all-extras python scripts/check_tod_roosevelt_units.py

Writes reference/tod_roosevelt_unit_check_2026-12-11.csv (no ids or addresses).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from missing_middleware import geom as G  # noqa: E402
from missing_middleware import geom_extra_station as X  # noqa: E402
from missing_middleware.paths import REFERENCE  # noqa: E402

import run_tod_station_model as M  # noqa: E402

CASE = "seattle_roosevelt_2012"
BAND = "0-1/4"
SEA = ROOT / "data" / "raw" / "tod_cases" / "seattle"
OUT = REFERENCE / "tod_roosevelt_unit_check_2026-12-11.csv"
M2_PER_ACRE = 4046.8564224


def polygons() -> dict:
    """PIN -> (feature in CRS 5070, layer). 2016 layer first, 2010 where 2016 lacks the PIN."""
    out = {}
    for layer in ("parcels_2016", "parcels_2010"):
        g = X.read_vector(SEA / f"{layer}.geojson", dst=5070, columns=["PIN"])
        for pin, feat in zip(g.PIN.astype(str).str.zfill(10), g.geometry):
            if feat and pin not in out:
                out[pin] = (feat, layer)
    return out


def main() -> None:
    cfg = M.cfg_of(CASE)
    a0, a1 = cfg["after"]
    rows = []

    def add(item, value, note=""):
        rows.append({"item": item, "value": value, "note": note})
        print(f"{item}: {value} {note}")

    add("case_year_in_table", cfg["eff"], "Ordinance 123816 effective 2012-03-02 (CANDIDATE_CODING_2026-12-11)")
    add("after_window", f"{a0}-{a1}", "eff+1..eff+5")

    # ---- 1. counted lot table
    D = pd.read_parquet(M.CANDIDATES / f"lots_{CASE}.parquet",
                        columns=["lot_key", "group", "band", "stop_name", "homes_existing", "homes_before_win",
                                 "homes_after_win", "in_reform_area", "implausible", "acres_land", "acres", "placed",
                                 "city_name", "comparison_kind"])
    raw_after = D.homes_after_win.copy()
    log: list = []
    Dc = M.event_windows(CASE, D, "permit_est", M.CANDIDATES, log=log)
    Dc = Dc[~Dc.implausible.fillna(False) & (Dc.band == BAND)]
    R = Dc[Dc.group == "reform"]
    assert set(R.stop_name) == {"Roosevelt"}, set(R.stop_name)
    lot_count = float(R.homes_after_win.sum())
    add("lot_table_after_homes_counted", lot_count, "reform stop Roosevelt, 0-1/4 band, counted path (permit year est., R1-R4)")
    add("lot_table_after_homes_completion_year", float(raw_after.loc[R.index].sum()),
        "same lots, King County year built 2013-2017 (diagnostic)")
    changed = [l for l in log if l.get("lots_changed", 0)]
    add("r1_r4_lots_changed", int(sum(l["lots_changed"] for l in log)),
        "; ".join(f"{l['rule']} {l['window']}: -{l['homes_removed']:.0f}" for l in changed) or "none")

    # events: how each counted after-window home got its year (independence, step 8)
    E, yr = M.counted_events(CASE, "permit_est", M.CANDIDATES)
    Ea = E[E.lot_index.isin(R.index) & yr.between(a0, a1)].assign(year=yr)
    add("counted_after_homes_year_from_sdci_permit", float(Ea[Ea.permit_year.notna()].homes.sum()),
        "year = SDCI permit year matched within 40 m (king_permit_years)")
    add("counted_after_homes_year_estimated", float(Ea[Ea.permit_year.isna()].homes.sum()),
        "year = King County year built minus 1")

    # ---- 2. SDCI permit count on the same lots' polygons
    P = polygons()
    keys = R.lot_key.astype(str).str.zfill(10)
    has = keys.isin(P.keys())
    add("reform_lots_quarter", int(len(R)), "")
    add("reform_lots_with_polygon", int(has.sum()),
        f"2016 layer {sum(P[k][1] == 'parcels_2016' for k in keys[has])}, 2010 layer {sum(P[k][1] == 'parcels_2010' for k in keys[has])}")
    add("reform_lots_without_polygon_counted_homes", float(R.homes_after_win[~has.values].sum()), "homes on lots with no polygon")
    feats = [P[k][0] for k in keys[has]]

    p = pd.read_csv(SEA / "permits_new_units.csv", low_memory=False)
    p["year"] = pd.to_datetime(p.issueddate, errors="coerce").dt.year
    p["units"] = pd.to_numeric(p.housingunitsadded, errors="coerce").fillna(0)
    p["removed"] = pd.to_numeric(p.housingunitsremoved, errors="coerce").fillna(0)
    n0 = len(p)
    p = p.drop_duplicates("permitnum")
    add("sdci_rows_duplicate_permitnum", n0 - len(p), "dropped")
    p = p[p.year.between(a0, a1) & (p.units > 0) & p.latitude.notna()]
    px, py = X.transform(p.longitude.astype(float).values, p.latitude.astype(float).values, 4326, 5070)
    inside = G.points_in_any(px, py, feats, union=True)
    q = p[inside]
    permit_count = float(q.units.sum())
    add("sdci_after_units_added", permit_count, f"{len(q)} permits issued {a0}-{a1}, point inside a reform 0-1/4 lot polygon")
    add("sdci_after_units_removed_same_permits", float(q.removed.sum()), "diagnostic")
    for t, v in q.groupby("permittypedesc").units.sum().items():
        add(f"sdci_after_units_by_type_{t}", float(v), "diagnostic")
    for t, v in q.groupby("statuscurrent").units.sum().items():
        add(f"sdci_after_units_by_status_{t}", float(v), "diagnostic")
    for y, v in q.groupby("year").units.sum().items():
        add(f"sdci_after_units_issued_{int(y)}", float(v), "")
    for y, v in Ea.groupby("year").homes.sum().items():
        add(f"lot_table_after_homes_year_{int(y)}", float(v), "counted year")

    ratio = lot_count / permit_count if permit_count else np.nan
    add("ratio_lot_table_to_permits", round(ratio, 3), "pass band 0.75-1.25 (step 4)")
    add("check", "pass" if 0.75 <= ratio <= 1.25 else "fail", "")

    # ---- 3. 10 largest lots by counted after-window homes: homes and year only
    top = R.homes_after_win.sort_values(ascending=False).head(10)
    for rank, (ix, h) in enumerate(top.items(), 1):
        ys = sorted(set(Ea[Ea.lot_index == ix].year.astype(int)))
        add(f"largest_lot_{rank}", float(h), "counted year(s) " + ",".join(map(str, ys)))

    # ---- 9. acres: table vs scripted polygon area, reform and comparison, 0-1/4
    for grp in ("reform", "comparison"):
        S = Dc[Dc.group == grp]
        k = S.lot_key.astype(str).str.zfill(10)
        h = k.isin(P.keys())
        poly_ac = sum(G.feature_area(P[x][0]) for x in k[h]) / M2_PER_ACRE
        add(f"{grp}_quarter_lots", int(len(S)), "")
        add(f"{grp}_quarter_acres_land_table", round(float(S.acres_land.sum()), 2), "acres_land (rate denominator)")
        add(f"{grp}_quarter_lots_with_seattle_polygon", int(h.sum()), "Seattle layer covers Seattle lots only")
        add(f"{grp}_quarter_acres_land_table_same_lots", round(float(S.acres_land[h.values].sum()), 2), "")
        add(f"{grp}_quarter_acres_polygon_scripted", round(poly_ac, 2), "sum of parcel polygon areas, EPSG 5070")
        add(f"{grp}_quarter_acres_lots_without_polygon", round(float(S.acres_land[~h.values].sum()), 2), "")

    pd.DataFrame(rows).to_csv(OUT, index=False)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
