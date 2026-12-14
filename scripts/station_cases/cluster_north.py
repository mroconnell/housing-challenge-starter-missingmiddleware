"""Station-area lot tables for the northern cluster cases (docs/tod/STATION_AREA_PLAN.md: LOCKED, audit section G,
owner answers of 15:57, step C).

Cases and windows come from the lot model's table (data/processed/tod_lot_model/lots_rebuilt_halfmile.parquet), exactly
as case_windows() in scripts/run_tod_station_area.py: before = window_first..eff-1, after = eff+1..window_last.

    seattle_othello_2012      lot-model unit seattle_nbh_othello_2012
    seattle_mount_baker_2014  lot-model unit seattle_mount_baker_2014
    bellevue_belred_2009      lot-model unit bellevue_belred_2009
    stpaul_2011               lot-model unit stpaul (reform year 2011 in the lot model, not 2012)
    charlotte_2019            lot-model unit charlotte
    seattle_roosevelt_2012    not a lot-model unit (added 2026-11-02, docs/tod/OPTION_D_CANDIDATES.md): windows set by
                              the same rule (before = eff-6..eff-1, after = eff+1..eff+5); upzoned area from the City
                              zoning layer (see roosevelt_points)

Upzoned area: the lot model's treated lots (as points, the same input as upzoned_points()); a lot is in the reform
area if it lies within 30 m of a treated lot point.

Seattle Roosevelt: the light rail station opened in 2021, after the windows (owner rule: a trait, not a disqualifier).
Its reform stop is the Roosevelt station site (META reform_stop); the comparison stops follow the Seattle rule (Link
stations open by the reform year), with Othello (2012) and Mount Baker (2014) stops left out as contaminated.

Stops (platforms within 150 m merged into one station; the case's rail_stops.geojson, BTS national transit map):
- reform stops: stops of the reform city within 1/2 mile (805 m) of the upzoned area;
- comparison stops, two kinds (column comparison_kind): "out-of-city" = same-type stops in other cities of the metro
  where county year-built data exists (King County cities for Seattle and Bellevue), and "in-city" = the reform city's
  other same-type stops (the LOCKED plan keeps the in-city comparison and adds out-of-city stops where possible).
- "Same type" means the same line status in the reform year: Seattle, stations open by the reform year (Central Link,
  opened 2009); Bellevue, stations of East Link as approved by voters in 2008 (none open until 2024); Saint Paul, the
  Green Line (opened 2014); Charlotte, LYNX Blue Line stations plus CityLYNX Gold Line streetcar stops (flagged:
  streetcar is a different mode; the Blue Line alone leaves only two comparison stations).
- stops within 1/2 mile of another lot-model case's upzoned area in the same city whose reform year falls inside this
  case's windows are left out (Seattle: Othello and Mount Baker are each other's contaminated neighbours); lots nearest
  to them are dropped, not reassigned.
Each lot is matched to the nearest stop on its own side: lots in the reform city to the reform city's stops, lots in
other cities to the out-of-city comparison stops.

Saint Paul: Minneapolis was the planned out-of-city comparison, but the Hennepin County parcel points carry no homes
(NUM_UNITS is 0 on every row, DWELL_TYPE empty), so Saint Paul uses in-city comparison stops only (downtown).

Homes:
- King County (Seattle, Bellevue, comparison cities): Assessor extracts, year built x homes per record:
  residential buildings (NbrLivingUnits, YrBuilt), apartment complexes (NbrUnits, YrBuilt), condo complexes (residential
  unit records counted per complex, complex YrBuilt; placed on the complex's Major+0000 parcel). Records whose parcel
  has no point are placed at the mean point of their Major (plat). Condo complex NbrUnits is not used: mixed-use
  complexes count shops and parking in it.
- Saint Paul: city parcel file (LivingUnit, YearBuilt).
- Charlotte: no homes field in the county parcel file, so new homes come from county building permits (permit year,
  both sides in-city) placed on the nearest lot within 60 m; existing homes = 2010 Census block homes (HOUSING10)
  spread over the block's residential lots built before 2010 by building value, plus homes permitted 2010 to the year
  before the before window.
Parcel ids stay in data/ (lot tables are written by the builder to data/processed/).
"""
from __future__ import annotations

import json
import os
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from missing_middleware import geom_extra_station as X  # noqa: E402
from missing_middleware.paths import RAW  # noqa: E402

CRS = 5070
QUARTER, HALF, MILE = 402.0, 805.0, 1609.0
RP = RAW / "tod_radius_programs"
TC = RAW / "tod_cases"
LOTS = ROOT / "data" / "processed" / "tod_lot_model" / "lots_rebuilt_halfmile.parquet"

