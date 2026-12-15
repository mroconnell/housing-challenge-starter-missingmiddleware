"""Station-area lot tables for the two San Francisco later-round candidates (docs/tod/CANDIDATE_CODING_2026-12-11.md,
places 7 and 8), in the schema of build_tod_station_lot_table.py; structure follows cluster_west.py.

    uv run --all-extras python scripts/station_cases/cluster_sf.py --fetch      # extra raw files (manifested)
    uv run --all-extras python scripts/station_cases/cluster_sf.py              # both cases -> candidates/

Candidates are written to data/processed/tod_station_area/candidates/ (lots_<case>.parquet, events_<case>.parquet), so
runs that glob the main folder do not pick them up. This runner prints row and lot counts, lots by group and the
permit-placement match rate only: no homes by group, no rates, no effect.

Cases and windows (lot model rule: before = eff-6..eff-1, after = eff+1..eff+5):
    sf_balboa_park_2009   Balboa Park Station Area Plan, effective 2009-05-17; before 2003-2008, after 2010-2014
    sf_glen_park_2012     Glen Park Community Plan, effective 2012-03-22;      before 2006-2011, after 2013-2017

Reform area: the plan's upzoned lots as measured by scripts/run_tod_sf_candidates_check.py (plan_wide: lots whose
zoning or height district changed between SF Planning's yearly snapshots into one of the plan's NCT districts and whose
allowed homes per acre rose), matched on the condominium set (mapblklot).

Stops: all BTS National Transit Map rail stops inside San Francisco (BART, Muni; stop types 0, 1, 2, 12), platforms
within 150 m merged (run_tod_sf_candidates_check.sf_stations). Reform stations (audit, set before any effect): the
original places' rule (cluster_west.stops): any station within 1/2 mile of the case's upzoned lots (distance to the
lot polygons). For Balboa Park this adds Muni "San Jose Ave & Ocean Ave"; "San Jose Ave & Santa Rosa Ave" is a reform
station of both cases and is left out of both by the shared-station rule (audit 2026-12-11, primary; see stops()).
Sensitivity: --shared-station-rule-off keeps it as reform in each (candidates/variants/*__santarosa_in.parquet). The
older named-station variant --leave-out-stations "Santa Rosa Ave" (*__no_santarosa) now equals the primary build. The other-case exclusion below uses the same
polygon distance. Sensitivity (--reform-rule nearest_only):
the earlier rule, stations within 250 m of the case's BART station (as in the share check), written as
candidates/variants/*__nearest_only.parquet. Comparison: the city's other stations (in-city comparison, as cluster_west). As in
cluster_north, stations within 1/2 mile of the OTHER SF case's upzoned lots are left out when that case's reform year
falls inside this case's windows (both do here), and lots nearest to them are dropped, not reassigned. Rezoning screen
(coordinator rule, set before homes were counted): a comparison station is also left out if any lot within its 1/4
mile changed zone or height between the snapshot just before the window start and the one at window end (SCREEN);
this catches other area plans (e.g. Market and Octavia, Eastern Neighborhoods) without naming them.

Lots: DataSF Parcels - Active and Retired (acdm-wktn), citywide, parcels active on the effective date, one footprint per
condominium set (mapblklot); acres from the polygon. Traits from the Assessor's secured roll for the roll year before the
reform (wv5m-vpq2; 2008 for Balboa, 2011 for Glen Park), summed over the set: land and improvement value, earliest year
built, most common use; sets missing from that roll are filled from the nearest other roll years (2007 then 2009 for
Balboa, 2010 then 2012 for Glen Park; owner OK 2026-12-11), counts logged. public = no secured-roll record for the set (government land is not on the secured roll) or use
code GOVT.

New homes: DBI building permits (i98e-djp9), permit types 1 and 2 (new construction), proposed units > 0, by issued
year. Kept statuses: complete, issued, reinstated, suspend (cancelled, expired, withdrawn, disapproved and revoked
dropped, as Austin and Portland keep issued or final permits only; an expired permit is usually re-filed). One row per
permit number (rows repeat per address). Repeat permits: on the same parcel, a kept permit with the same proposed units
issued within 2 years after another is dropped as a re-issue. Placement: the permit's block/lot -> its condominium set
-> the lot (cluster_west.snap with a parcel key; permits on parcels retired since are placed from the retired parcel's
point). Demolitions are not subtracted (gross new homes, as the other cities).

Existing homes (start of the before window): 2010 census blocks (HOUSING10) minus homes permitted from the year before
the window through 2008 (completed by April 2010, about one year from permit to completion), spread over the block's
lots by lot count, vacant (no improvement value) and public lots weighted 0 (Austin's rule, cluster_west).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.parse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from missing_middleware import geom as G  # noqa: E402
from missing_middleware import geom_extra_station as X  # noqa: E402
from missing_middleware.paths import PROCESSED, RAW  # noqa: E402

import run_tod_sf_candidates_check as K  # noqa: E402
from station_cases import cluster_west as W  # noqa: E402

CRS = 5070
QUARTER, HALF, MILE = 402.0, 805.0, 1609.0
OUT = PROCESSED / "tod_station_area" / "candidates"

CASES = {"sf_balboa_park_2009": {"before": (2003, 2008), "after": (2010, 2014), "place": "sf_balboa_park_2009",
                                 "roll_year": 2008},
         "sf_glen_park_2012": {"before": (2006, 2011), "after": (2013, 2017), "place": "sf_glen_park_2012",
                               "roll_year": 2011}}
# Rezoning screen for comparison stations (coordinator rule, set before any homes were counted): a comparison station is
# dropped if any lot within its 1/4 mile changed zone or height between the snapshot just before the case's window
# start and the one at window end. Snapshots available (DataSF, SF Planning): zoning 1998-2014 and Jan 2015; height and
# bulk 2009-2014 only. Gaps (stated in the output): no height snapshot before 2009; no snapshot after Jan 2015, so Glen
# Park's last window years (2015-2017) are not screened.
SNAPSHOTS = {"zoning_2002": "3yi7-eyfd", "zoning_2005": "b52k-gy2v", "zoning_2014": "hg44-eza7",
             "zoning_2015_01": "ada2-cu6t", "height_2009": "a4wu-zqx3", "height_2014": "gu4h-44qp"}
SCREEN = {"sf_balboa_park_2009": {"zoning": ("zoning_2002", "zoning_2014"), "height": ("height_2009", "height_2014")},
          "sf_glen_park_2012": {"zoning": ("zoning_2005", "zoning_2015_01"), "height": ("height_2009", "height_2014")}}
EVENTS: dict[str, pd.DataFrame] = {}
KEEP_STATUS = ("complete", "issued", "reinstated", "suspend")
ROLL_ID = "wv5m-vpq2"
FILL_YEARS = {2008: (2007, 2009), 2011: (2010, 2012)}     # nearest other roll years, earlier first
ROLL_FIELDS = ("closed_roll_year,parcel_number,block,lot,use_code,use_definition,year_property_built,number_of_units,"
               "assessed_land_value,assessed_improvement_value")


# --------------------------------------------------------------------------- fetch (raw, manifested)

def fetch(refresh: bool = False) -> None:
    man = F_manifest()
    # citywide parcels: the comparison stations' 1-mile bands cover nearly the whole city
    fn = "parcels_city.geojson"
    if not man.have(fn, refresh):
        dsid, geom, fields = K.LAYERS["parcels"]
        meta = K.metadata(dsid)
        feats, off, first = [], 0, None
        while True:
            p = {"$select": f"{fields},{geom}", "$order": ":id", "$limit": 50000, "$offset": off}
            url = f"{K.SODA}/resource/{dsid}.geojson?" + urllib.parse.urlencode(p)
            first = first or url
            f = json.loads(K.soda_get(url, timeout=1200)).get("features", [])
            feats += f
            print(f"    parcels {len(feats):,}")
            if len(f) < 50000:
                break
            off += 50000
        data = json.dumps({"type": "FeatureCollection", "features": feats}).encode()
        man.record(fn, data, first, licence=K.licence_text(meta), features=len(feats), **meta,
                   note="all parcels, active and retired, citywide (1-mile bands of all SF rail stations); later pages add $offset")
    K.save_soda_csv(man, "permits_new_construction_lots.csv", K.PERMITS_ID,
                    {"$select": "permit_number,permit_type,filed_date,issued_date,status,existing_units,proposed_units,"
                                "primary_address_flag,block,lot",
                     "$where": "permit_type in ('1','2') and proposed_units > 0", "$order": "permit_number"}, refresh,
                    note="DBI Building Permits, new construction with proposed units, with block and lot for placement on "
                         "parcels; no address or contact fields requested")
    for y in sorted({c["roll_year"] for c in CASES.values()} | {y for c in CASES.values() for y in FILL_YEARS[c["roll_year"]]}):
        K.save_soda_csv(man, f"assessor_roll_{y}.csv", ROLL_ID,
                        {"$select": ROLL_FIELDS, "$where": f"closed_roll_year='{y}'", "$order": "parcel_number"}, refresh,
                        note=f"Assessor secured roll {y}, citywide; lot traits only (no owner, address or exemption fields)")
    for name, dsid in SNAPSHOTS.items():
        fn = f"{name}_city.geojson"
        if man.have(fn, refresh):
            print(f"  {fn}: kept")
            continue
        meta = K.metadata(dsid)
        v = json.loads(K.soda_get(f"{K.SODA}/api/views/{dsid}.json"))
        cols = {c["fieldName"]: c["dataTypeName"] for c in v["columns"]}
        geom = [c for c, t in cols.items() if t in ("multipolygon", "polygon")][0]
        want = [c for c in ("zoning_sim", "zoning", "districtna", "height", "gen_hght") if c in cols]
        feats, off, first = [], 0, None
        while True:
            p = {"$select": ",".join(want + [geom]), "$order": ":id", "$limit": 50000, "$offset": off}
            url = f"{K.SODA}/resource/{dsid}.geojson?" + urllib.parse.urlencode(p)
            first = first or url
            f = json.loads(K.soda_get(url, timeout=1200)).get("features", [])
            feats += f
            if len(f) < 50000:
                break
            off += 50000
        data = json.dumps({"type": "FeatureCollection", "features": feats}).encode()
        man.record(fn, data, first, licence=K.licence_text(meta), features=len(feats), **meta,
                   note="citywide snapshot for the comparison-station rezoning screen")
    man.save()


def F_manifest():
    import fetch_tod_cases as F
    return F.Manifest(K.DIR, "tod_cases_sf", "City and County of San Francisco (DataSF: Planning, DBI, Public Works, "
                      "Assessor-Recorder); BTS National Transit Map (stops)")


# --------------------------------------------------------------------------- lots

def sf_poly() -> W.Area:
    p = X.read_vector(RAW / "census_cb_2024" / "cb_2024_us_place_500k.zip", dst=CRS, columns=["NAME", "STATEFP"])
    return W.Area(list(p[(p.NAME == "San Francisco") & (p.STATEFP == "06")].geometry))


_parcels: dict = {}


def all_parcels() -> pd.DataFrame:
    if "p" not in _parcels:
        p = K.layer("parcels_city")
        p = p[X.nonempty(list(p.geometry))].reset_index(drop=True)
        p["rx"], p["ry"] = X.interior_points(list(p.geometry))
        _parcels["p"] = p
    return _parcels["p"]


def lots(eff: pd.Timestamp, roll_year: int, log: dict) -> pd.DataFrame:
    p = all_parcels()
    d = {c: pd.to_datetime(p[c], errors="coerce") for c in ("date_rec_add", "date_rec_drop", "date_map_add", "date_map_drop")}
    added = d["date_rec_add"].fillna(d["date_map_add"])
    dropped = d["date_rec_drop"].fillna(d["date_map_drop"])
    on = ((added.isna() | (added <= eff)) & (dropped.isna() | (dropped > eff))).values
    q = p[on].copy()
    q["_own"] = (q.blklot == q.mapblklot).astype(int)
    q = q.sort_values(["mapblklot", "_own"], ascending=[True, False]).drop_duplicates("mapblklot").reset_index(drop=True)
    L = pd.DataFrame({"key": q.mapblklot.values, "x": q.rx.values, "y": q.ry.values,
                      "acres": X.areas(list(q.geometry)) / K.ACRE})
    # roll traits, summed over the condominium set (blklot -> mapblklot from every parcel record); sets with no record
    # in the case's roll year are filled from the nearest other roll years, in FILL_YEARS order (owner OK 2026-12-11:
    # the 2011 roll is short about 9,000 records)
    setof = p.drop_duplicates("blklot").set_index("blklot").mapblklot

    def roll(y: int) -> tuple[pd.DataFrame, float]:
        r = pd.read_csv(K.DIR / f"assessor_roll_{y}.csv", dtype=str)
        r["blklot"] = r.block.str.strip() + r.lot.str.strip()
        r["key"] = r.blklot.map(setof)
        for c in ("assessed_land_value", "assessed_improvement_value", "year_property_built", "number_of_units"):
            r[c] = pd.to_numeric(r[c], errors="coerce")
        r["year_property_built"] = r.year_property_built.where(r.year_property_built > 1800)
        g = r.dropna(subset=["key"]).groupby("key")
        t = pd.DataFrame({"land_value": g.assessed_land_value.sum(), "bldg_value": g.assessed_improvement_value.sum(),
                          "year_built": g.year_property_built.min(),
                          "use": g.use_definition.agg(lambda s: s.mode().iloc[0] if s.notna().any() else None),
                          "govt": g.use_code.agg(lambda s: (s == "GOVT").any())})
        return t, float(r.key.notna().mean())

    t, matched = roll(roll_year)
    L = L.join(t, on="key")
    L["roll_year"] = np.where(L.land_value.notna(), float(roll_year), np.nan)
    log["roll_records_matched_to_a_set"] = round(matched, 4)
    log[f"lots_missing_in_roll_{roll_year}"] = int(L.land_value.isna().sum())
    for y in FILL_YEARS[roll_year]:
        miss = L.land_value.isna().values
        if not miss.any():
            break
        f, _ = roll(y)
        fill = L.loc[miss, ["key"]].join(f, on="key")
        got = fill.land_value.notna().values
        idx = L.index.values[miss][got]
        for c in ("land_value", "bldg_value", "year_built", "use", "govt"):
            L.loc[idx, c] = fill[c].values[got]
        L.loc[idx, "roll_year"] = float(y)
        log[f"lots_filled_from_roll_{y}"] = int(got.sum())
    onroll = L.land_value.notna()
    L["public"] = (~onroll) | L.govt.fillna(False).astype(bool)
    L["vacant"] = onroll & (L.bldg_value.fillna(0) <= 0)
    log["lots_still_without_roll"] = int((~onroll).sum())
    log["lots_on_roll"] = round(float(onroll.mean()), 4)
    return L.drop(columns=["govt"])


# --------------------------------------------------------------------------- permits

def permits(log: dict) -> pd.DataFrame:
    p = pd.read_csv(K.DIR / "permits_new_construction_lots.csv", dtype=str)
    p["units"] = pd.to_numeric(p.proposed_units, errors="coerce").fillna(0)
    p["issued"] = pd.to_datetime(p.issued_date, errors="coerce")
    p = p[(p.units > 0) & p.issued.notna()]
    log["permits_with_units_issued"] = int(p.permit_number.nunique())
    p = p[p.status.str.lower().isin(KEEP_STATUS)]
    # one row per permit: the primary address row where marked, else the first
    p = p.assign(_pri=p.primary_address_flag.eq("Y").astype(int)).sort_values(["permit_number", "_pri"], ascending=[True, False])
    p = p.drop_duplicates("permit_number")
    p["blklot"] = p.block.fillna("").str.strip() + p.lot.fillna("").str.strip()
    # re-issues: same parcel, same units, issued within 2 years after a kept permit
    p = p.sort_values(["blklot", "units", "issued"]).reset_index(drop=True)
    same = (p.blklot.eq(p.blklot.shift()) & p.units.eq(p.units.shift())
            & ((p.issued - p.issued.shift()).dt.days <= 730))
    log["permits_dropped_as_reissue"] = int(same.sum())
    p = p[~same.values].copy()
    log["permits_kept"] = len(p)
    pa = all_parcels().drop_duplicates("blklot").set_index("blklot")
    hit = p.blklot.isin(pa.index)
    log["permits_parcel_found"] = round(float(hit.mean()), 4)
    p["key"] = p.blklot.map(pa.mapblklot)
    p["x"], p["y"] = p.blklot.map(pa.rx), p.blklot.map(pa.ry)
    p["year"] = p.issued.dt.year
    return p[hit.values][["year", "units", "key", "x", "y"]].reset_index(drop=True)


# --------------------------------------------------------------------------- stops

_STD = re.compile(r"^(RH|RM|RC|RTO|RSD|RED|RCD|NC-|NCT|NCD|C-|M-|P$|P-|PDR|SLI|SLR|SSO|SALI|SPD|SB|TB|RH DTR|DTR|MUG|MUO|MUR|"
                  r"UMU|WMU|CRNC|HP|MB|PM-|MISS)")


def canon(code: str) -> str:
    """One zoning code on a comparable footing across the parcel-based snapshots (1998-2007, field zoning) and the
    district snapshots (2008 on, field zoning_sim): upper case; '(..)' qualifiers dropped; CR-NC -> CRNC; Mission Bay
    plan codes -> MB; named neighbourhood commercial districts (e.g. 'CASTRO', 'INNER SUNSET'), which zoning_sim
    files as 'NCD', -> NCD."""
    c = re.sub(r"\(.*?\)", "", code.upper()).strip()
    c = c.replace("CR-NC", "CRNC")
    if c.startswith(("MISS BAY", "MB-")):
        return "MB"
    if not c:
        return ""
    return c if _STD.match(c) else "NCD"


def zone_changed(start: np.ndarray, end: np.ndarray) -> np.ndarray:
    """Changed when both are known and the end code is none of the start's codes (split-zoned parcels 'A/B')."""
    out = np.zeros(len(start), bool)
    for i, (a, b) in enumerate(zip(start, end)):
        if a and b:
            out[i] = canon(b) not in {canon(x) for x in a.split("/")}
    return out


