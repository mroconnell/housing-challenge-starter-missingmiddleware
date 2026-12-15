"""TOD shift tests, S1: comparison stops in other cities (docs/tod/SHIFT_TEST_PLAN.md section 4, S1; Ryan's "go"
2026-12-04 22:18: Seattle power check, then Salt Lake suburban stops; Portland and Denver only if power is shown).

S1 = (change at comparison stops OUTSIDE the reform city) - (change at comparison stops INSIDE it), within 1/4 mile,
in new homes per 100 lot acres a year (after-window rate minus before-window rate), the unit of the central line.
Positive = the in-city comparison stops dipped against the suburban ones = part of the measured gain is a double
count. The reform stops cancel out.

Salt Lake City 2010 (windows as the counted case: before 2004-2009, after 2011-2015). Both sides are built the same
way, from one source (audit 2026-12-04, fix 2):
  stops          in-city: the counted case's comparison stops (cluster_west.stops). Outside: the TRAX stops in other
                 Salt Lake County cities open since December 1999 (SUBURBAN_STOPS; the 2011 and 2013 lines opened
                 inside the windows and are left out).
  lots           county parcels (UGRC LIR) within 1/4 mile of a stop of that side, each to its nearest stop; in-city
                 lots inside Salt Lake City, outside lots outside it. Land counted once (fix_tod_station_acres.land_once).
  new homes      the county housing unit inventory (WFRC/UGRC, fetched 2026-12-04), placed on lots by the counted
                 case's rule (cluster_west.snap, with the lots of the same side), ADUs out, year = year built minus
                 the counted line's size lag (run_tod_station_model.permit_year_est, county "other").
  hand check     none on either side (audit fix 3: the 9 outside lots with 100+ homes in a window were not
                 hand-checked, so neither side takes corrections). Check row: the in-city side from the counted lot
                 table with its hand-check corrections, against the uncorrected outside side.
Reform screen (plan: outside stops must not have had their own station-area upzoning in the window; audit fix 1,
set before any estimate):
  main       drops Murray North (Murray's TOD district, Fireclay, amended 2007, inside the before window; council
             agenda 2007-09-18) and Central Pointe (S-Line streetcar opened December 2013, inside the after window).
  screened   also drops Midvale Center and Midvale Fort Union (Midvale TOD zone, code 17-7-8; adoption year not found).
  all 11     every suburban stop, as a check.
Power stated in advance (2026-12-04 power check, before the fix): the smallest detectable shift is about 1.1 times
the Salt Lake City effect, so S1 can show a shift only if almost all of the gain is a double count. If the range
includes 0, its upper end is reported as the largest shift the data allow.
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
MAIN_OUT = {"Murray North Station": "Murray TOD district (Fireclay) amended 2007, inside the before window",
            "Central Pointe Station": "S-Line streetcar opened December 2013, inside the after window"}
SCREENED_OUT = {**MAIN_OUT, "Midvale Center Station": "Midvale TOD zone, adoption year not found",
                "Midvale Fort Union Station": "Midvale TOD zone, adoption year not found"}
VERSIONS = [("main", list(MAIN_OUT)), ("screened", list(SCREENED_OUT)), ("all 11 (check)", [])]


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


def counted_in_city() -> tuple[pd.DataFrame, int, int]:
    """Check: the in-city comparison stops from the counted lot table, window totals as the counted line (permit_est,
    hand-check corrections)."""
    import run_tod_station_model as M
    D = pd.read_parquet(OUT / f"lots_{CASE}.parquet", columns=["group", "band", "stop_id", "homes_existing", "homes_before_win",
                                                               "homes_after_win", "in_reform_area", "implausible", "acres_land"])
    D = M.event_windows(CASE, D, "permit_est")
    D = D[~D.implausible.fillna(False) & (D.group == "comparison") & (D.band == "0-1/4")]
    yb, ya = M.windows(CASE)
    return D, yb, ya


def county_inventory(path: Path) -> pd.DataFrame:
    from station_cases import cluster_west as W
    X = W.X
    h = X.read_vector(path, dst=W.CRS)
    h = h[X.nonempty(list(h.geometry))]
    rx, ry = X.interior_points(list(h.geometry))
    return pd.DataFrame({"year": pd.to_numeric(h.APX_BLT_YR, errors="coerce").values,
                         "units": pd.to_numeric(h.UNIT_COUNT, errors="coerce").fillna(0).values,
                         "adu": h.SUBTYPE.eq("single_family_adu").values, "city": h.CITY.astype(str).values,
                         "x": rx, "y": ry}).query("units > 0").reset_index(drop=True)


def suburban_stops() -> pd.DataFrame:
    import json

    from station_cases import cluster_west as W
    X = W.X
    s = pd.DataFrame(json.load(open(W.RAW / "tod_census_cases" / "ntm_rail_stops.json"))).dropna(subset=["stop_lat", "stop_lon"])
    s = s[s.stop_type_text.str.contains("Light rail") & s.stop_name.isin(SUBURBAN_STOPS)
          & s.stop_lon.between(-112.2, -111.7) & s.stop_lat.between(40.4, 40.9)]
    g = pd.DataFrame({"stop_name": s.stop_name, "stop_type_text": s.stop_type_text.str.strip('"')})
    g["x"], g["y"] = X.transform(s.stop_lon.values, s.stop_lat.values, 4326, W.CRS)
    S = W.merge_platforms(g).reset_index(drop=True)
    assert sorted(set(S.stop_name)) == sorted(SUBURBAN_STOPS), set(SUBURBAN_STOPS) - set(S.stop_name)
    assert S.stop_name.is_unique
    S["stop_id"] = np.arange(len(S))
    return S


def side(S: pd.DataFrame, L: pd.DataFrame, inside: np.ndarray, P: pd.DataFrame, log: dict, tag: str) -> pd.DataFrame:
    """Lots of one side within 1/4 mile of its stops (S), with window totals from the inventory P (no corrections).
    L: county lots; inside: lots that belong to this side (in or outside Salt Lake City)."""
    import fix_tod_station_acres as F
    import run_tod_station_model as M
    from station_cases import cluster_west as W
    X = W.X
    pool, _ = X.nearest_lowest(L.x.values, L.y.values, S.x.values, S.y.values, 2400.0)
    m = (pool >= 0) & inside                          # snapping pool: this side's lots near its stops
    Ls = L[m].reset_index(drop=True)
    pos = W.snap(P, Ls)
    keep_p = ~P.adu.values & (pos >= 0)
    E = pd.DataFrame({"lot_index": pos[keep_p], "homes": P.units.values[keep_p], "permit_year": np.nan,
                      "completed_year": P.year.values[keep_p]})
    E = E[E.completed_year >= 2000]
    E["yr"] = M.permit_year_est(E, "other")
    si, sd = X.nearest_lowest(Ls.x.values, Ls.y.values, S.x.values, S.y.values, W.QUARTER)
    D = Ls[si >= 0].copy()
    D["stop_id"], D["dist_m"] = si[si >= 0], sd[si >= 0]
    D["stop_name"] = S.stop_name.values[D.stop_id.values]
    cfg = W.CASES[CASE]
    for col, (a, b) in (("homes_before_win", cfg["before"]), ("homes_after_win", cfg["after"])):
        D[col] = E[E.yr.between(a, b)].groupby("lot_index").homes.sum().reindex(D.index).fillna(0).values
    land, _, _ = F.land_once(D.x.values, D.y.values, D.acres.values)
    D["acres_land"] = land
    log[f"{tag}_stops"] = len(S)
    log[f"{tag}_lots"] = len(D)
    log[f"{tag}_lots_without_land"] = int(np.isnan(land).sum())
    log[f"{tag}_lots_100plus_homes_in_a_window"] = int(((D.homes_before_win >= 100) | (D.homes_after_win >= 100)).sum())
    return D


def build(log: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    from station_cases import cluster_west as W
    slc = W.city_poly(CASE)
    S_in = W.stops(CASE, W.reform_area(CASE), W.coverage_poly(CASE))
    S_in = S_in[S_in.group == "comparison"].reset_index(drop=True)
    S_in["stop_id"] = np.arange(len(S_in))
    S_out = suburban_stops()
    L = W.slc_lots()
    inslc = slc.contains(L.x.values, L.y.values)
    P = county_inventory(W.NC / "slc" / "housing_unit_inventory_county.geojson")
    log["county_inventory_homes_records"] = len(P)
    # source-date check (audit fix 2): Salt Lake City records, county file (2026-12-04) vs city file (2026-11-01)
    Pc = county_inventory(W.NC / "slc" / "housing_unit_inventory.geojson")
    for lab, Q in (("city_file", Pc), ("county_file", P[P.city == "Salt Lake City"])):
        q = Q[~Q.adu]
        log[f"slc_records_{lab}"] = len(Q)
        log[f"slc_new_homes_2004_2009_{lab}"] = float(q[q.year.between(2004, 2009)].units.sum())
        log[f"slc_new_homes_2011_2015_{lab}"] = float(q[q.year.between(2011, 2015)].units.sum())
    return side(S_in, L, inslc, P, log, "in_city"), side(S_out, L, ~inslc, P, log, "outside")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--power-only", action="store_true", help="print only the smallest detectable shift, not the estimate")
    a = ap.parse_args()
    log: dict = {}
    import run_tod_station_model as M
    yb, ya = M.windows(CASE)
    Din, Dout = build(log)
    Dc, _, _ = counted_in_city()
    gin, gcount = stop_rates(Din, yb, ya), stop_rates(Dc, yb, ya)
    E = pd.read_csv(REFERENCE / "tod_station_area_effects_by_city.csv")
    eff = float(E[(E.city == CASE) & (E.band == "0-1/4")].effect_per_100_acres.iloc[0])
    rows = []
    runs = [(v, d, gin, "county inventory, no corrections") for v, d in VERSIONS]
    runs.append(("main, in-city from the counted table (check)", list(MAIN_OUT), gcount, "counted lot table, hand-check corrections"))
    for version, drop, g_in, in_src in runs:
        go = stop_rates(Dout[~Dout.stop_name.isin(drop)], yb, ya)
        b = boot(go, g_in)
        sd = float(np.std(b, ddof=1))
        r = {"version": version, "in_city_side": in_src, "outside_stops": len(go), "in_city_stops": len(g_in),
             "outside_acres": float(go.ac.sum()), "in_city_acres": float(g_in.ac.sum()),
             "bootstrap_sd": sd, "smallest_detectable": Z * sd, "case_effect": eff, "detectable_over_effect": Z * sd / eff}
        if not a.power_only:
            lo, hi = np.percentile(b, [5, 95])
            r |= {"outside_change": pooled(go), "in_city_change": pooled(g_in), "s1": pooled(go) - pooled(g_in),
                  "low_90": float(lo), "high_90": float(hi), "s1_over_effect": (pooled(go) - pooled(g_in)) / eff,
                  "high_90_over_effect": float(hi) / eff, "reading": reading(lo, hi)}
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