META = {
    "seattle_othello_2012": {"unit": "seattle_nbh_othello_2012", "city": "Seattle", "metro": "king", "stops": "seattle", "state": "53"},
    "seattle_mount_baker_2014": {"unit": "seattle_mount_baker_2014", "city": "Seattle", "metro": "king", "stops": "seattle", "state": "53"},
    "bellevue_belred_2009": {"unit": "bellevue_belred_2009", "city": "Bellevue", "metro": "king", "stops": "bellevue", "state": "53"},
    "stpaul_2011": {"unit": "stpaul", "city": "Saint Paul", "metro": "stpaul", "stops": "stpaul", "state": "27"},
    "charlotte_2019": {"unit": "charlotte", "city": "Charlotte", "metro": "clt", "stops": "charlotte", "state": "37"},
    # not in the lot model: eff from the City zoning layer (Ordinance 123816, effective 2012-03-02); reform stop opened 2021
    "seattle_roosevelt_2012": {"unit": "seattle_roosevelt_2012", "city": "Seattle", "metro": "king", "stops": "seattle", "state": "53",
                               "eff": 2012, "reform_stop": "Roosevelt", "reform_stop_opened": 2021},
}
PLACE = {"Seattle": "Seattle", "Bellevue": "Bellevue", "Saint Paul": "St. Paul", "Charlotte": "Charlotte"}

# Link station opening years (Sound Transit service changes) and the 2008 voter-approved East Link stations
LINK_OPENED = {**{s: 2009 for s in ("Westlake", "Symphony", "Pioneer Square", "Int'l Dist/Chinatown", "Stadium", "SODO",
                                    "Beacon Hill", "Mount Baker", "Columbia City", "Othello", "Rainier Beach",
                                    "Tukwila Int'l Blvd", "SeaTac/Airport")},
               **{s: 2016 for s in ("Univ of Washington", "Capitol Hill", "Angle Lake")}}
EAST_LINK_ST2 = ("South Bellevue", "East Main", "Bellevue Downtown", "Wilburton", "Spring District", "BelRed",
                 "Overlake Village", "Redmond Technology", "Mercer Island", "Judkins Park")
# comparison cities with their own station-area rezoning inside the window (flagged, shown in S.own_tod_rezoning)
OWN_TOD = {"Overlake Village": "yes: Redmond Overlake plan and zoning 2007-2011", "Redmond Technology": "yes: Redmond Overlake plan 2007-2011",
           "Tukwila Int'l Blvd": "not checked", "SeaTac/Airport": "not checked", "Mercer Island": "not checked",
           "Judkins Park": "not checked"}


WINDOWS_CSV = ROOT / "reference" / "tod_station_windows_north.csv"   # committed copy of _windows() (clean checkout)


def write_windows_csv(path: Path = WINDOWS_CSV) -> Path:
    """Save the windows read from the lot model's table, so a clean checkout (no data/) can still read them: the
    rehosted fallback copies need each case's windows (missing_middleware/tod/rehosted_fallback.py writes this)."""
    rows = [{"case": c, "eff": w["eff"], "before_first": w["before"][0], "before_last": w["before"][1],
             "after_first": w["after"][0], "after_last": w["after"][1], "reform_city": w["reform_city"],
             "lot_model_unit": w["lot_model_unit"]} for c, w in CASES.items()]
    pd.DataFrame(rows).to_csv(path, index=False)
    return path


def _windows() -> dict:
    if not LOTS.exists() and WINDOWS_CSV.exists():
        # clean checkout: the lot model's table is not on disk; read the committed copy of the same windows
        t = pd.read_csv(WINDOWS_CSV, keep_default_na=False)
        return {r.case: {"eff": int(r.eff), "before": (int(r.before_first), int(r.before_last)),
                         "after": (int(r.after_first), int(r.after_last)), "reform_city": r.reform_city,
                         "lot_model_unit": r.lot_model_unit} for r in t.itertuples()}
    d = pd.read_parquet(LOTS, columns=["unit", "eff_year", "window_first", "window_last", "placebo"])
    d = d[d.placebo != 1].drop_duplicates("unit").set_index("unit")
    out = {}
    for case, m in META.items():
        if m["unit"] not in d.index:          # not a lot-model unit: the lot model's rule (6 years before, 5 after)
            e = int(m["eff"])
            out[case] = {"eff": e, "before": (e - 6, e - 1), "after": (e + 1, e + 5), "reform_city": m["city"], "lot_model_unit": ""}
            continue
        r = d.loc[m["unit"]]
        e = int(r.eff_year)
        out[case] = {"eff": e, "before": (int(r.window_first), e - 1), "after": (e + 1, int(r.window_last)),
                     "reform_city": m["city"], "lot_model_unit": m["unit"]}
    return out


CASES = _windows()

# Shared-station rule (audit, 2026-12-11, set before any effect): "A station within 1/2 mile of the upzoned lots of two
# cases in the same city, whose reform years fall in each other's windows, is left out of both cases (lots nearest it
# dropped)." Pre-registered patch for the original places, OFF by default (a change to the originals is the owner's
# call). Turn on with the environment variable TOD_SHARED_STATION_RULE=1 (the builder's --shared-station-rule flag,
# once added to build_tod_station_lot_table.py, should set it); counts in docs/tod/CANDIDATE_CODING_2026-12-11.md.
SHARED_STATION_RULE = os.environ.get("TOD_SHARED_STATION_RULE") == "1"


def mutual(c: dict, o: dict) -> bool:
    """Each case's reform year falls inside the other's before..after span."""
    return c["before"][0] <= o["eff"] <= c["after"][1] and o["before"][0] <= c["eff"] <= o["after"][1]
