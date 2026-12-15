"""Station-area lot table, step C (docs/tod/STATION_AREA_PLAN.md, LOCKED section and owner answers of 2026-11-01).

One row per lot within 1 mile of a reform stop or a comparison stop, for each case:
    band (0-1/4, 1/4-1/2, 1/2-1 mile) and exact distance to its nearest stop, whether that stop is a reform or a
    comparison stop, coverage of that stop's band (share of the band's existing homes on reform-area lots),
    homes on the lot before the window, new homes in the before and after windows, and lot traits.

New homes come from one source on both sides of each comparison (owner, 15:57): county year built where the county
file has it (LA County, San Diego County), city permits where the reform city's permit file covers the comparison stops
too (Honolulu: the city is the whole island). Lot tables stay local (data/processed/tod_station_area/); only summary
rates are written to reference/.

    uv run --all-extras python scripts/build_tod_station_lot_table.py --case la_toc_2017

Candidate cases not yet in the training set (e.g. seattle_roosevelt_2012) are written with --out-dir to
data/processed/tod_station_area/candidates/, so the runs that glob lots_*.parquet in the main folder do not pick them up.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.error
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from missing_middleware import geom as G  # noqa: E402
from missing_middleware import geom_extra_station as X  # noqa: E402
from missing_middleware.paths import RAW, REFERENCE  # noqa: E402

CRS = 5070
QUARTER, HALF, MILE = 402.0, 805.0, 1609.0
OUT = ROOT / "data" / "processed" / "tod_station_area"
RP = RAW / "tod_radius_programs"

# windows fixed before counting (plan: LOCKED section and auditor fixes of 14:32)
CASES = {
    "la_toc_2017": {"metro": "la", "reform_city": "Los Angeles", "eff": 2017, "before": (2011, 2016), "after": (2018, 2022),
                    "comparison_cities": ["Pasadena", "Long Beach", "Santa Monica", "Culver City", "Glendale", "Burbank",
                                          "Inglewood", "South Pasadena", "Monrovia", "Arcadia", "Azusa", "Duarte", "Irwindale",
                                          "Norwalk", "Lakewood", "Compton", "Downey", "Hawthorne", "El Segundo", "Redondo Beach",
                                          "Lynwood", "Paramount", "Carson", "West Hollywood", "Bell Gardens", "Commerce"]},
    "san_diego_2021": {"metro": "sd", "reform_city": "San Diego", "eff": 2021, "before": (2015, 2020), "after": (2021, 2025),
                       "comparison_cities": ["Chula Vista", "National City", "La Mesa", "El Cajon", "Santee", "Lemon Grove"]},
    "honolulu_2017": {"metro": "hnl", "reform_city": "Urban Honolulu", "eff": 2017, "before": (2011, 2016), "after": (2018, 2022),
                      "after_v2": (2023, 2025), "comparison_cities": []},
}


# --------------------------------------------------------------------------- stops

def points(df: pd.DataFrame, x, y, crs=4326) -> pd.DataFrame:
    """df with columns x, y (CRS 5070) from coordinates in crs."""
    out = df.copy()
    out["x"], out["y"] = X.transform(np.asarray(x, float), np.asarray(y, float), crs, CRS)
    return out


def merge_stations(g: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """Platforms within 150 m are one station (union of 75 m GEOS buffers), at the part's centroid, carrying the
    attributes of the nearest stop (geom_extra_station.merge_stops)."""
    cx, cy, i = X.merge_stops(g.x.values, g.y.values, 75.0)
    out = g[cols].iloc[i].reset_index(drop=True)
    out["x"], out["y"] = cx, cy
    return out


def ntm_stations(box: tuple[float, float, float, float]) -> pd.DataFrame:
    """National transit map rail stops in a lon/lat box, merged into stations (platforms within 150 m are one station)."""
    s = pd.DataFrame(json.load(open(RAW / "tod_census_cases" / "ntm_rail_stops.json"))).dropna(subset=["stop_lat", "stop_lon"])
    s = s[s.stop_lon.between(box[0], box[2]) & s.stop_lat.between(box[1], box[3])]
    g = points(s[["stop_name", "stop_type_text"]], s.stop_lon, s.stop_lat)
    if box[0] < -118.5:   # LA County: add the G Line (rapid bus on its own way), as in the stations stage
        gl = pd.DataFrame(json.load(open(RAW / "tod_census_cases" / "ntm_la_g_line.json")))
        gl = points(gl[["stop_name"]].assign(stop_type_text="G Line (rapid)"), gl.stop_lon, gl.stop_lat)
        g = pd.concat([g, gl], ignore_index=True)
    return merge_stations(g.reset_index(drop=True), ["stop_name", "stop_type_text"])


def place_of(g: pd.DataFrame, state: str) -> pd.Series:
    p = X.read_vector(RAW / "census_cb_2024" / "cb_2024_us_place_500k.zip", dst=CRS, columns=["NAME", "STATEFP"])
    p = p[p.STATEFP == state].reset_index(drop=True)
    k = X.first_within(g.x.values, g.y.values, list(p.geometry))
    return pd.Series(np.where(k >= 0, p.NAME.values[np.maximum(k, 0)], None), index=g.index, dtype=object).where(k >= 0)


# --------------------------------------------------------------------------- lots

def la_lots() -> pd.DataFrame:
    d = pd.read_csv(RP / "la" / "county_parcels.csv", low_memory=False)
    yb = [pd.to_numeric(d[f"YearBuilt{i}"], errors="coerce") for i in range(1, 6)]
    un = [pd.to_numeric(d[f"Units{i}"], errors="coerce").fillna(0) for i in range(1, 6)]
    L = pd.DataFrame({"city_name": d.SitusCity.astype(str).str.title().str.replace(r"\s+Ca$", "", regex=True),
                      "acres": pd.to_numeric(d["Shape.STArea()"], errors="coerce") / 43560.0,
                      "land_value": pd.to_numeric(d.Roll_LandValue, errors="coerce"),
                      "bldg_value": pd.to_numeric(d.Roll_ImpValue, errors="coerce"),
                      "land_base_year": pd.to_numeric(d.Roll_LandBaseYear, errors="coerce"),
                      "use": d.UseType.astype(str), "use_code": d.UseCode.astype(str), "public": d.AgencyType.notna() & (d.AgencyType.astype(str).str.strip() != ""),
                      "year_built": pd.concat(yb, axis=1).where(pd.concat(yb, axis=1) > 0).min(axis=1)})
    hotel = d.UseCode.astype(str).str.startswith("18")   # hotels and motels: the roll's unit count is rooms (hand check)
    L["_yb"] = list(zip(*[y.fillna(0).astype(int) for y in yb]))
    L["_un"] = [tuple(0.0 for _ in u) if h else u for u, h in zip(zip(*un), hotel)]
    return points(L, d.CENTER_LON, d.CENTER_LAT)


def sd_lots() -> pd.DataFrame:
    d = pd.read_csv(RP / "san_diego" / "county_parcels.csv", low_memory=False)
    # the same building can appear on two records (e.g. a possessory-interest record beside the land parcel): keep one
    multi = pd.to_numeric(d.unitqty, errors="coerce").fillna(0) > 1
    dup = d[multi].duplicated(subset=[d.x_coord.round(0).name, d.y_coord.round(0).name, "unitqty", "year_effective"])
    d = d.drop(index=dup[dup].index)
    # condo master records (no land area, several homes) sit at the same point as the condo-unit parcels that also
    # carry those homes: drop the master where unit parcels at its point hold at least as many homes
    xy = d.x_coord.round(0).astype(str) + "_" + d.y_coord.round(0).astype(str)
    q = pd.to_numeric(d.unitqty, errors="coerce").fillna(0)
    singles = q.where(q == 1, 0).groupby(xy).sum()
    master = d.acreage.isna() & (q > 1) & (xy.map(singles) >= q)
    d = d[~master]
    yy = pd.to_numeric(d.year_effective, errors="coerce")
    yr = np.where(yy.between(1, 26), 2000 + yy, np.where(yy.between(27, 99), 1900 + yy, np.nan))   # "00" unknown
    L = pd.DataFrame({"city_name": d.situs_juris.astype(str), "acres": pd.to_numeric(d.acreage, errors="coerce"),
                      "land_value": pd.to_numeric(d.asr_land, errors="coerce"), "bldg_value": pd.to_numeric(d.asr_impr, errors="coerce"),
                      "use": d.asr_landuse.astype(str), "public": d.taxstat.astype(str).str.upper().eq("E"),
                      "year_built": yr})
    u = pd.to_numeric(d.unitqty, errors="coerce").fillna(0)
    u = u.where(~pd.to_numeric(d.asr_landuse, errors="coerce").isin([26, 44]), 0)   # hotels (26), self-storage (44): rooms/units, not homes
    L["_yb"] = [(int(y) if y == y else 0,) for y in yr]
    L["_un"] = [(float(x),) for x in u]
    # SANDAG coordinates are state plane (feet), NAD83 California zone 6
    return points(L, d.x_coord, d.y_coord, crs=2230)


def hnl_lots() -> pd.DataFrame:
    P = X.read_vector(RP / "honolulu" / "parcels.geojson", dst=CRS)
    v = pd.read_csv(RP / "honolulu" / "assessed_values.csv", low_memory=False)
    vv = v.groupby("tmk")[["landvalue", "buildingvalue"]].sum()   # condo units (suffixes) summed to their parcel
    P["k"] = pd.to_numeric(P.tmk8num, errors="coerce")
    P = P.drop_duplicates("k")
    rx, ry = X.interior_points(list(P.geometry))
    L = pd.DataFrame({"city_name": "Honolulu", "acres": pd.to_numeric(P.gisacres, errors="coerce"),
                      "land_value": P.k.map(vv.landvalue), "bldg_value": P.k.map(vv.buildingvalue),
                      "use": "", "public": False, "year_built": np.nan, "tmk8": P.k, "x": rx, "y": ry}, index=P.index)
    L["_yb"] = [()] * len(L)
    L["_un"] = [()] * len(L)
    return L


def homes_between(L: pd.DataFrame, a: int, b: int) -> pd.Series:
    return pd.Series([sum(u for y, u in zip(ys, us) if a <= y <= b) for ys, us in zip(L["_yb"], L["_un"])], index=L.index, dtype=float)


def homes_before(L: pd.DataFrame, a: int) -> pd.Series:
    """Homes standing before the window: all homes on the lot except those built in or after its first year
    (buildings with an unknown year count as existing)."""
    return pd.Series([sum(u for y, u in zip(ys, us) if not (y >= a)) for ys, us in zip(L["_yb"], L["_un"])], index=L.index, dtype=float)


def implausible(D: pd.DataFrame) -> pd.Series:
    """New-home counts that cannot be right on their face: more than 2,000 new homes per acre (twice the densest towers
    in these cities), which catches the LA roll's placeholder counts (999, 1,001, 1,003 on small lots). Building value is
    not used: LA's roll often carries new buildings at a partial (in-construction) value. These lots are left out of the
    rates and listed; every lot with 100 or more new homes is also listed for a hand check."""
    new = D[["homes_before_win", "homes_after_win"]].max(axis=1)
    dense = (new / D.acres.where(D.acres > 0)) > 2000
    # real towers on small parcels (e.g. Seattle: 1,050 homes on 0.31 acre, $480M building) carry a building value of
    # $150,000+ per home; placeholder counts do not
    tower = (D.bldg_value / new.where(new > 0)) >= 150_000
    return dense.fillna(False) & ~tower.fillna(False) & (new >= 20)


def read_blocks_near(zip_path: Path, D: pd.DataFrame, columns: list[str] | None = None) -> pd.DataFrame:
    """Census blocks (file CRS NAD83) whose bounds meet the box of D's points in NAD83, in CRS 5070."""
    lon, lat = X.transform(D.x.values, D.y.values, CRS, 4269)
    b = X.read_vector(zip_path, columns=columns, bbox=(lon.min(), lat.min(), lon.max(), lat.max()))
    b["geometry"] = X.polys_to_crs(list(b.geometry), b.attrs["crs"], CRS)
    return b