def snap_value(L: pd.DataFrame, name: str, kind: str) -> tuple[np.ndarray, np.ndarray]:
    """(code, district name) of each lot point in a citywide snapshot; '' where the point is in no polygon."""
    z = X.read_vector(K.DIR / f"{name}_city.geojson", dst=CRS)
    if kind == "zoning":
        code = "zoning_sim" if "zoning_sim" in z else "zoning"
        dn = "districtna" if "districtna" in z else code
    else:
        code = dn = "height"
    return K.norm(K.lookup(L.x, L.y, z, code)), K.norm(K.lookup(L.x, L.y, z, dn))


def rezoning_screen(case: str, st: pd.DataFrame, cand: np.ndarray, L: pd.DataFrame, log: dict) -> np.ndarray:
    """Stations (among cand) with any lot within 1/4 mile whose zone or height changed between the screen snapshots."""
    sc = SCREEN[case]
    near = np.zeros(len(L), bool)
    for x, y in zip(st.x.values[cand], st.y.values[cand]):
        near |= np.hypot(L.x.values - x, L.y.values - y) <= QUARTER
    Ln = L[near].reset_index(drop=True)
    (zb, _), (za, da) = snap_value(Ln, sc["zoning"][0], "zoning"), snap_value(Ln, sc["zoning"][1], "zoning")
    (hb, _), (ha, _) = snap_value(Ln, sc["height"][0], "height"), snap_value(Ln, sc["height"][1], "height")
    ch = zone_changed(zb, za) | ((hb != "") & (ha != "") & (hb != ha))
    log["screen_lots_zone_changed"] = int(zone_changed(zb, za).sum())
    log["screen_lots_height_changed"] = int(((hb != "") & (ha != "") & (hb != ha)).sum())
    drop = np.zeros(len(st), bool)
    plans = {}
    for j in np.flatnonzero(cand):
        d = np.hypot(Ln.x.values - st.x.values[j], Ln.y.values - st.y.values[j]) <= QUARTER
        if (d & ch).any():
            drop[j] = True
            plans[str(st.stop_name.values[j])] = sorted(pd.Series(da[d & ch]).value_counts().head(3).index.tolist())
    log["screen_snapshots"] = f"zoning {sc['zoning'][0]} -> {sc['zoning'][1]}; height {sc['height'][0]} -> {sc['height'][1]}"
    log["screen_lots_checked_changed"] = f"{int(ch.sum())} of {len(Ln)}"
    log["screen_stations_dropped"] = f"{int(drop.sum())} of {int(cand.sum())} comparison stations"
    log["screen_new_districts_at_dropped_stations"] = plans
    return drop