# one row per new-building record placed on a lot of D, any year from 2000 on (owner: keep data, compute windows later)
EVENTS: dict[str, pd.DataFrame] = {}


# --------------------------------------------------------------------------- upzoned land

def treated_points() -> dict[str, np.ndarray]:
    """Treated lot points of each lot-model unit, an (n, 2) array in CRS 5070 (plus Seattle Roosevelt, roosevelt_points)."""
    D = pd.read_parquet(LOTS, columns=["city", "unit", "treated", "x5070", "y5070", "placebo"])
    D = D[(D.treated == 1) & (D.placebo != 1)]
    out = {str(u): np.c_[g.x5070.values, g.y5070.values] for u, g in D.groupby("unit")}
    out["seattle_roosevelt_2012"] = roosevelt_points()
    return out


def _zone(z: str) -> str:
    """Base zone without suffixes: "NC3P-65 (1.3)" -> "NC3-65", "LR3 RC" -> "LR3" (P = pedestrian designation, RC =
    residential-commercial; neither changes height or density)."""
    z = re.sub(r"\s*\(.*?\)", "", str(z)).replace(" RC", "").strip()
    return re.sub(r"^(NC\d)P", r"\1", z)


def roosevelt_polys() -> pd.DataFrame:
    """Polygons of the City of Seattle zoning layer (Current_Land_Use_Zoning_Detail_2; data/raw/tod_cases/seattle/
    zoning_current.geojson, manifest there) whose history lists Ordinance 123816 (Roosevelt rezone, effective
    2012-03-02), as in scripts/run_tod_census_grow.py, kept only where the ordinance changed the base zone (e.g. SF 5000
    -> LR3, LR2 -> NC3-65, NC3-65 -> NC3-85). Polygons where it kept the zone and changed only a suffix or the P
    designation are left out. Columns zone_before, zone_set, geometry (CRS 5070)."""
    z = X.read_vector(TC / "seattle" / "zoning_current.geojson", dst=CRS)
    z = z[z.ZONINGHISTORY.astype(str).str.contains("ORD123816")].copy()
    sets, befores = [], []
    for h in z.ZONINGHISTORY.astype(str):
        parts = [p.strip() for p in h.split(";")]
        i = next(k for k, p in enumerate(parts) if "ORD123816" in p)
        sets.append(parts[i].split(",")[0].strip())
        befores.append(parts[i + 1].split(",")[0].strip() if i + 1 < len(parts) else "")
    z["zone_set"], z["zone_before"] = sets, befores
    up = [_zone(a) != _zone(b) for a, b in zip(z.zone_set, z.zone_before)]
    return z[up].reset_index(drop=True)[["zone_before", "zone_set", "geometry"]]


_RV: list = []


def roosevelt_points() -> np.ndarray:
    """King County parcel points inside the Roosevelt upzoned polygons: the treated lot points of the case."""
    if not _RV:
        from missing_middleware import geom as G
        P = pd.read_csv(RP / "king" / "parcels.csv", usecols=["MAJOR", "MINOR", "LAT", "LON"], dtype=str).dropna(subset=["LAT"])
        P = P.drop_duplicates(["MAJOR", "MINOR"])
        x, y = X.transform(P.LON.astype(float).values, P.LAT.astype(float).values, 4326, CRS)
        lon, lat = -122.317, 47.676                          # box around the station before the polygon test
        cx, cy = X.transform(np.array([lon]), np.array([lat]), 4326, CRS)
        near = np.hypot(x - cx[0], y - cy[0]) < 3000
        inside = G.points_in_any(x[near], y[near], list(roosevelt_polys().geometry), union=True)
        _RV.append(np.c_[x[near][inside], y[near][inside]])
    return _RV[0]


def dist_to_points(x, y, pts: np.ndarray) -> np.ndarray:
    """Distance from each point to the nearest of pts (the distance to their union)."""
    return cKDTree(pts).query(np.c_[x, y])[0]


def lonlat_points(df: pd.DataFrame, lon, lat, crs=4326) -> pd.DataFrame:
    df = df.copy()
    df["x"], df["y"] = X.transform(np.asarray(lon, float), np.asarray(lat, float), crs, CRS)
    return df


# --------------------------------------------------------------------------- stops

def stations(name: str) -> pd.DataFrame:
    g = X.read_vector(TC / name / "rail_stops.geojson", dst=CRS)
    g = g[g.x.notna()].reset_index(drop=True)
    cx, cy, i = X.merge_stops(g.x.values, g.y.values, 75.0)
    j = g[["stop_name", "stop_type_text"]].iloc[i].reset_index(drop=True)
    j["x"], j["y"] = cx, cy
    j["stop_type_text"] = j.stop_type_text.str.strip('"')
    return j


def place_of(g: pd.DataFrame, state: str) -> pd.Series:
    p = X.read_vector(RAW / "census_cb_2024" / "cb_2024_us_place_500k.zip", dst=CRS, columns=["NAME", "STATEFP"])
    p = p[p.STATEFP == state].reset_index(drop=True)
    k = X.first_within(g.x.values, g.y.values, list(p.geometry))
    return pd.Series(np.where(k >= 0, p.NAME.values[np.maximum(k, 0)], None), index=g.index, dtype=object).where(k >= 0)