def blocks_to_lots(D: pd.DataFrame, zip_path: Path) -> pd.Series:
    """2010 census block housing counts spread equally over the lots inside each block (lots outside any block get 0)."""
    b = read_blocks_near(zip_path, D)
    hu = b.columns[b.columns.str.upper() == "HOUSING10"][0]
    k = X.first_within(D.x.values, D.y.values, list(b.geometry))
    kk = pd.Series(np.where(k >= 0, k, np.nan), index=D.index)
    n = kk.value_counts()
    h = pd.Series(b[hu].values[np.maximum(k, 0)], index=D.index).where(k >= 0)
    return (h / kk.map(n)).reindex(D.index).fillna(0).astype(float)


# --------------------------------------------------------------------------- build

def build(case: str) -> pd.DataFrame:
    c = CASES[case]
    if c["metro"] == "la":
        box, state = (-118.95, 33.70, -117.65, 34.35), "06"
        reform_area = X.read_vector(RP / "la" / "toc_tiers_oct2017.geojson", dst=CRS)
        L = la_lots()
    elif c["metro"] == "sd":
        box, state = (-117.30, 32.53, -116.90, 32.95), "06"
        reform_area = X.read_vector(RP / "san_diego" / "transit_priority_areas_sandag_2022.geojson", dst=CRS)
        L = sd_lots()
    else:
        box, state = (-158.3, 21.25, -157.6, 21.75), "15"
        reform_area = pd.concat([X.read_vector(RP / "honolulu" / f, dst=CRS) for f in ("tod_zone_change_waipahu_tc.geojson", "tod_zone_change_west_loch.geojson")])
        L = hnl_lots()
    area = [f for f in reform_area.geometry if f]          # its union: membership tested part by part (union=True)

    if c["metro"] == "hnl":
        r = X.read_vector(RP / "honolulu" / "rail_stations.geojson", dst=CRS)
        S = pd.DataFrame({"stop_name": r.station_name_FEIS, "stop_type_text": "Rail (opened 2023 or later)", "x": r.x, "y": r.y})
        S["group"] = np.where(S.stop_name.str.contains("Waipahu Transit|West Loch"), "reform", "comparison")
        S["place"] = "Urban Honolulu"
    else:
        S = ntm_stations(box)
        S["place"] = place_of(S, state)
        S["group"] = np.where(S.place == c["reform_city"], "reform", np.where(S.place.isin(c["comparison_cities"]), "comparison", "other"))
        S = S[S.group != "other"].reset_index(drop=True)
    S["stop_id"] = np.arange(len(S))

    # lots within 1 mile of any kept stop
    i, d = X.nearest_lowest(L.x.values, L.y.values, S.x.values, S.y.values, MILE)
    ok = i >= 0
    D = L[ok].copy()
    D["stop_id"] = S.stop_id.values[i[ok]]
    D["group"] = S.group.values[i[ok]]
    D["dist_m"] = d[ok]
    D["band"] = pd.cut(D.dist_m, [-1, QUARTER, HALF, MILE], labels=["0-1/4", "1/4-1/2", "1/2-1"]).astype(str)
    D["in_reform_area"] = G.points_in_any(D.x.values, D.y.values, area, union=True)

    b0, b1 = c["before"]; a0, a1 = c["after"]
    if c["metro"] == "hnl":   # permits on both sides (the permit file is island-wide)
        import run_tod_station_area as SA
        pj = snap_points(SA.hnl_permits(), D, 60.0)
        for lab, (x, y) in {"homes_before_win": (b0, b1), "homes_after_win": (a0, a1)}.items():
            w = pj[pj.year.between(x, y)]
            D[lab] = w.groupby("index_right").units.sum().reindex(D.index).fillna(0)
        if "after_v2" in c:
            w = pj[pj.year.between(*c["after_v2"])]
            D["homes_after_v2"] = w.groupby("index_right").units.sum().reindex(D.index).fillna(0)
        D["homes_existing"] = blocks_to_lots(D, RAW / "tod_census_cases" / "tabblock2010_15_pophu.zip")
        D["source"] = "city permits (both sides); existing homes from 2010 census blocks spread over each block's lots"
    else:
        D["homes_before_win"] = homes_between(D, b0, b1)
        D["homes_after_win"] = homes_between(D, a0, a1)
        D["homes_existing"] = homes_before(D, b0)
        D["source"] = "county year built (both sides)"
    D["case"] = case
    D["implausible"] = implausible(D)
    apply_hand_check(D, case)
    EVENTS[case] = events(D, c)
    return D, S