def stops(case: str, L: pd.DataFrame, log: dict) -> tuple[pd.DataFrame, np.ndarray]:
    """S in the builder's schema, plus a mask of left-out stations (contaminated by the other SF case, or failing the
    rezoning screen)."""
    cfg = K.PLACES[CASES[case]["place"]]
    st = K.sf_stations()
    if REFORM_RULE == "nearest_only":
        b = K.stations(cfg["bart"])
        ref = np.zeros(len(st), bool)
        for x, y in zip(b.x, b.y):
            ref |= np.hypot(st.x.values - x, st.y.values - y) <= K.STOP_RADIUS_M
    else:       # the original places' rule: within 1/2 mile of the upzoned lots (cluster_west.stops)
        U = upzoned(case)
        ref = X.distance_within(st.x.values, st.y.values, list(U.geometry), HALF + 1.0) <= HALF
    log["reform_rule"] = REFORM_RULE
    log["reform_stations"] = sorted(st.stop_name[ref].astype(str).tolist())
    out = np.zeros(len(st), bool)
    c = CASES[case]
    for other, oc in CASES.items():
        if other == case:
            continue
        oy = int(other.rsplit("_", 1)[1])
        if c["before"][0] <= oy <= c["after"][1]:
            # same measure as the reform rule: distance to the other case's upzoned lot polygons (audit 2026-12-11;
            # was distance to lot centre points)
            U = upzoned(other)
            d = X.distance_within(st.x.values, st.y.values, list(U.geometry), HALF + 1.0)
            out |= (d <= HALF) & ~ref
            # shared-station rule (audit 2026-12-11, set before any effect; primary): a station within 1/2 mile of the
            # upzoned lots of both cases, whose reform years fall in each other's windows, is left out of both cases
            # (lots nearest it dropped). Here: "San Jose Ave & Santa Rosa Ave". Off only in the sensitivity variant
            # --shared-station-rule-off (candidates/variants/*__santarosa_in.parquet).
            if SHARED_STATION_RULE and oc["before"][0] <= int(case.rsplit("_", 1)[1]) <= oc["after"][1]:
                own = X.distance_within(st.x.values, st.y.values, list(upzoned(case).geometry), HALF + 1.0) <= HALF
                sh = own & (d <= HALF)
                log["stations_left_out_shared_station_rule"] = sorted(st.stop_name[sh].astype(str).tolist())
                out |= sh
    log["stations_left_out_other_sf_case"] = int(out.sum())
    out |= rezoning_screen(case, st, ~ref & ~out, L, log)
    if LEAVE_OUT_NAMES:     # pre-registered variant: stations left out whatever their group (e.g. a reform station shared by both cases)
        lo = st.stop_name.astype(str).str.contains("|".join(map(re.escape, LEAVE_OUT_NAMES))).values
        log["stations_left_out_any_group"] = sorted(st.stop_name[lo].astype(str).tolist())
        out |= lo
    if DROP_NAMES:
        named = ~ref & st.stop_name.astype(str).str.contains("|".join(map(re.escape, DROP_NAMES))).values
        log["stations_left_out_by_name"] = sorted(st.stop_name[named & ~out].astype(str).tolist())
        out |= named
    S = st[["stop_name", "stop_type_text"]].copy()
    S["group"] = np.where(ref, "reform", "comparison")
    S["place"] = "San Francisco"
    S["x"], S["y"] = st.x.values, st.y.values
    S["stop_id"] = np.arange(len(S))
    return S[["stop_id", "stop_name", "stop_type_text", "group", "place", "x", "y"]], out