def city_hall(city: str) -> tuple[float, float]:
    import run_tod_station_area as SA
    _, _, la, lo = SA.CITIES[city]
    x, y = X.transform([lo], [la], 4326, CRS)
    return float(x[0]), float(y[0])


def stops_for(case: str) -> pd.DataFrame:
    m, c = META[case], CASES[case]
    S = stations(m["stops"])
    S["place"] = place_of(S, m["state"])
    nm = S.stop_name.str.replace(" Station", "", regex=False)
    if m["metro"] == "king":
        if case.startswith("seattle"):
            same = nm.map(LINK_OPENED).le(c["eff"])          # open by the reform year
            if m.get("reform_stop"):                         # the case's own station, opened after the windows
                same = same | nm.eq(m["reform_stop"])
        else:
            same = nm.isin(EAST_LINK_ST2)                       # approved 2008, none open in the window
        S["stop_type_text"] = np.where(case.startswith("seattle"), "Link light rail (open)", "Link light rail (approved 2008, opened 2024+)")
        if m.get("reform_stop"):
            S.loc[nm.eq(m["reform_stop"]), "stop_type_text"] = f"Link light rail (opened {m['reform_stop_opened']}, after the windows)"
    elif m["metro"] == "stpaul":
        green = S.place.eq("St. Paul") | nm.isin(["Prospect Park", "Stadium Village", "East Bank", "West Bank"])
        same = green & S.place.eq("St. Paul")                  # Minneapolis: no homes counts in the Hennepin file
        S["stop_type_text"] = "Green Line light rail (opened 2014)"
    else:
        same = pd.Series(True, index=S.index)
        S["stop_type_text"] = np.where(S.stop_name.str.contains("CityLYNX"), "CityLYNX Gold Line streetcar", "LYNX Blue Line light rail")
    S = S[same].copy()
    tp = treated_points()
    S["dist_upzoned_m"] = np.round(dist_to_points(S.x.values, S.y.values, tp[m["unit"]]), 0)
    in_city = S.place.eq(PLACE[m["city"]])
    S["group"] = np.where(in_city & (S.dist_upzoned_m <= HALF), "reform", "comparison")
    S["comparison_kind"] = np.where(S.group == "reform", "", np.where(in_city, "in-city", "out-of-city"))
    # contaminated: near another case's upzoned land in this city, reformed inside this case's windows
    S["excluded_reason"] = ""
    for other, om in META.items():
        if other == case or om["city"] != m["city"]:
            continue
        if c["before"][0] <= CASES[other]["eff"] <= c["after"][1]:
            near = dist_to_points(S.x.values, S.y.values, tp[om["unit"]]) <= HALF
            S.loc[near & (S.group == "comparison"), "excluded_reason"] = f"own rezoning {CASES[other]['eff']} ({other})"
    if SHARED_STATION_RULE:      # see SHARED_STATION_RULE: reform stations shared with a mutual-window case, left out
        for other, om in META.items():
            if other == case or om["city"] != m["city"] or not mutual(c, CASES[other]):
                continue
            both = (S.group == "reform") & (dist_to_points(S.x.values, S.y.values, tp[om["unit"]]) <= HALF)
            S.loc[both & S.excluded_reason.eq(""), "excluded_reason"] = f"shared station rule ({other})"
    S["own_tod_rezoning"] = nm.map(OWN_TOD).reindex(S.index).fillna("")
    hx, hy = city_hall(m["city"])
    S["downtown"] = np.hypot(S.x - hx, S.y - hy) <= MILE
    S = S.reset_index(drop=True)
    S["stop_id"] = np.arange(len(S))
    return S


# --------------------------------------------------------------------------- King County lots

def _kc(zname: str, fname: str, cols: list[str]) -> pd.DataFrame:
    d = pd.read_csv(zipfile.ZipFile(RP / "king" / zname).open(fname), dtype=str, encoding="latin1", usecols=cols)
    for k in d.columns:
        d[k] = d[k].str.strip()
    d["Major"] = d.Major.str.zfill(6)
    if "Minor" in d:
        d["Minor"] = d.Minor.str.zfill(4)
    return d


CONDO_RES_UNIT_TYPES = {1, 2, 3, 4, 15, 26, 27, 29, 30, 31}   # unit types with bedrooms/living area (not parking, storage, moorage, commercial)
PUBLIC_KC = re.compile(r"Govern|Public|Right of Way|Easement|Utility", re.I)