EVENTS: dict[str, pd.DataFrame] = {}


def snap_points(p: pd.DataFrame, D: pd.DataFrame, max_m: float) -> pd.DataFrame:
    """Rows of p placed on the nearest lot of D within max_m (column index_right = D's index label); rows with no lot
    dropped (sjoin_nearest, inner). Ties go to the first lot in D's order."""
    i, _ = X.nearest_lowest(p.x.values, p.y.values, D.x.values, D.y.values, max_m)
    ok = i >= 0
    pj = p[ok].assign(index_right=D.index.values[i[ok]])
    # as before the port: the joined rows were de-duplicated on p's index, and p's index repeats where p was
    # concatenated from several files (LA's three permit downloads), so only the first placed row of each label is
    # kept (a quirk of the original code, kept so the tables do not change)
    return pj[~pj.index.duplicated()]


def events(D: pd.DataFrame, c: dict) -> pd.DataFrame:
    """One row per new-building record from 2000 on (owner, 17:33: keep permit and completion dates side by side and
    compute windows later). Completion rows come from county year built (buildings 1-5 on LA lots); permit rows from
    the city permit file where one exists (LA city side, Honolulu). Records are not matched across the two sources:
    each row has one date; `preferred` names the date type used on both sides of the comparison for that case."""
    rows = []
    if "_yb" in D and D["_yb"].map(len).sum():
        for ix, ys, us in zip(D.index, D["_yb"], D["_un"]):
            for y, u in zip(ys, us):
                if y >= 2000 and u > 0:
                    rows.append((ix, float(u), np.nan, float(y), "county year built"))
    pref = "completed"
    if c["metro"] in ("la", "hnl", "sd"):
        import run_tod_station_area as SA
        p = {"la": lambda: SA.permits("Los Angeles"), "hnl": SA.hnl_permits, "sd": SA.sd_permits}[c["metro"]]()
        p = p[p.year >= 2000]
        pj = snap_points(p, D, 60.0)
        rows += [(ix, float(u), float(y), np.nan, "city permits") for ix, u, y in zip(pj.index_right, pj.units, pj.year)]
        if c["metro"] == "hnl":
            pref = "permit"
    E = pd.DataFrame(rows, columns=["lot_index", "homes", "permit_year", "completed_year", "source"])
    E["preferred"] = pref
    E["hand_check"] = E.lot_index.map(D.get("hand_check", pd.Series(dtype=str)))
    return E


