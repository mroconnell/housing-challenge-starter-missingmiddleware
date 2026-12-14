"""TOD statewide land scale with the same lot method as A (docs/tod/STATEWIDE_LAND_SCALE_PLAN_2026-12-14.md, locked
before computing; owner Ryan 2026-12-14).

A = Milwaukee + Madison city lot acres within 1/4 mile (402 m) of the in-city rail and rapid stations, as
scripts/build_tod_station_wisconsin.py builds them (4,874.1 acres). The statewide scale s = all Wisconsin lot acres
within 402 m of a rail or rapid station, built the same way, / A. Three parts (acres):
    1. A itself (the two cities' lots near an in-city station; A's own loaders and stations, unchanged);
    2. the two cities' lots within 402 m only of a station outside the two cities;
    3. every other place's lots within 402 m of any station (V12 county files, the station-areas builder's suburb
       source, read and grouped the way A's loaders do).

Lots: one parcel outline (identical outlines are one lot), the GEOS representative point, planar outline acres in
EPSG:3071; every outline counts (public land too, as in A). Stops: reference/tod_stops.csv flag_a_rapid == 1, merged
into stations as A does (75 m buffers); in-city and outside stations merged separately so A's stations stay exact.
No team-coded zoning table is read. Nothing is fetched.

    uv run --all-extras python scripts/build_tod_statewide_land_scale.py [--tag NAME]

--flag COL selects the stops (default flag_a_rapid, rail and rapid). Since 2026-12-14 (owner Ryan, 22:07 UTC;
docs/tod/RAIL_MAIN_LINE_PLAN_2026-12-14.md) the tool's table is built with --flag flag_rail --tag rail: rail,
streetcar and commuter rail stations only. Then Madison has no station, part 1 is Milwaukee's Hop land only, and the
total row's statewide_acres is what the lines use (statewide_scale is reported, nothing divides by it). The check that
part 1 rebuilds to the locked 4,874.093 acres applies only to flag_a_rapid.

--tag NAME writes the lot table as wi_lots_statewide_quarter_NAME.parquet (a new file; none is overwritten). Since the
stop layer fix of 2026-12-14 (stops located in Wisconsin, any agency) the tool's table is built with --tag wi_location.

Writes data/processed/tod_station_area/wi_lots_statewide_quarter.parquet (new file; lot rows, local only) and
reference/tod_statewide_land_scale.csv (place rows and a statewide row; no parcel ids).
"""
from __future__ import annotations

import glob
import importlib.util as ilu
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from missing_middleware import geom_extra_station as X  # noqa: E402
from missing_middleware.paths import RAW, REFERENCE  # noqa: E402

QUARTER, MILE = 402.0, 1609.0
A_LOCKED = 4874.093           # reference/tod_station_area_wisconsin_versions.csv, band 0-1/4 (wi_acres)
OUT_LOTS = ROOT / "data" / "processed" / "tod_station_area" / "wi_lots_statewide_quarter.parquet"
OUT_REF = REFERENCE / "tod_statewide_land_scale.csv"
TWO = {"Milwaukee": ("Milwaukee city", "Milwaukee County"), "Madison": ("Madison city", "Dane County")}


def _load(name: str):
    spec = ilu.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    m = ilu.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


SW = _load("build_tod_station_wisconsin")   # A's loaders and stations (its import of the station-areas module reads no rules)


def station_sets(flag: str = "flag_a_rapid") -> tuple[pd.DataFrame, pd.DataFrame]:
    """(in-city stations exactly as A, outside stations merged the same way), EPSG:3071."""
    cs = X.read_vector(SW.COUSUB, dst=SW.CRS_M).reset_index(drop=True)
    st, allstops = SW.stations(cs, flag)
    out = allstops[~allstops.muni.isin([SW.MILWAUKEE_CITY, SW.MADISON_CITY])]
    cx, cy, i = X.merge_stops(out.x.values, out.y.values, 75.0)
    so = pd.DataFrame({"x": cx, "y": cy, "agency": out.agency.values[i]})
    print(f"stops {len(allstops)}: in the two cities {len(allstops) - len(out)} -> {len(st)} stations; "
          f"outside {len(out)} -> {len(so)} stations", flush=True)
    raw = pd.DataFrame({"x": allstops.x.values, "y": allstops.y.values})
    return st, so, raw


def dist(px, py, s: pd.DataFrame) -> np.ndarray:
    if len(s) == 0:
        return np.full(len(px), np.inf)
    return X.nearest_lowest(px, py, s.x.values, s.y.values, MILE)[1]


def city_lots() -> pd.DataFrame:
    parts = []
    for name, f in (("Milwaukee", SW.milwaukee_lots), ("Madison", SW.madison_lots)):
        print(f"{name} lots (A's loader) ...", flush=True)
        L = f()
        place, county = TWO[name]
        parts.append(pd.DataFrame({"place": place, "county": county, "px": L.ptx.values, "py": L.pty.values,
                                   "acres": L.acres.values, "source": "A loader"}))
    return pd.concat(parts, ignore_index=True)


def other_lots() -> pd.DataFrame:
    """V12 county files minus the two cities: outlines grouped as A's loaders (identical outlines one lot)."""
    parts = []
    for f in sorted(glob.glob(str(RAW / "tod_capacity" / "v12_*.geojson"))):
        v = X.read_vector(f, dst=SW.CRS_M, columns=["PLACENAME", "CONAME"])
        v = v[~v.PLACENAME.isin(SW.SA.CODED_PLACES)]
        parts.append(v)
        print(f"  {Path(f).name}: {len(v):,} outlines outside the two cities", flush=True)
    v = pd.concat(parts, ignore_index=True)
    v["_wkb"] = X.outline_keys(list(v.geometry))
    v = v[v._wkb.notna()]
    g = v.groupby("_wkb", sort=False).agg(PLACENAME=("PLACENAME", "first"), CONAME=("CONAME", "first"),
                                          geometry=("geometry", "first")).reset_index(drop=True)
    px, py = X.interior_points(list(g.geometry))
    return pd.DataFrame({"place": [SW.SA.place_label(x) for x in g.PLACENAME],
                         "county": g.CONAME.fillna("").str.title().values + " County", "px": px, "py": py,
                         "acres": X.areas(list(g.geometry)) / SW.M2_PER_ACRE, "source": "V12"})


