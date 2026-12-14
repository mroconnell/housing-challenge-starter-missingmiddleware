"""Test 1 of the TOD inclusion rule (district size), measured by script for two later-round candidates
(docs/tod/CANDIDATE_CODING_2026-12-11.md, audit fix 1): Seattle U District 2017 and Los Angeles Warner Center 2013.

Blind step: no permits, no new-home counts, no before/after windows are computed here. Only stops, lots, distance
bands and whether each lot lies in the upzoned area.

Method reused from the 11 (docs/tod/OPTION_D_PLAN.md section 2): the district share is the `coverage` of
scripts/run_tod_station_model.py case_effects(): the mean of the lot table's `in_reform_area` over the lots of the
0-1/4 mile band nearest a reform stop, minus the same mean over the lots nearest a comparison stop. Lot tables are
built with the same pieces as the station-area lot tables:
- Seattle: scripts/station_cases/cluster_north.py (stops_for, king_lots, _assign, dist_to_points <= 30 m), with a
  U District entry added in memory exactly as seattle_roosevelt_2012 was (reform stop opened after the windows);
- Los Angeles: scripts/build_tod_station_lot_table.py (la_lots from the LA County parcel file, G Line stations merged
  at 150 m, nearest kept stop within 1 mile, in_reform_area = lot point in the reform area).
Not applied (they need new-home counts): the `implausible` lot filter. Also reported: the land-acre share (acres
counted once, fix_tod_station_acres.land_once; no census fill).

    uv run --all-extras python scripts/measure_tod_later_round_share.py

Output: data/processed/tod_later_round/district_share_measured.csv (no parcel ids, owners or addresses).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from missing_middleware import geom as G  # noqa: E402
from missing_middleware import geom_extra_station as X  # noqa: E402
from missing_middleware.paths import RAW  # noqa: E402

OUT = ROOT / "data" / "processed" / "tod_later_round"
CRS = 5070
QUARTER, HALF, MILE = 402.0, 805.0, 1609.0
SQFT_ACRE, SQFT_HOME = 43560.0, 1000.0     # conventions (audit fix 2): 1,000 sq ft per home, 10 ft a floor, 80% coverage


def homes_per_acre_from_height(height_ft: float) -> float:
    """Committed rule for a zone with no density cap and no FAR on disk: floors = height / 10 ft, x 80% coverage."""
    return height_ft / 10.0 * 0.8 * SQFT_ACRE / SQFT_HOME


# --------------------------------------------------------------------------- Seattle U District 2017

ORD_UD = "ORD125267"
# zones met in the U District history. Density-capped zones: homes per acre from the cap; all others: the height rule
# (Seattle's FAR tables are not on disk). Heights: from the zone name (NC3-65 -> 65; SM-U 75-240 -> 75 base height,
# the first number, so tower bonuses are not counted); LR3 40 ft, MR 60 ft, LR1 30 ft (SMC 23.45, base heights).
SF_CAP = {"SF 5000": 5000.0}                # single-family: one home per 5,000 sq ft of lot


def seattle_zone_hpa(z: str) -> tuple[float, str]:
    z = re.sub(r"\s*\(.*?\)", "", str(z)).replace(" RC", "").replace("-RC", "").strip()
    z = re.sub(r"^(NC\d)P", r"\1", z)
    if z in SF_CAP:
        return SQFT_ACRE / SF_CAP[z], "density cap"
    if z in ("LR1", "LR2", "LR3", "L-3", "MR"):
        h = {"LR1": 30, "LR2": 30, "LR3": 40, "L-3": 40, "MR": 60}[z]
        return homes_per_acre_from_height(h), f"height {h} ft"
    m = re.search(r"[ -](\d+)(?:-\d+)?$", z)          # height after the zone letters: "NC3-75" -> 75, "SM-U 75-240" -> 75
    if m:
        h = float(m.group(1))
        return homes_per_acre_from_height(h), f"height {h:.0f} ft"
    return np.nan, "unknown"


def udistrict_polys() -> pd.DataFrame:
    """City of Seattle zoning layer polygons whose history lists Ordinance 125267, with the zone it set and the zone
    before it (as cluster_north.roosevelt_polys), kept where homes per acre rose."""
    z = X.read_vector(RAW / "tod_cases" / "seattle" / "zoning_current.geojson", dst=CRS)
    z = z[z.ZONINGHISTORY.astype(str).str.contains(ORD_UD)].copy()
    sets, befores = [], []
    for h in z.ZONINGHISTORY.astype(str):
        parts = [p.strip() for p in h.split(";")]
        i = next(k for k, p in enumerate(parts) if ORD_UD in p)
        sets.append(parts[i].split(",")[0].strip())
        befores.append(parts[i + 1].split(",")[0].strip() if i + 1 < len(parts) else "")
    z["zone_set"], z["zone_before"] = sets, befores
    z["hpa_before"] = [seattle_zone_hpa(b)[0] for b in z.zone_before]
    z["hpa_set"] = [seattle_zone_hpa(a)[0] for a in z.zone_set]
    z["upzoned"] = z.hpa_set > z.hpa_before
    return z.reset_index(drop=True)


def seattle() -> dict:
    import station_cases.cluster_north as CN
    case = "seattle_udistrict_2017"
    CN.META[case] = {"unit": case, "city": "Seattle", "metro": "king", "stops": "seattle", "state": "53",
                     "eff": 2017, "reform_stop": "U District", "reform_stop_opened": 2021}
    CN.CASES[case] = {"eff": 2017, "before": (2011, 2016), "after": (2018, 2022), "reform_city": "Seattle", "lot_model_unit": ""}
    zp = udistrict_polys()
    up = zp[zp.upzoned]
    print("U District polygons with ORD125267:", len(zp), "; upzoned (homes per acre rose):", len(up))
    print(zp.groupby(["zone_before", "zone_set", "upzoned"]).size().to_string())
    L = CN.king_lots().drop(columns=["_yb", "_un"])
    cx, cy = X.transform(np.array([-122.314]), np.array([47.661]), 4326, CRS)
    near = np.hypot(L.x - cx[0], L.y - cy[0]) < 3000
    inside = G.points_in_any(L.x.values[near], L.y.values[near], list(up.geometry), union=True)
    tp = np.c_[L.x.values[near][inside], L.y.values[near][inside]]
    orig_tp = CN.treated_points

    def treated_points():
        out = orig_tp()
        out[case] = tp
        return out
    CN.treated_points = treated_points
    S_all = CN.stops_for(case)
    nb = CN._assign(L, S_all, "Seattle")
    D = L.loc[nb.index].copy()
    D["stop_id"], D["dist_m"] = nb.stop_id.astype(int).values, nb.dist_m.values
    st = S_all.set_index("stop_id")
    D = D[st.excluded_reason.reindex(D.stop_id).eq("").values].copy()
    D["group"] = st.group.reindex(D.stop_id).values
    D["stop_name"] = st.stop_name.reindex(D.stop_id).values
    D["band"] = pd.cut(D.dist_m, [-1, QUARTER, HALF, MILE], labels=["0-1/4", "1/4-1/2", "1/2-1"]).astype(str)
    D["in_reform_area"] = CN.dist_to_points(D.x.values, D.y.values, tp) <= 30
    S = S_all[S_all.excluded_reason.eq("")]
    note = ("Ord. 125267 polygons in City zoning layer history (zone set vs zone before); upzoned where homes/acre rose "
            "(SF 5000 by density cap, others by height rule); King County parcel points (cluster_north.king_lots); "
            "stops: Link stations open by 2017 plus U District (opened 2021), cluster_north.stops_for")
    return {"place": "Seattle U District 2017", "D": D, "S": S, "note": note,
            "zoning_acres_upzoned": float(sum(X.areas(list(up.geometry)))) / 4046.86}


# --------------------------------------------------------------------------- LA Warner Center 2013

# G Line (Orange Line) opening years: 2005 original line; Chatsworth extension (Canoga, Sherman Way, Roscoe, Nordhoff,
# Chatsworth) June 2012
G_LINE_2012 = {"Canoga Station", "Sherman Way Station", "Roscoe Station", "Nordhoff Station", "Chatsworth Station"}


def la_stations() -> pd.DataFrame:
    import json
    import build_tod_station_lot_table as B
    gl = pd.DataFrame(json.load(open(RAW / "tod_census_cases" / "ntm_la_g_line.json")))
    g = B.points(gl[["stop_name"]].assign(stop_type_text="G Line (rapid)"), gl.stop_lon, gl.stop_lat)
    S = B.merge_stations(g.reset_index(drop=True), ["stop_name", "stop_type_text"])
    S["opened"] = np.where(S.stop_name.isin(G_LINE_2012), 2012, 2005)
    return S[S.opened <= 2013].reset_index(drop=True)


def la(rule: str, only_plan_stops: bool = False) -> dict:
    """rule "whole plan": case_la's Warner Center rule (every lot in the plan); "WC-zoned": only plan lots whose 2012
    zoning is a Warner Center plan district (the others kept their LA base zones, unchanged 2012 -> 2014);
    "level rose": case_la level() rose between the 2012 and 2014 snapshots."""
    import build_tod_station_lot_table as B
    from missing_middleware.tod import case_la as CL
    from missing_middleware.tod import cases as C
    spa = X.read_vector(CL.DIR / "specific_plans.geojson", dst=CRS)
    plan = [g for g, n in zip(spa.geometry, spa.SPA_NM) if n == "WARNER CENTER"]
    S = la_stations()
    L = B.la_lots().drop(columns=["_yb", "_un"])
    bx = np.hypot(L.x - S.x.mean(), L.y - S.y.mean()) < 40000
    L = L[bx].copy()
    in_plan = G.points_in_any(L.x.values, L.y.values, plan, union=True)
    if rule == "whole plan":
        reform = in_plan
    else:
        # zoning snapshots read as case_la._load does (Zoning Archive 2012 and 2014), joined to the lot points
        zb = C.polygons(CL.DIR / "zoning_wc_2012.geojson", CRS, make_valid=True)
        za = C.polygons(CL.DIR / "zoning_wc_2014.geojson", CRS, make_valid=True)
        idx = np.where(in_plan)[0]
        P = pd.DataFrame({"x": L.x.values[idx], "y": L.y.values[idx]})
        kb = X.first_within(P.x.values, P.y.values, list(zb.geometry))
        ka = X.first_within(P.x.values, P.y.values, list(za.geometry))
        colb, cola = CL._zone_col(zb), CL._zone_col(za)
        z12 = pd.Series(np.where(kb >= 0, zb[colb].values[np.maximum(kb, 0)], None))
        z14 = pd.Series(np.where(ka >= 0, za[cola].values[np.maximum(ka, 0)], None))
        if rule == "WC-zoned":
            hit = z12.map(CL.base_zone).eq("WC").values
        else:
            hit = (z14.map(CL.level) > z12.map(CL.level)).values
        reform = np.zeros(len(L), bool)
        reform[idx[hit]] = True
    tp = np.c_[L.x.values[reform], L.y.values[reform]]
    if len(tp):
        from scipy.spatial import cKDTree
        S["dist_upzoned_m"] = cKDTree(tp).query(np.c_[S.x, S.y])[0]
    else:
        S["dist_upzoned_m"] = np.inf
    S["group"] = np.where(S.dist_upzoned_m <= HALF, "reform", "comparison")
    if only_plan_stops:   # sensitivity: reform stops = only the stations inside or on the edge of the plan (within 100 m)
        S = S[(S.group == "comparison") | (S.dist_upzoned_m <= 100)].reset_index(drop=True)
    S["stop_id"] = np.arange(len(S))
    i, d = X.nearest_lowest(L.x.values, L.y.values, S.x.values, S.y.values, MILE)
    ok = i >= 0
    D = L[ok].copy()
    D["stop_id"], D["dist_m"] = S.stop_id.values[i[ok]], d[ok]
    D["group"], D["stop_name"] = S.group.values[i[ok]], S.stop_name.values[i[ok]]
    D["band"] = pd.cut(D.dist_m, [-1, QUARTER, HALF, MILE], labels=["0-1/4", "1/4-1/2", "1/2-1"]).astype(str)
    D["in_reform_area"] = reform[ok]
    note = (f"rule '{rule}'; plan boundary = City Planning Specific Plan Areas; LA County Assessor parcels "
            "(county_parcels.csv, as la_lots for LA TOC); G Line stations open by 2013 merged at 150 m; "
            "reform stops = within 1/2 mile of the reform lots; no out-of-city comparison (G Line is all in LA)")
    if only_plan_stops:
        note += "; SENSITIVITY: reform stops within 1/2 mile but over 100 m from the plan's lots dropped (their lots go to no stop)"
    tag = rule + (", plan-edge stops only" if only_plan_stops else "")
    return {"place": f"Los Angeles Warner Center 2013 ({tag})", "D": D, "S": S, "note": note}


# --------------------------------------------------------------------------- share

def share_row(r: dict) -> dict:
    from fix_tod_station_acres import land_once
    D = r["D"]
    D = D.assign(acres_land=land_once(D.x.values, D.y.values, D.acres.values)[0])
    q = D[D.band == "0-1/4"]
    rf, cp = q[q.group == "reform"], q[q.group == "comparison"]
    cov_r, cov_c = rf.in_reform_area.mean(), (cp.in_reform_area.mean() if len(cp) else 0.0)
    ac = rf.acres_land.sum()
    ac_up = rf.loc[rf.in_reform_area, "acres_land"].sum()
    ac_c = cp.acres_land.sum()
    ac_c_up = cp.loc[cp.in_reform_area, "acres_land"].sum()
    S = r["S"]
    if not len(rf):                                     # no upzoned lot near any stop under this rule: nothing upzoned
        cov_r, ac, ac_up = 0.0, 0.0, 0.0
    share = cov_r - cov_c
    return {"place": r["place"],
            "reform_stops": "; ".join(sorted(S.loc[S.group == "reform", "stop_name"].astype(str).unique())),
            "comparison_stops_n": int((S.group == "comparison").sum()),
            "quarter_mile_lots": len(rf), "quarter_mile_lots_upzoned": int(rf.in_reform_area.sum()),
            "quarter_mile_lot_acres": round(ac, 1), "upzoned_lot_acres": round(ac_up, 1),
            "lot_share_reform": round(cov_r, 4), "lot_share_comparison": round(cov_c, 4),
            "district_share": round(share, 4),
            "acre_share": round(ac_up / ac, 4) if ac else 0.0,
            "acre_share_minus_comparison": round(ac_up / ac - (ac_c_up / ac_c if ac_c else 0.0), 4) if ac else 0.0,
            "passes_test1_under_30pct": bool(share < 0.30) if len(rf) and rf.in_reform_area.any() else "n/a (nothing upzoned under this rule)",
            "method_notes": r["note"] + ". district_share = lot-count coverage, reform minus comparison stops, 0-1/4 mile "
                            "band (run_tod_station_model.case_effects 'coverage'); implausible-lot filter not applied "
                            "(needs new-home counts); acre shares use acres counted once (land_once, no census fill)"}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    s = seattle()
    rows.append(share_row(s))
    for rule in ("whole plan", "WC-zoned", "level rose"):
        rows.append(share_row(la(rule)))
    rows.append(share_row(la("whole plan", only_plan_stops=True)))
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "district_share_measured.csv", index=False)
    print(df.drop(columns="method_notes").to_string())
    print(f"U District zoning-polygon acres upzoned: {s['zoning_acres_upzoned']:.1f}")


if __name__ == "__main__":
    main()