HAND_CHECK = REFERENCE / "tod_hand_check_corrections.csv"


def load_hand_check() -> pd.DataFrame:
    """The hand check of every lot with 100+ new homes, as committed in reference/tod_hand_check_corrections.csv
    (case, lot_index, window, class, homes_recorded, homes_corrected; the evidence notes and source links stay in the
    local working file data/processed/tod_station_area/hand_check_big_lots.csv). lot_index is this script's own row
    number for the case's lot table, not a parcel id. Stops with an error when the file is missing, so a rebuild
    cannot silently drop the corrections."""
    if not HAND_CHECK.exists():
        raise FileNotFoundError(f"{HAND_CHECK} is missing; the TOD hand-check corrections are required "
                                "(see docs/REBUILD.md)")
    return pd.read_csv(HAND_CHECK)


def apply_hand_check(D: pd.DataFrame, case: str, ai_helper_rows_not_for_counted_results: bool | None = None) -> None:
    """Stored-window corrections from reference/tod_hand_check_corrections.csv: 'wrong count' rows take the corrected
    number, 'duplicate' rows go to 0; other classes are only flagged (column hand_check).

    Counted builds apply only the scripted rule rows (New York and Philadelphia, scripts/build_tod_hand_check_rules.py);
    the AI-helper rows of the other places are not used (owner ruling 2026-12-11; the scripted check R1-R4 runs at model
    time in run_tod_station_model.event_windows). ai_helper_rows_not_for_counted_results=True (or the environment
    variable AI_HELPER_ROWS_NOT_FOR_COUNTED_RESULTS=1) restores the old behaviour: NOT FOR COUNTED RESULTS."""
    from missing_middleware.tod import big_lot_check as BL
    D["hand_check"] = ""
    h = load_hand_check()
    if not BL.legacy_on(ai_helper_rows_not_for_counted_results) and not case.startswith(BL.SCRIPTED_RULE_PREFIXES):
        return
    h = h[(h.case == case) & h.lot_index.isin(D.index)]
    for _, r in h.iterrows():
        col = "homes_after_win" if r["window"] == "after" else "homes_before_win"
        D.loc[r["lot_index"], "hand_check"] = r["class"]
        if r["class"] == "duplicate":
            D.loc[r["lot_index"], col] = 0.0
        elif r["class"] == "wrong count" and pd.notna(r["homes_corrected"]):
            D.loc[r["lot_index"], col] = float(r["homes_corrected"])