_up: dict = {}


def upzoned(case: str) -> pd.DataFrame:
    """The case's measured upzoned lots (key = mapblklot, x, y, polygon in CRS 5070)."""
    if case not in _up:
        place = CASES[case]["place"]
        _, L = K.plan_wide(place, K.PLACES[place])
        _up[case] = (L.loc[L.in_reform_area, ["mapblklot", "x", "y", "geometry"]].rename(columns={"mapblklot": "key"})
                     .reset_index(drop=True))
    return _up[case]


# --------------------------------------------------------------------------- build

DROP_NAMES: tuple = ()      # runner --drop-stations: comparison stations whose name contains any of these are left out
LEAVE_OUT_NAMES: tuple = ()  # runner --leave-out-stations: stations (reform or comparison) whose name contains these
SHARED_STATION_RULE = True  # runner --shared-station-rule-off: sensitivity with the shared station kept (Santa Rosa in)
REFORM_RULE = "half_mile"   # runner --reform-rule: half_mile (original places' rule) or nearest_only (250 m of BART; sensitivity)


def build(case: str):
    c = CASES[case]
    b0, b1 = c["before"]; a0, a1 = c["after"]
    eff = pd.Timestamp(K.PLACES[c["place"]]["effective"])
    log: dict = {}
    poly = sf_poly()
    L = lots(eff, c["roll_year"], log)
    S, left_out = stops(case, L, log)
    L = L[poly.within_buffer(L.x.values, L.y.values, 2000.0)].reset_index(drop=True)
    incity = poly.contains(L.x.values, L.y.values)
    n = len(L)

    P = permits(log)
    pos = W.snap(P, L)
    pos = np.where((pos >= 0) & incity[np.maximum(pos, 0)], pos, -1)
    log["permit_records_placed_share_2000_on"] = round(float((pos[P.year.values >= 2000] >= 0).mean()), 4)
    log["permit_homes_placed_share_2000_on"] = round(float(P.units.values[(P.year.values >= 2000) & (pos >= 0)].sum()
                                                         / P.units.values[P.year.values >= 2000].sum()), 4)
    log["placed_on_own_parcel_set_share"] = round(float((L.key.values[np.maximum(pos, 0)] == P.key.values)[pos >= 0].mean()), 4)
    before = W.sum_by_lot(P, pos, n, b0, b1)
    after = W.sum_by_lot(P, pos, n, a0, a1)

    # existing homes at the start of b0: 2010 census minus homes permitted (b0-1)..2008, by block, spread by lot count
    B = W.blocks2010("06", poly)
    weight = (~(L.vacant.values | L.public.values.astype(bool))).astype(float)
    bj = W.block_of(L, B)
    hu = B.set_index("BLOCKID10").HOUSING10.astype(float)
    brx, bry = X.interior_points(list(B.geometry))
    inb = pd.Series(poly.contains(brx, bry), index=B.BLOCKID10.values)
    sub = W.sum_by_lot(P, pos, n, b0 - 1, 2008)
    pb = pd.Series(sub, index=L.index).groupby(bj.values).sum().reindex(hu.index).fillna(0)
    net = hu.sub(pb)
    log["census_blocks_negative_after_subtracting"] = int((net < 0).sum())
    log["census_homes_clipped_at_0"] = float(-net[net < 0].sum())      # as Austin (cluster_west: austin_homes_clipped_at_0)
    existing = W.spread_blocks(L, B, net.clip(lower=0), weight, inb, log, "census2010_net")
    src = (f"new: DBI permits (new construction, issued year) placed on lots by block/lot; existing: 2010 census blocks "
           f"minus homes permitted {b0 - 1}-2008, spread by lot count")
    L["_yb"] = [()] * n
    L["_un"] = [()] * n
    existing = np.where(incity, existing, 0.0)
    L = L[incity]

    # lots within 1 mile of any station; lots nearest a left-out station are dropped
    si, sd = X.nearest_lowest(L.x.values, L.y.values, S.x.values, S.y.values, MILE)
    ok = (si >= 0) & ~left_out[np.maximum(si, 0)]
    log["lots_dropped_nearest_left_out_station"] = int(((si >= 0) & left_out[np.maximum(si, 0)]).sum())
    idx = L.index.values[ok]
    D = L.loc[idx].copy()
    D["stop_id"] = S.stop_id.values[si[ok]]
    D["group"] = S.group.values[si[ok]]
    D["dist_m"] = sd[ok]
    D["band"] = pd.cut(D.dist_m, [-1, QUARTER, HALF, MILE], labels=["0-1/4", "1/4-1/2", "1/2-1"]).astype(str)
    D["in_reform_area"] = D.key.isin(set(upzoned(case).key)).values
    D["homes_before_win"] = before[idx]
    D["homes_after_win"] = after[idx]
    D["homes_existing"] = existing[idx]
    D["source"] = src
    D["case"] = case
    D["implausible"] = False
    D["city_name"] = "San Francisco"
    D["public"] = D.public.astype(bool)
    keep = ["case", "city_name", "group", "stop_id", "dist_m", "band", "in_reform_area", "acres", "land_value", "bldg_value",
            "year_built", "use", "public", "homes_existing", "homes_before_win", "homes_after_win", "source", "implausible",
            "_yb", "_un", "x", "y"]
    D = D[keep].copy()
    S["left_out"] = left_out          # every station kept in S; lots nearest a left-out one are not in D

    # events: one row per kept permit placed on a lot in D, from 2000 on (permits only, as Portland and Austin)
    inD = (pos >= 0) & np.isin(pos, D.index.values)
    E = pd.DataFrame({"lot_index": pos[inD], "homes": P.units.values[inD], "permit_year": P.year.values[inD].astype(float),
                      "completed_year": np.nan, "preferred": "permit", "source": "SF DBI building permits (new construction)",
                      "match": "permit_only"})
    EVENTS[case] = E[E.permit_year >= 2000].reset_index(drop=True)
    D.attrs["log"] = log
    return D, S