def king_records() -> pd.DataFrame:
    """One row per building record: key (Major+Minor), year built, homes, kind."""
    rb = _kc("Residential_Building.zip", "EXTR_ResBldg.csv", ["Major", "Minor", "NbrLivingUnits", "YrBuilt"])
    ap = _kc("Apartment_Complex.zip", "EXTR_AptComplex.csv", ["Major", "Minor", "NbrUnits", "YrBuilt"])
    cc = _kc("Condo_Complex_and_Units.zip", "EXTR_CondoComplex.csv", ["Major", "NbrUnits", "YrBuilt", "ComplexType"])
    cu = _kc("Condo_Complex_and_Units.zip", "EXTR_CondoUnit2.csv", ["Major", "Minor", "UnitType"])
    cu = cu[pd.to_numeric(cu.UnitType, errors="coerce").isin(CONDO_RES_UNIT_TYPES)]
    cc["units"] = cc.Major.map(cu.groupby("Major").size()).fillna(0)
    # complex types 2 and 5 (and 4, 6) are mostly rental buildings under a condo regime: the homes sit in one or two
    # condo "units" (e.g. "440 Res Units w/ retail over parking": 2 unit records), and the complex's NbrUnits holds the
    # homes. Type 1 (flats, townhouses) NbrUnits can be a multi-Major project total, so unit records are used there.
    n = pd.to_numeric(cc.NbrUnits, errors="coerce").fillna(0)
    regime = cc.ComplexType.isin(["2", "4", "5", "6"])
    cc["units"] = np.where(regime, np.maximum(cc.units, n), cc.units)
    rb = rb[~(rb.Major.isin(set(cc.Major)) & (rb.Minor == "0000"))]   # house record on a condo complex's own parcel
    R = pd.concat([
        pd.DataFrame({"key": rb.Major + rb.Minor, "major": rb.Major, "yb": rb.YrBuilt, "units": rb.NbrLivingUnits, "kind": "house"}),
        pd.DataFrame({"key": ap.Major + ap.Minor, "major": ap.Major, "yb": ap.YrBuilt, "units": ap.NbrUnits, "kind": "apartment"}),
        pd.DataFrame({"key": cc.Major + "0000", "major": cc.Major, "yb": cc.YrBuilt, "units": cc.units, "kind": "condo"}),
    ], ignore_index=True)
    R["yb"] = pd.to_numeric(R.yb, errors="coerce").fillna(0).astype(int)
    R["units"] = pd.to_numeric(R.units, errors="coerce").fillna(0).astype(float)
    return R[R.units > 0]


def king_lots() -> pd.DataFrame:
    P = pd.read_csv(RP / "king" / "parcels.csv", dtype={"MAJOR": str, "MINOR": str, "PIN": str}, low_memory=False)
    P["key"] = P.MAJOR.str.zfill(6) + P.MINOR.str.zfill(4)
    P["major"] = P.MAJOR.str.zfill(6)
    P = P.drop_duplicates("key")
    R = king_records()
    has_pt = P.LAT.notna()
    # records on parcels without a point: place at the mean point of the Major (plat); else dropped (counted)
    Pp = P[has_pt]
    maj = Pp.groupby("major")[["LAT", "LON"]].mean()
    lost = R[~R.key.isin(set(Pp.key))]
    can = lost[lost.major.isin(maj.index)]
    print(f"King records without a parcel point: {len(lost)} ({lost.units.sum():.0f} homes); placed at their plat: "
          f"{can.units.sum():.0f}; dropped: {lost.units.sum() - can.units.sum():.0f}", flush=True)
    extra = pd.DataFrame({"key": can.key.unique()})
    extra["major"] = extra.key.str[:6]
    extra = extra.join(maj, on="major")
    extra = extra.merge(P[["key", "CTYNAME", "LOTSQFT", "APPRLNDVAL", "APPR_IMPR", "PREUSE_DESC"]], on="key", how="left")
    extra["CTYNAME"] = extra.CTYNAME.fillna(extra.major.map(Pp.groupby("major").CTYNAME.first()))
    L = pd.concat([Pp[["key", "LAT", "LON", "CTYNAME", "LOTSQFT", "APPRLNDVAL", "APPR_IMPR", "PREUSE_DESC"]], extra.drop(columns="major")], ignore_index=True)
    L["placed"] = np.where(L.key.isin(set(Pp.key)), "parcel point", "plat mean point")
    g = R.groupby("key")
    yb = g.yb.apply(tuple)
    un = g.units.apply(tuple)
    kinds = g.kind.agg(lambda k: "+".join(sorted(set(k))))
    out = pd.DataFrame({
        "lot_key": L.key, "city_name": L.CTYNAME.astype(str).str.title().replace({"Seatac": "SeaTac", "Nan": None}),
        "acres": pd.to_numeric(L.LOTSQFT, errors="coerce") / 43560.0,
        "land_value": pd.to_numeric(L.APPRLNDVAL, errors="coerce"), "bldg_value": pd.to_numeric(L.APPR_IMPR, errors="coerce"),
        "use": L.PREUSE_DESC.astype(str).str.strip(), "public": L.PREUSE_DESC.astype(str).str.contains(PUBLIC_KC),
        "placed": L.placed, "record_kind": L.key.map(kinds).fillna(""),
    })
    out = lonlat_points(out, L.LON, L.LAT)
    out["_yb"] = [t if isinstance(t, tuple) else () for t in L.key.map(yb)]
    out["_un"] = [t if isinstance(t, tuple) else () for t in L.key.map(un)]
    out["year_built"] = [min([y for y in t if y > 0], default=np.nan) for t in out["_yb"]]
    return out


# --------------------------------------------------------------------------- Saint Paul lots

