"""TOD shift tests, S1: comparison stops in other cities (docs/tod/SHIFT_TEST_PLAN.md section 4, S1; Ryan's "go"
2026-12-04 22:18: Seattle power check, then Salt Lake suburban stops; Portland and Denver only if power is shown).

S1 = (change at comparison stops OUTSIDE the reform city) - (change at comparison stops INSIDE it), within 1/4 mile,
in new homes per 100 lot acres a year (after-window rate minus before-window rate), the unit of the central line.
Positive = the in-city comparison stops dipped against the suburban ones = part of the measured gain is a double
count. The reform stops cancel out.

Salt Lake City 2010 (windows as the counted case: before 2004-2009, after 2011-2015):
  in-city side   the counted lot table (data/processed/tod_station_area/lots_slc_2010.parquet), comparison group,
                 0-1/4 mile, window totals exactly as the counted line (run_tod_station_model.event_windows,
                 "permit_est": inventory year built minus the size lag, hand-check corrections applied).
  outside side   the TRAX stops in other Salt Lake County cities open since December 1999 (SUBURBAN_STOPS; the
                 2011 and 2013 lines opened inside the windows and are left out). Lots: county parcels (UGRC LIR)
                 outside Salt Lake City, within 1/4 mile of a kept stop, each to its nearest kept stop. New homes: the
                 county housing unit inventory (WFRC/UGRC), placed on lots by the same rule as the counted case
                 (cluster_west.snap), ADUs out, year = year built minus the same size lag. Land counted once
                 (fix_tod_station_acres.land_once).
Reform screen (plan: outside stops must not have had their own station-area upzoning in the window). City zoning
histories could not all be dated (searched 2026-12-04):
  Murray North     Murray's TOD district (Fireclay) was in force and amended in 2007 (council agenda 2007-09-18).
  Midvale Center,  Midvale has a TOD zone (code 17-7-8); its adoption year was not found.
  Midvale Fort Union
  Central Pointe   the S-Line streetcar opened here in December 2013, inside the after window.
  -> "main" keeps all 11 stops; "screened" drops these 4. Both are reported; neither is chosen after seeing results.
Uncertainty: stops resampled with replacement within each side (2,000 draws, seed SEED); 90% range = 5th-95th
percentile. Smallest detectable shift = 2.486 x the bootstrap SD (80% power, 10% two-sided, as S2 and S3).
Reading rule (fixed in the plan): 90% range above 0: shift shown; below 0: opposite shown; includes 0: can't tell,
report the upper end as the largest shift the data allow.

    OMP_NUM_THREADS=1 uv run --all-extras python scripts/run_tod_shift_s1.py --power-only   (no estimate printed)
    OMP_NUM_THREADS=1 uv run --all-extras python scripts/run_tod_shift_s1.py  -> reference/tod_shift_s1.csv
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from missing_middleware.paths import REFERENCE  # noqa: E402

Z, SEED, DRAWS = 2.486, 20261205, 2000
CASE = "slc_2010"
OUT = ROOT / "data" / "processed" / "tod_station_area"
# TRAX stops outside Salt Lake City open since the first line (4 December 1999), national transit map names
SUBURBAN_STOPS = ["Central Pointe Station", "Millcreek Station", "Meadowbrook Station", "Murray North Station",
                  "Murray Central Station", "Fashion Place West Station", "Midvale Fort Union Station",
                  "Midvale Center Station", "Historic Sandy Station", "Sandy Expo Station", "Sandy Civic Center Station"]
SCREENED_OUT = {"Murray North Station": "Murray TOD district (Fireclay) in force by 2007",
                "Midvale Center Station": "Midvale TOD zone, adoption year not found",
                "Midvale Fort Union Station": "Midvale TOD zone, adoption year not found",
                "Central Pointe Station": "S-Line streetcar opened December 2013, inside the after window"}


def stop_rates(D: pd.DataFrame, yb: int, ya: int) -> pd.DataFrame:
    """Per stop: new homes a year after and before, and lot acres (land counted once), from lots with a stop_id."""
    g = D.groupby("stop_id").agg(a=("homes_after_win", "sum"), b=("homes_before_win", "sum"), ac=("acres_land", "sum"))
    g["d"] = g.a / ya - g.b / yb
    return g[g.ac > 0]


def pooled(g: pd.DataFrame) -> float:
    """Change in new homes per 100 lot acres a year over a set of stops (sum of homes / sum of acres)."""
    return float(100 * g.d.sum() / g.ac.sum())


def boot(out: pd.DataFrame, inn: pd.DataFrame, seed: int = SEED, draws: int = DRAWS) -> np.ndarray:
    """S1 for each draw: stops resampled with replacement within each side."""
    rng = np.random.default_rng(seed)
    od, oa, idd, ia = out.d.values, out.ac.values, inn.d.values, inn.ac.values
    res = np.empty(draws)
    for k in range(draws):
        i = rng.integers(0, len(od), len(od))
        j = rng.integers(0, len(idd), len(idd))
        res[k] = 100 * od[i].sum() / oa[i].sum() - 100 * idd[j].sum() / ia[j].sum()
    return res


def reading(lo: float, hi: float) -> str:
    if lo > 0:
        return "shift shown"
    if hi < 0:
        return "opposite of a shift shown"
    return "can't tell (upper end = largest shift the data allow)"


def in_city() -> tuple[pd.DataFrame, int, int]:
    import run_tod_station_model as M
    D = pd.read_parquet(OUT / f"lots_{CASE}.parquet", columns=["group", "band", "stop_id", "homes_existing", "homes_before_win",
                                                               "homes_after_win", "in_reform_area", "implausible", "acres_land"])
    D = M.event_windows(CASE, D, "permit_est")
    D = D[~D.implausible.fillna(False) & (D.group == "comparison") & (D.band == "0-1/4")]
    yb, ya = M.windows(CASE)
    return D, yb, ya


def outside(log: dict) -> pd.DataFrame:
    """Lots within 1/4 mile of the suburban stops, outside Salt Lake City, with window totals (permit_est years)."""
    import json

    import fix_tod_station_acres as F
    import run_tod_station_model as M
    from station_cases import cluster_west as W
    X = W.X
    s = pd.DataFrame(json.load(open(W.RAW / "tod_census_cases" / "ntm_rail_stops.json"))).dropna(subset=["stop_lat", "stop_lon"])
    s = s[s.stop_type_text.str.contains("Light rail") & s.stop_name.isin(SUBURBAN_STOPS)
          & s.stop_lon.between(-112.2, -111.7) & s.stop_lat.between(40.4, 40.9)]
    g = pd.DataFrame({"stop_name": s.stop_name, "stop_type_text": s.stop_type_text.str.strip('"')})
    g["x"], g["y"] = X.transform(s.stop_lon.values, s.stop_lat.values, 4326, W.CRS)
    S = W.merge_platforms(g).reset_index(drop=True)
    S["stop_id"] = np.arange(len(S))
    log["suburban_stops_found"] = sorted(S.stop_name)
    assert sorted(set(S.stop_name)) == sorted(SUBURBAN_STOPS), set(SUBURBAN_STOPS) - set(S.stop_name)

    slc = W.city_poly(CASE)
    L = W.slc_lots()
    near = np.zeros(len(L), bool)
    si_all, _ = X.nearest_lowest(L.x.values, L.y.values, S.x.values, S.y.values, 2400.0)
    near = si_all >= 0                                   # lots near the stops (snapping pool, as the counted case's 2 km pad)
    L = L[near].reset_index(drop=True)
    inslc = slc.contains(L.x.values, L.y.values)

    h = X.read_vector(W.NC / "slc" / "housing_unit_inventory_county.geojson", dst=W.CRS)
    h = h[X.nonempty(list(h.geometry))]
    rx, ry = X.interior_points(list(h.geometry))
    P = pd.DataFrame({"year": pd.to_numeric(h.APX_BLT_YR, errors="coerce").values,
                      "units": pd.to_numeric(h.UNIT_COUNT, errors="coerce").fillna(0).values,
                      "adu": h.SUBTYPE.eq("single_family_adu").values, "x": rx, "y": ry}).query("units > 0").reset_index(drop=True)
    pos = W.snap(P, L)
    pos = np.where((pos >= 0) & ~inslc[np.maximum(pos, 0)], pos, -1)      # placed on a Salt Lake City lot: not this side
    P, pos = P[~P.adu.values], pos[~P.adu.values]
    E = pd.DataFrame({"lot_index": pos, "homes": P.units.values, "permit_year": np.nan, "completed_year": P.year.values})
    E = E[(E.lot_index >= 0) & (E.completed_year >= 2000)]
    E["yr"] = M.permit_year_est(E, "other")
    log["county_inventory_records"] = len(h)

    si, sd = X.nearest_lowest(L.x.values, L.y.values, S.x.values, S.y.values, W.QUARTER)
    keep = (si >= 0) & ~inslc
    D = L[keep].copy()
    D["stop_id"], D["dist_m"] = si[keep], sd[keep]
    D["stop_name"] = S.stop_name.values[D.stop_id.values]
    import build_tod_station_lot_table as B
    cfg = B.CASES.get(CASE) or W.CASES[CASE]
    for col, (a, b) in (("homes_before_win", cfg["before"]), ("homes_after_win", cfg["after"])):
        D[col] = E[E.yr.between(a, b)].groupby("lot_index").homes.sum().reindex(D.index).fillna(0).values
    land, src, _ = F.land_once(D.x.values, D.y.values, D.acres.values)
    D["acres_land"] = land
    log["outside_lots"] = len(D)
    log["outside_lots_without_land"] = int(np.isnan(land).sum())
    big = D[(D.homes_before_win >= 100) | (D.homes_after_win >= 100)]
    log["outside_lots_100plus_homes_in_a_window"] = len(big)          # to hand-check, as the counted lot tables were
    return D


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--power-only", action="store_true", help="print only the smallest detectable shift, not the estimate")
    a = ap.parse_args()
    log: dict = {}
    Din, yb, ya = in_city()
    Dout = outside(log)
    gin = stop_rates(Din, yb, ya)
    E = pd.read_csv(REFERENCE / "tod_station_area_effects_by_city.csv")
    eff = float(E[(E.city == CASE) & (E.band == "0-1/4")].effect_per_100_acres.iloc[0])
    rows = []
    for version, drop in (("main", []), ("screened", list(SCREENED_OUT))):
        go = stop_rates(Dout[~Dout.stop_name.isin(drop)], yb, ya)
        b = boot(go, gin)
        sd = float(np.std(b, ddof=1))
        r = {"version": version, "outside_stops": len(go), "in_city_stops": len(gin),
             "outside_acres": float(go.ac.sum()), "in_city_acres": float(gin.ac.sum()),
             "bootstrap_sd": sd, "smallest_detectable": Z * sd, "case_effect": eff, "detectable_over_effect": Z * sd / eff}
        if not a.power_only:
            lo, hi = np.percentile(b, [5, 95])
            r |= {"outside_change": pooled(go), "in_city_change": pooled(gin), "s1": pooled(go) - pooled(gin),
                  "low_90": float(lo), "high_90": float(hi), "s1_over_effect": (pooled(go) - pooled(gin)) / eff,
                  "reading": reading(lo, hi)}
        rows.append(r)
    out = pd.DataFrame(rows)
    for k, v in log.items():
        print(f"  {k}: {v}")
    pd.set_option("display.width", 250)
    print(out.round(2).to_string(index=False))
    if not a.power_only:
        out.to_csv(REFERENCE / "tod_shift_s1.csv", index=False)


if __name__ == "__main__":
    main()