def main() -> None:
    import argparse
    global OUT_LOTS
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="")
    ap.add_argument("--flag", default="flag_a_rapid")
    args = ap.parse_args()
    tag, flag = args.tag, args.flag
    if tag:
        OUT_LOTS = OUT_LOTS.with_name(f"{OUT_LOTS.stem}_{tag}.parquet")
    st, so, raw = station_sets(flag)
    C = city_lots()
    O = other_lots()
    # duplicate check: a V12 lot whose point is within 1 m of a city lot's point
    dd, _ = cKDTree(C[["px", "py"]].to_numpy()).query(O[["px", "py"]].to_numpy())
    dup = dd <= 1.0
    print(f"V12 lots dropped as duplicates of city lots (point within 1 m): {int(dup.sum()):,} "
          f"({O.acres[dup].sum():,.1f} acres)", flush=True)
    O = O[~dup]
    C["d_in"], C["d_out"] = dist(C.px.values, C.py.values, st), dist(C.px.values, C.py.values, so)
    O["d_in"], O["d_out"] = dist(O.px.values, O.py.values, st), dist(O.px.values, O.py.values, so)
    C["part"] = np.select([C.d_in <= QUARTER, C.d_out <= QUARTER], [1, 2], 0)
    O["part"] = np.where(np.minimum(O.d_in, O.d_out) <= QUARTER, 3, 0)
    # audit addition 1: the new lot method on the OLD stop set (every lot to the nearest raw stop, no merge), as
    # build_tod_station_areas.py measured the old s
    C["d_raw"], O["d_raw"] = dist(C.px.values, C.py.values, raw), dist(O.px.values, O.py.values, raw)
    two_raw = float(C.acres[C.d_raw <= QUARTER].sum())
    all_raw = two_raw + float(O.acres[O.d_raw <= QUARTER].sum())
    print(f"old stop set (266 raw stops): two cities {two_raw:,.3f}, state {all_raw:,.3f}, s_oldstops {all_raw / two_raw:.6f}", flush=True)
    for place, g in pd.concat([C, O]).groupby("place"):
        v = g.acres[g.d_raw <= QUARTER].sum()
        if v > 0:
            print(f"    old stops {place}: {v:,.3f} acres, {int((g.d_raw <= QUARTER).sum())} lots")
    D = pd.concat([C, O], ignore_index=True)
    D = D[D.part > 0].copy()
    D["dist_m"] = np.minimum(D.d_in, D.d_out)
    a = float(D.acres[D.part == 1].sum())
    print(f"A rebuilt: {a:,.3f} acres (locked {A_LOCKED:,.3f})", flush=True)
    if flag == "flag_a_rapid" and abs(a - A_LOCKED) > 0.1:
        raise SystemExit(f"A differs from the locked 4,874.1 acres: {a:.3f}")
    OUT_LOTS.parent.mkdir(parents=True, exist_ok=True)
    if OUT_LOTS.exists():
        raise SystemExit(f"{OUT_LOTS} exists; not overwritten")
    D[["place", "county", "part", "dist_m", "acres", "px", "py", "source"]].reset_index(drop=True).to_parquet(OUT_LOTS)
    rows = []
    for (place, county), g in D.groupby(["place", "county"]):
        rows.append({"place": place, "county": county, "lots": len(g), "acres": round(g.acres.sum(), 3),
                     **{f"acres_part{k}": round(g.acres[g.part == k].sum(), 3) for k in (1, 2, 3)}})
    R = pd.DataFrame(rows).sort_values("acres", ascending=False)
    tot = float(D.acres.sum())
    s = tot / a if a else float("nan")
    R["statewide_scale"] = np.nan
    R = pd.concat([R, pd.DataFrame([{"place": "Wisconsin (all places)", "county": "", "lots": len(D), "acres": round(tot, 3),
                                     **{f"acres_part{k}": round(D.acres[D.part == k].sum(), 3) for k in (1, 2, 3)},
                                     "statewide_scale": round(s, 4) if a else np.nan}])], ignore_index=True)
    R["statewide_acres"] = np.nan
    R.loc[R.index[-1], "statewide_acres"] = round(tot, 3)
    R["stop_flag"] = flag
    R["acres_old_stop_set"] = np.nan
    R.loc[R.index[-1], "acres_old_stop_set"] = round(all_raw, 3)
    R["statewide_scale_old_stop_set"] = np.nan
    R.loc[R.index[-1], "statewide_scale_old_stop_set"] = round(all_raw / two_raw, 4)
    R["note"] = ""
    R.loc[R.index[-1], "note"] = (f"stations: {flag}; statewide_acres = all Wisconsin lot acres within 402 m of a station "
                                  f"(the lines use it); statewide_scale = that / part 1 ({a:,.1f}, the two cities' in-city "
                                  f"stations); lot method of build_tod_station_wisconsin.py")
    R.to_csv(OUT_REF, index=False, lineterminator="\n")
    pd.set_option("display.width", 200)
    print(R.to_string(index=False))
    print(f"statewide acres {tot:,.3f}; s = {tot:,.3f} / {a:,.3f} = {s:.6f}")


if __name__ == "__main__":
    main()