def stpaul_lots() -> pd.DataFrame:
    d = pd.read_csv(RP / "saint_paul" / "parcels.csv", low_memory=False)
    yb = pd.to_numeric(d.YearBuilt, errors="coerce")
    un = pd.to_numeric(d.LivingUnit, errors="coerce").fillna(0)
    # hotels and nursing homes (rooms and beds, not homes) are left out, as in the permit sources
    beds = (d.LandUseCodeDescription.fillna("") + " " + d.DwellingType.fillna("")).str.contains("HOTEL|MOTEL|NURSING HOME", case=False)
    print(f"Saint Paul living units on hotel or nursing-home parcels left out: {un[beds].sum():.0f}", flush=True)
    un = un.where(~beds, 0)
    L = pd.DataFrame({
        "lot_key": d.ParcelID.astype(str), "city_name": "Saint Paul",
        "acres": pd.to_numeric(d.ParcelSquareFeet, errors="coerce") / 43560.0,
        "land_value": pd.to_numeric(d.EMVLand, errors="coerce"), "bldg_value": pd.to_numeric(d.EMVBuilding, errors="coerce"),
        "use": d.LandUseCodeDescription.astype(str), "public": d.OwnershipCategory.astype(str).ne("Unknown") | d.TaxExemptYN.eq("Y"),
        "year_built": yb.where(yb > 0), "record_kind": d.DwellingType.astype(str), "placed": "parcel point",
    })
    L = lonlat_points(L, d.Longitude, d.Latitude)
    L["_yb"] = [((int(y) if y == y else 0),) for y in yb]
    L["_un"] = [(float(u),) for u in un]
    return L


# --------------------------------------------------------------------------- Charlotte lots

PUBLIC_CLT = re.compile(r"COUNTY|MUNICIPAL|SCHOOL - PUBLIC|RIGHT OF WAY|STATE|FEDERAL|CITY|COS NO", re.I)
RES_CLT = re.compile(r"SINGLE FAMILY|TOWN HOUSE  SFR|CONDOMINIUM$|CONDOMINIUM HIGH|CONDOMINIUM WATER|MULTI FAM|MOBILE HOME|RURAL HOMESITE|DUPLEX", re.I)


def charlotte_lots() -> pd.DataFrame:
    d = pd.read_csv(RP / "mecklenburg" / "parcels.csv", low_memory=False)
    d["sy"] = pd.to_numeric(d.structyear, errors="coerce").where(lambda s: s > 1700)
    g = d.groupby("parno")
    d = g.first().assign(year_built=g.sy.min()).reset_index()
    return lonlat_points(pd.DataFrame({
        "lot_key": d.parno.astype(str), "city_name": d.scity.astype(str).str.title(),
        "acres": pd.to_numeric(d.gisacres, errors="coerce"),
        "land_value": pd.to_numeric(d.landval, errors="coerce"), "bldg_value": pd.to_numeric(d.improvval, errors="coerce"),
        "use": d.parusedesc.astype(str), "public": d.parusedesc.astype(str).str.contains(PUBLIC_CLT),
        "year_built": d.year_built, "record_kind": "", "placed": "parcel point",
    }), d.cx, d.cy)


STAGED = r"level|lvl|fl(?:oo)?r\b|story|podium|upfit|shell|core|F/F|\bS/C\b|units? \d|residential units"


def charlotte_permits() -> pd.DataFrame:
    """County building permits with homes (case_charlotte.load_permits: new residential buildings, placeholders out),
    points in CRS 5070 with year, units and the permit's parcel number.

    Staged permits: a mid- or high-rise is often permitted floor by floor ("Level 3 Units", "2nd FLR", "Shell", "F/F
    upfit"), and several of these permits repeat the whole building's home count (e.g. five same-day "Level 1-5"
    permits each with 70 homes). Among permits whose name marks a stage, only one per parcel, home count and year is
    kept. Separate buildings of a garden complex ("Building 1", "Building 2", same count, same day) are real and kept.
    Against the Census permit survey (Mecklenburg County office): raw 0.95 (2013-18) and 1.24 (2020-24); after this
    rule 0.88 and 0.95 (see census_check)."""
    from missing_middleware.tod import case_charlotte as CC
    d = CC.load_permits()
    staged = d.projname.astype(str).str.contains(STAGED, case=False)
    d = d[~(staged & d.duplicated(["parcelnum", "units", "year"]))]
    g = lonlat_points(d[["year", "units"]].assign(parcelnum=d.parcelnum.astype(str)), d.X.astype(float), d.Y.astype(float), crs=2264)
    return g.reset_index(drop=True)