# --------------------------------------------------------------------------- runner (no homes by group, no rates)

def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--case", choices=list(CASES))
    ap.add_argument("--drop-stations", nargs="*", default=[],
                    help="variant: also leave out comparison stations whose name contains these (e.g. 'Church St'); "
                         "written to candidates/variants/ so no lots_*.parquet glob picks it up")
    ap.add_argument("--reform-rule", choices=["half_mile", "nearest_only"], default="half_mile",
                    help="reform stations: within 1/2 mile of the upzoned lots (default, original places' rule) or "
                         "nearest_only (within 250 m of the BART station; sensitivity, written to candidates/variants/)")
    ap.add_argument("--leave-out-stations", nargs="*", default=[],
                    help="variant: leave out stations of either group whose name contains these (pre-registered "
                         "2026-12-11: 'Santa Rosa Ave', the reform station Balboa Park and Glen Park share); lots "
                         "nearest them are dropped; written to candidates/variants/")
    ap.add_argument("--shared-station-rule-off", action="store_true",
                    help="sensitivity: keep the station shared by both cases (Santa Rosa) as reform in each; written to "
                         "candidates/variants/*__santarosa_in.parquet")
    a = ap.parse_args(argv)
    global DROP_NAMES, REFORM_RULE, LEAVE_OUT_NAMES, SHARED_STATION_RULE
    SHARED_STATION_RULE = not a.shared_station_rule_off
    DROP_NAMES = tuple(a.drop_stations)
    LEAVE_OUT_NAMES = tuple(a.leave_out_stations)
    REFORM_RULE = a.reform_rule
    out = OUT / "variants" if (DROP_NAMES or LEAVE_OUT_NAMES or REFORM_RULE != "half_mile" or not SHARED_STATION_RULE) else OUT
    names = DROP_NAMES + LEAVE_OUT_NAMES
    tag = ("__no_" + "_".join(n.lower().replace(" ", "").replace(".", "").removesuffix("ave") for n in names)) if names else ""
    tag += "__nearest_only" if REFORM_RULE == "nearest_only" else ""
    tag += "" if SHARED_STATION_RULE else "__santarosa_in"
    if a.fetch:
        fetch(a.refresh)
        return
    import build_tod_station_lot_table as BT
    from fix_tod_station_acres import add_acres_land
    ref_cols = list(pd.read_parquet(PROCESSED / "tod_station_area" / "lots_austin_2009.parquet").columns[:22])
    out.mkdir(parents=True, exist_ok=True)
    for case in [a.case] if a.case else list(CASES):
        D, S = build(case)
        D["implausible"] = D["implausible"] | BT.implausible(D)
        keep = [c for c in D.columns if c not in ("_yb", "_un", "x", "y", "geometry")] + ["x", "y"]
        T = add_acres_land(D[keep], case=case)
        T.to_parquet(out / f"lots_{case}{tag}.parquet")
        EVENTS[case].to_parquet(out / f"events_{case}{tag}.parquet")
        print(f"written: {out / f'lots_{case}{tag}.parquet'}")
        print(f"=== {case}")
        print(f"rows {len(T):,}; columns match builder schema (first 22 of lots_austin_2009): "
              f"{[c for c in ref_cols if c not in T.columns] or 'yes'}")
        print("lots by group and band:", T.groupby(["group", "band"]).size().to_dict())
        print("stations:", S.groupby(["group", "left_out"]).size().to_dict())
        print(f"lots in reform area: {int(T.in_reform_area.sum())}; implausible lots: {int(T.implausible.sum())}; "
              f"lots without acres: {int(T.acres.isna().sum())}; lots without roll traits: {int(T.land_value.isna().sum())}")
        print(f"events rows {len(EVENTS[case]):,}")
        for k, v in D.attrs["log"].items():
            print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