def rates(D: pd.DataFrame, years_b: int, years_a: int) -> pd.DataFrame:
    D = D[~D.implausible]
    g = D.groupby(["group", "band"]).agg(lots=("band", "size"), homes_existing=("homes_existing", "sum"),
                                          new_before=("homes_before_win", "sum"), new_after=("homes_after_win", "sum"),
                                          coverage=("in_reform_area", "mean"))
    g["rate_before"] = 1000 * g.new_before / years_b / g.homes_existing
    g["rate_after"] = 1000 * g.new_after / years_a / g.homes_existing
    g["change"] = g.rate_after - g.rate_before
    return g


def adapter_cases() -> dict:
    """Cases built by modules in scripts/station_cases/ (one module per group of cities). Each module defines
    CASES = {case: {"before": (y0, y1), "after": (y0, y1), ...}} and build(case) -> (D, S) in this file's schema."""
    import importlib
    out = {}
    for f in sorted((ROOT / "scripts" / "station_cases").glob("*.py")):
        if f.stem.startswith("_"):
            continue
        m = importlib.import_module(f"station_cases.{f.stem}")
        out.update({k: (m, v) for k, v in m.CASES.items()})
    return out


def main(argv=None) -> None:
    ext = adapter_cases()
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", choices=list(CASES) + list(ext), required=True)
    ap.add_argument("--out-dir", default=str(OUT), help="folder for lots_/events_ files (candidates: OUT/candidates)")
    a = ap.parse_args(argv)
    out = Path(a.out_dir)
    if a.case in ext:
        mod, cfg = ext[a.case]
        try:
            D, S = mod.build(a.case)
        except (OSError, urllib.error.URLError) as e:   # missing raw files, network or HTTP error (URLError: HTTPError too)
            if a.case != "charlotte_2019":
                raise
            # nothing is written or removed: the station model reads the licensed fallback copy
            # (reference/rehosted/tod_charlotte/, CC BY-NC-SA 4.0) when the counted tables are missing
            from missing_middleware.tod import charlotte_fallback as CF
            CF.log_live_failed("scripts/build_tod_station_lot_table.py", e,
                               "The station model will read reference/rehosted/tod_charlotte/ when the counted tables "
                               "are missing, or with --use-fallback.")
            raise SystemExit(3)
        CASES[a.case] = cfg
        D["implausible"] = D.get("implausible", False) | implausible(D)
    else:
        D, S = build(a.case)
    out.mkdir(parents=True, exist_ok=True)
    keep = [c for c in D.columns if c not in ("_yb", "_un", "x", "y", "geometry")] + ["x", "y"]
    # acres_land: stacked condo-unit records share their parcel's land (scripts/fix_tod_station_acres.py)
    from fix_tod_station_acres import add_acres_land
    add_acres_land(D[keep], case=a.case).to_parquet(out / f"lots_{a.case}.parquet")
    ev = EVENTS.get(a.case)
    if ev is None and a.case in ext:
        ev = getattr(ext[a.case][0], "EVENTS", {}).get(a.case)
    if ev is not None:
        ev.to_parquet(out / f"events_{a.case}.parquet")
        print(f"events: {len(ev):,} rows; homes by date type: permit {ev.loc[ev.permit_year.notna(), 'homes'].sum():,.0f}, "
              f"completed {ev.loc[ev.completed_year.notna(), 'homes'].sum():,.0f}")
    c = CASES[a.case]
    print(S.groupby(["group", "place"]).size().to_string())
    bad = D[D.implausible]
    print(f"implausible lots left out: {len(bad)}; homes after {bad.homes_after_win.sum():.0f}, before {bad.homes_before_win.sum():.0f}")
    print(bad[["city_name", "group", "band", "homes_before_win", "homes_after_win", "acres", "bldg_value"]].head(15).to_string())
    big = D[(D[["homes_before_win", "homes_after_win"]].max(axis=1) >= 100) & ~D.implausible]
    print(f"lots with 100+ new homes (hand-check list): {len(big)}; share of all new homes {big[['homes_before_win','homes_after_win']].sum().sum() / D[['homes_before_win','homes_after_win']].sum().sum():.2f}")
    print(rates(D, c["before"][1] - c["before"][0] + 1, c["after"][1] - c["after"][0] + 1).round(2).to_string())


if __name__ == "__main__":
    main()