def census_existing(D: pd.DataFrame, all_lots: pd.DataFrame, state: str) -> pd.Series:
    """2010 Census block homes spread over the block's residential lots standing in 2010, by building value
    (all lots of the block if none is residential; equally if values are missing)."""
    f = RAW / "tod_census_cases" / f"tabblock2010_{state}_pophu.zip"
    bx = np.array([D.x.min(), D.x.max()]); by = np.array([D.y.min(), D.y.max()])
    lon, lat = X.transform(bx, by, CRS, 4269)
    B = X.read_vector(f, columns=["BLOCKID10", "HOUSING10"], bbox=(lon.min(), lat.min(), lon.max(), lat.max()))
    B = B[B.HOUSING10 > 0].reset_index(drop=True)
    B["geometry"] = X.polys_to_crs(list(B.geometry), B.attrs["crs"], CRS)
    L = all_lots[["x", "y", "use", "bldg_value", "year_built"]]
    if len(L) > 200000:
        fb = X.feature_bounds(list(B.geometry))
        x0, y0, x1, y1 = np.nanmin(fb[:, 0]), np.nanmin(fb[:, 1]), np.nanmax(fb[:, 2]), np.nanmax(fb[:, 3])
        L = L[L.x.between(x0, x1) & L.y.between(y0, y1)]
    k = X.first_within(L.x.values, L.y.values, list(B.geometry))
    j = L[k >= 0].assign(BLOCKID10=B.BLOCKID10.values[k[k >= 0]], HOUSING10=B.HOUSING10.values[k[k >= 0]])
    res = j.use.str.contains(RES_CLT) & ~(j.year_built >= 2010)
    blk_has_res = res.groupby(j.BLOCKID10).transform("any")
    w = np.where(blk_has_res, res.astype(float), 1.0) * np.where(j.bldg_value.fillna(0) > 0, j.bldg_value.fillna(0), 1.0)
    w = pd.Series(w, index=j.index)
    share = w / w.groupby(j.BLOCKID10).transform("sum")
    homes = share * j.HOUSING10
    print(f"census 2010 homes in blocks touched: {B.HOUSING10.sum():.0f}; allocated to lots: {homes.sum():.0f}", flush=True)
    return homes.reindex(D.index).fillna(0.0)


# --------------------------------------------------------------------------- build

def _assign(L: pd.DataFrame, S: pd.DataFrame, reform_city: str) -> pd.DataFrame:
    """Nearest stop on the lot's own side (reform-city lots: reform-city stops; other lots: out-of-city stops)."""
    out = []
    in_city = L.city_name.eq(reform_city)
    for side, ls, ss in ((True, L[in_city], S[S.comparison_kind != "out-of-city"]),
                         (False, L[~in_city], S[S.comparison_kind == "out-of-city"])):
        if ss.empty or ls.empty:
            continue
        i, d = X.nearest_lowest(ls.x.values, ls.y.values, ss.x.values, ss.y.values, MILE)
        ok = i >= 0
        out.append(pd.DataFrame({"stop_id": ss.stop_id.values[i[ok]], "dist_m": d[ok]}, index=ls.index[ok]))
    return pd.concat(out)


def build(case: str):
    m, c = META[case], CASES[case]
    S_all = stops_for(case)
    if m["metro"] == "king":
        L = king_lots()
        source = "county year built (King County Assessor; both sides)"
    elif m["metro"] == "stpaul":
        L = stpaul_lots()
        source = "county year built (Saint Paul parcels, Ramsey County values; in-city comparison only)"
    else:
        L = charlotte_lots()
        source = "county building permits (Mecklenburg; in-city both sides)"
    near = _assign(L, S_all, m["city"])
    D = L.loc[near.index].copy()
    D["stop_id"] = near.stop_id.astype(int).values
    D["dist_m"] = near.dist_m.values
    st = S_all.set_index("stop_id")
    D = D[st.excluded_reason.reindex(D.stop_id).eq("").values].copy()     # lots nearest a contaminated stop: dropped
    S = S_all[S_all.excluded_reason.eq("")].reset_index(drop=True)
    D["group"] = st.group.reindex(D.stop_id).values
    D["comparison_kind"] = st.comparison_kind.reindex(D.stop_id).values
    D["stop_name"] = st.stop_name.reindex(D.stop_id).values
    D["stop_type_text"] = st.stop_type_text.reindex(D.stop_id).values
    D["downtown_stop"] = st.downtown.reindex(D.stop_id).values
    D["band"] = pd.cut(D.dist_m, [-1, QUARTER, HALF, MILE], labels=["0-1/4", "1/4-1/2", "1/2-1"]).astype(str)
    tp = treated_points()[m["unit"]]
    D["in_reform_area"] = dist_to_points(D.x.values, D.y.values, tp) <= 30
    b0, b1 = c["before"]; a0, a1 = c["after"]
    if m["metro"] == "clt":
        p = charlotte_permits()
        # placed on the permit's own parcel number where that parcel is a lot of the table, else the nearest lot within 60 m
        own = pd.Series(D.index, index=D.lot_key).reindex(p.parcelnum.values).values
        ni, _ = X.nearest_lowest(p.x.values, p.y.values, D.x.values, D.y.values, 60.0)
        pn = pd.Series(np.where(ni >= 0, D.index.values[np.maximum(ni, 0)], np.nan), index=p.index).where(ni >= 0)
        on_parcel = pd.Series(own, index=p.index).notna()
        # a permit whose own parcel exists in the county file but lies outside the table stays off the table
        known = p.parcelnum.isin(set(L.lot_key))
        pj = p.assign(index_right=np.where(on_parcel, own, np.where(known, np.nan, pn.values)))
        pj["placed"] = np.where(on_parcel, "own parcel", np.where(pj.index_right.notna(), "nearest lot 60 m", "none"))
        hit = pj.index_right.notna()
        D.attrs["permit_placement"] = pj[hit].groupby("placed").units.sum().to_dict()
        print("permit homes placed:", D.attrs["permit_placement"], flush=True)
        for lab, (x, y) in {"homes_before_win": (b0, b1), "homes_after_win": (a0, a1), "_pre": (2010, b0 - 1)}.items():
            w = pj[hit & pj.year.between(x, y)]
            D[lab] = w.groupby("index_right").units.sum().reindex(D.index).fillna(0).values
        # permits near the kept stops but on no lot (diagnostic)
        q = p[~hit]
        sp = q[X.nearest_lowest(q.x.values, q.y.values, S.x.values, S.y.values, MILE)[0] >= 0]
        D.attrs["permits_on_no_lot"] = {k: float(sp[sp.year.between(*w)].units.sum()) for k, w in (("before", (b0, b1)), ("after", (a0, a1)))}
        print(f"permit homes within 1 mile of kept stops but on no lot (60 m): {D.attrs['permits_on_no_lot']}", flush=True)
        D["homes_census_2010"] = census_existing(D, L, m["state"])
        D["homes_existing"] = D.homes_census_2010 + D._pre
        D = D.drop(columns="_pre")
        D["_yb"] = [()] * len(D)
        D["_un"] = [()] * len(D)
    else:
        D["homes_before_win"] = [sum(u for y, u in zip(ys, us) if b0 <= y <= b1) for ys, us in zip(D._yb, D._un)]
        D["homes_after_win"] = [sum(u for y, u in zip(ys, us) if a0 <= y <= a1) for ys, us in zip(D._yb, D._un)]
        D["homes_existing"] = [sum(u for y, u in zip(ys, us) if not (y >= b0)) for ys, us in zip(D._yb, D._un)]
    D[["homes_before_win", "homes_after_win", "homes_existing"]] = D[["homes_before_win", "homes_after_win", "homes_existing"]].astype(float)
    if m["metro"] == "clt":
        e = pj[hit & (pj.year >= 2000)]
        e = e[e.index_right.isin(D.index)]
        EVENTS[case] = pd.DataFrame({"lot_index": e.index_right.astype(D.index.dtype).values, "homes": e.units.astype(float).values,
                                     "permit_year": e.year.astype(float).values, "completed_year": np.nan, "preferred": "permit",
                                     "source": "Mecklenburg building permit (" + e.placed.values + ")"})
    else:
        rows = [(i, float(u), float(y)) for i, ys, us in zip(D.index, D._yb, D._un) for y, u in zip(ys, us) if y >= 2000 and u > 0]
        e = pd.DataFrame(rows, columns=["lot_index", "homes", "completed_year"])
        EVENTS[case] = e.assign(permit_year=np.nan, preferred="completed",
                                source="King County Assessor year built" if m["metro"] == "king" else "Saint Paul parcels year built"
                                )[["lot_index", "homes", "permit_year", "completed_year", "preferred", "source"]]
    D["case"] = case
    D["source"] = source
    D["implausible"] = False
    S = S[["stop_id", "stop_name", "stop_type_text", "group", "comparison_kind", "place", "dist_upzoned_m", "downtown",
           "own_tod_rezoning", "x", "y"]]
    return D, S


# --------------------------------------------------------------------------- checks (not used by the builder)

def census_check(case: str) -> pd.DataFrame:
    """Window totals of the case's citywide source against the Census permit survey (BPS) for the reform city."""
    from missing_middleware.tod.control_cities import read_bps
    m, c = META[case], CASES[case]
    bps = read_bps(RAW / "tod_control_cities" / "bps", years=range(2000, 2026))
    st = {"Seattle": ("53", "Seattle"), "Bellevue": ("53", "Bellevue"), "Saint Paul": ("27", "St. Paul"), "Charlotte": ("37", "Mecklenburg County")}[m["city"]]
    b = bps[(bps.state == st[0]) & (bps.name == st[1])]
    if m["metro"] == "king":
        L = king_lots()
        L = L[L.city_name == m["city"]]
    elif m["metro"] == "stpaul":
        L = stpaul_lots()
    else:
        L = None
        p = charlotte_permits()
    rows = []
    for k, (x, y) in (("before", c["before"]), ("after", c["after"])):
        if L is not None:
            own = sum(u for ys, us in zip(L._yb, L._un) for yy, u in zip(ys, us) if x <= yy <= y)
            lag = sum(u for ys, us in zip(L._yb, L._un) for yy, u in zip(ys, us) if x + 2 <= yy <= y + 2)
        else:
            own = float(p[p.year.between(x, y)].units.sum()); lag = np.nan
        cen = float(b[b.year.between(x, y)].units.sum())
        rows.append({"case": case, "window": k, "years": f"{x}-{y}", "source_homes": own, "census_permits": cen,
                     "ratio": own / cen if cen else np.nan, "source_shifted_2y": lag, "ratio_shifted": lag / cen if cen else np.nan,
                     "bps_name": "; ".join(sorted(b.name.unique()))})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--census-check", nargs="*", default=list(CASES))
    a = ap.parse_args()
    pd.set_option("display.width", 220)
    print(pd.concat([census_check(k) for k in a.census_check]).round(2).to_string())
