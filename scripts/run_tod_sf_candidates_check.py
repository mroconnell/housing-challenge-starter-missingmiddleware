"""San Francisco later-round TOD candidates (docs/tod/CANDIDATE_CODING_2026-12-11.md, places 7 and 8): fetch the open
data, then measure two pre-set checks. No housing effect and no before/after outcome is computed here.

    uv run --all-extras python scripts/run_tod_sf_candidates_check.py [--refresh] [--no-fetch]

Places: Balboa Park Station Area Plan (Ordinances 58-09 to 61-09, effective about 2009-05-17) and Glen Park Community
Plan (Ordinances 35-12 to 37-12, effective 2012-03-22).

Checks:
(a) Test 1 of the inclusion rule (district share): share of lot land within 1/4 mile (402 m) of the reform stops that
    was upzoned, measured as for the original 11 (OPTION_D_PLAN.md section 2; run_tod_optiond_dml.district_share on
    the station lot tables of build_tod_station_lot_table.py): lot representative point within 402 m of a reform
    stop, land acres per lot, share = upzoned acres / all lot acres. Pass if under 30%.
(b) Permit coverage (set before any effect): the Balboa Park permits must cover 2003 onward.

Zoning before and after comes from SF Planning's own yearly snapshots on DataSF (no hand digitising):
- Balboa Park: Historic Zoning Districts 2009 (jud5-ja46) and Historic Height & Bulk Districts 2009 (a4wu-zqx3) before;
  the 2010 snapshots (x4gj-zjx7, xzb6-i4dc) after.
- Glen Park: Historic Zoning Districts 2012 (vfz8-awmy) and Height & Bulk 2012 (nh4m-jbyj) before; the 2013
  snapshots (6jb9-g73z, 9mmf-fv7s) after.
The snapshots carry a year, not a date. That each "before" snapshot predates its plan and each "after" one follows it
is checked by script from their contents (NCT zones absent before, present after; see check_brackets). The 2015
Ocean Avenue NCT extension (19 parcels) is after the 2010 snapshot, so it is left out by construction.

Upzoned (CANDIDATE_CODING audit fix 2): a lot is upzoned when its new zone allows more homes per acre than its old.
- Zones with a density cap use the cap allowed by right (SF Planning Code as in force 2009-2012: RH-1 and RH-1(D) one
  home per lot, RH-2 two, RH-3 three (sec. 209.1); RM-1 and NC-1/NC-2/NC-S one home per 800 sq ft of lot area, RM-2
  and NC-3 one per 600, RM-3 one per 400, RM-4 one per 200 (secs. 209.1, 711-713)). P and OS allow no homes.
- Zones with no density cap (NCT, NCT-1/2/3, named NCTs): allowed floor area per acre / 1,000 sq ft per home, with
  floor area = height limit / 10 ft x 80% coverage (no residential FAR limit in these districts). Conventions, not
  evidence: 1,000 sq ft per home, 10 ft per floor, 80% coverage.
- Reform lot = a lot whose zoning district or height district differs between the before and after snapshot.

Lots: Parcels - Active and Retired (acdm-wktn), parcels active on the effective date, one footprint per condominium set
(mapblklot). Stops: BTS National Transit Map (BART NTD 90003, Muni 90015), rail and light-rail stops within 250 m of
the BART station, platforms within 150 m merged into one station (build_tod_station_lot_table.merge_stations).

Raw files: data/raw/tod_cases/sf/ (never committed) with manifest.json (URL, access time, bytes, SHA-256, licence field
as read from the portal's metadata). Outputs (no parcel ids, addresses or owner names):
data/processed/tod_later_round/sf_district_share.csv and sf_permit_coverage.csv.
Portal: data.sf.gov (data.sfgov.org redirects there). robots.txt: "Crawl-delay: 1", only /browse search pages barred;
every request here is followed by a pause of at least 1.1 s.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.parse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import fetch_tod_cases as F  # noqa: E402
from missing_middleware import geom_extra_station as X  # noqa: E402
from missing_middleware.paths import PROCESSED, RAW  # noqa: E402

DIR = RAW / "tod_cases" / "sf"
OUT = PROCESSED / "tod_later_round"
SODA = "https://data.sf.gov"
CRAWL_DELAY = 1.1
CRS = 5070
QUARTER = 402.0
STOP_RADIUS_M = 250.0      # stops "at" a BART station: within 250 m of the BART station point
ACRE = 4046.86
SQFT_PER_ACRE = 43560.0
# Envelope: both BART stations (Balboa Park 37.7217,-122.4475; Glen Park 37.7332,-122.4335) plus about 1.3 km,
# enough for the 1/4-mile circles and the 250 m stop set. lon/lat WGS 84.
ENV = (-122.4625, 37.7095, -122.4185, 37.7455)
ENV_WKT = "POLYGON(({0} {1},{2} {1},{2} {3},{0} {3},{0} {1}))".format(*ENV)

PLACES = {
    "sf_balboa_park_2009": {"bart": "Balboa Park", "effective": "2009-05-17",
                            "zoning_before": "zoning_2009", "zoning_after": "zoning_2010",
                            "height_before": "height_2009", "height_after": "height_2010"},
    "sf_glen_park_2012": {"bart": "Glen Park", "effective": "2012-03-22",
                          "zoning_before": "zoning_2012", "zoning_after": "zoning_2013",
                          "height_before": "height_2012", "height_after": "height_2013"},
}
# DataSF datasets: name -> (id, geometry column, fields)
LAYERS = {
    "zoning_2009": ("jud5-ja46", "geometry", "zoning_sim,districtna"),
    "zoning_2010": ("x4gj-zjx7", "the_geom", "zoning_sim,districtna"),
    "zoning_2012": ("vfz8-awmy", "geometry", "zoning_sim,districtna"),
    "zoning_2013": ("6jb9-g73z", "the_geom", "zoning_sim,districtna"),
    "height_2009": ("a4wu-zqx3", "geometry", "height,gen_hght"),
    "height_2010": ("xzb6-i4dc", "geometry", "height,gen_hght"),
    "height_2012": ("nh4m-jbyj", "geometry", "height,gen_hght"),
    "height_2013": ("9mmf-fv7s", "geometry", "height,gen_hght"),
    # parcel ids are kept in the raw file only (needed to match condominium sets); no address or owner fields
    "parcels": ("acdm-wktn", "shape", "blklot,mapblklot,date_rec_add,date_rec_drop,date_map_add,date_map_drop,active"),
}
PERMITS_ID = "i98e-djp9"
PERMIT_FIELDS = ("permit_number,permit_type,permit_type_definition,permit_creation_date,filed_date,issued_date,"
                 "first_construction_document_date,completed_date,status,existing_units,proposed_units,primary_address_flag")


# --------------------------------------------------------------------------- fetch

def soda_get(url: str, timeout: int = 600) -> bytes:
    data = F.http_get(url, timeout=timeout)
    time.sleep(CRAWL_DELAY)
    return data


def metadata(dsid: str) -> dict:
    """Portal metadata: name, licence field (as read; None when blank), last update."""
    m = json.loads(soda_get(f"{SODA}/api/views/{dsid}.json"))
    return {"dataset_id": dsid, "dataset_name": m.get("name"), "licence_field": (m.get("license") or {}).get("name"),
            "rows_updated_utc": pd.Timestamp(m["rowsUpdatedAt"], unit="s").isoformat() if m.get("rowsUpdatedAt") else None,
            "metadata_url": f"{SODA}/api/views/{dsid}.json"}


def licence_text(meta: dict) -> str:
    return meta["licence_field"] or "licence field blank on the dataset page (DataSF terms; publisher SF Planning)"


def save_soda_geojson(man: F.Manifest, name: str, refresh: bool, page: int = 50000) -> None:
    dsid, geom, fields = LAYERS[name]
    fn = f"{name}.geojson"
    if man.have(fn, refresh):
        print(f"  {fn}: kept")
        return
    meta = metadata(dsid)
    feats, off, first = [], 0, None
    while True:
        p = {"$select": f"{fields},{geom}", "$where": f"intersects({geom}, '{ENV_WKT}')", "$order": ":id",
             "$limit": page, "$offset": off}
        url = f"{SODA}/resource/{dsid}.geojson?" + urllib.parse.urlencode(p)
        first = first or url
        f = json.loads(soda_get(url)).get("features", [])
        feats += f
        if len(f) < page:
            break
        off += page
    data = json.dumps({"type": "FeatureCollection", "features": feats}).encode()
    man.record(fn, data, first, licence=licence_text(meta), features=len(feats), **meta,
               note="features meeting the study envelope (both plans plus about 1.3 km); later pages add $offset")


def save_soda_csv(man: F.Manifest, fn: str, dsid: str, params: dict, refresh: bool, note: str, page: int = 50000) -> None:
    if man.have(fn, refresh):
        print(f"  {fn}: kept")
        return
    meta = metadata(dsid)
    parts, off, first = [], 0, None
    while True:
        p = dict(params, **{"$limit": page, "$offset": off})
        url = f"{SODA}/resource/{dsid}.csv?" + urllib.parse.urlencode(p)
        first = first or url
        b = soda_get(url)
        lines = b.decode().splitlines()
        parts.append(lines if not parts else lines[1:])
        if len(lines) - 1 < page:
            break
        off += page
    data = ("\n".join(sum(parts, [])) + "\n").encode()
    man.record(fn, data, first, licence=licence_text(meta), rows=sum(len(x) for x in parts) - 1, **meta, note=note)


def save_station_parcels(man: F.Manifest, refresh: bool, half_m: float = 450.0) -> None:
    """Parcels around every SF rail station (box of +-450 m, enough for the 1/4-mile band), for the comparison
    stations' lot-count share. One query per station; records de-duplicated on blklot."""
    fn = "parcels_stations.geojson"
    if man.have(fn, refresh):
        print(f"  {fn}: kept")
        return
    dsid, geom, fields = LAYERS["parcels"]
    meta = metadata(dsid)
    st = sf_stations()
    lon, lat = X.transform(st.x.values, st.y.values, CRS, 4326)
    dlat, dlon = half_m / 111320.0, half_m / (111320.0 * np.cos(np.radians(37.75)))
    seen, feats, first = set(), [], None
    for i, (x0, y0) in enumerate(zip(lon, lat)):
        box = "POLYGON(({0} {1},{2} {1},{2} {3},{0} {3},{0} {1}))".format(x0 - dlon, y0 - dlat, x0 + dlon, y0 + dlat)
        off = 0
        while True:
            p = {"$select": f"{fields},{geom}", "$where": f"intersects({geom}, '{box}')", "$order": ":id",
                 "$limit": 50000, "$offset": off}
            url = f"{SODA}/resource/{dsid}.geojson?" + urllib.parse.urlencode(p)
            first = first or url
            f = json.loads(soda_get(url)).get("features", [])
            for ft in f:
                k = ft["properties"].get("blklot")
                if k not in seen:
                    seen.add(k)
                    feats.append(ft)
            if len(f) < 50000:
                break
            off += 50000
        if i % 10 == 0:
            print(f"    station {i + 1}/{len(st)}: {len(feats):,} parcels")
    data = json.dumps({"type": "FeatureCollection", "features": feats}).encode()
    man.record(fn, data, first, licence=licence_text(meta), features=len(feats), stations=len(st), **meta,
               note=f"parcels meeting a box of +-{half_m:.0f} m around each of {len(st)} SF rail stations (NTM); first URL shown")


def fetch(refresh: bool = False) -> None:
    man = F.Manifest(DIR, "tod_cases_sf", "City and County of San Francisco (DataSF: Planning, DBI, Public Works); "
                     "BTS National Transit Map (stops)")
    man.m["approval"] = "Owner approved fetching this data on 2026-12-11."
    man.m["robots"] = "data.sf.gov/robots.txt: Crawl-delay: 1; only /browse-type search pages disallowed"
    F.ntm_rail_stops(man, "rail_stops.geojson", ["90003", "90015"], refresh)   # BART, SF Muni
    for name in LAYERS:
        save_soda_geojson(man, name, refresh)
    save_station_parcels(man, refresh)
    save_soda_csv(man, "permits_new_construction.csv", PERMITS_ID,
                  {"$select": PERMIT_FIELDS, "$where": "permit_type in ('1','2')", "$order": "permit_number"}, refresh,
                  note="DBI Building Permits, permit types 1 and 2 (new construction, new construction wood frame), "
                       "citywide (the coverage check is citywide); no address, parcel or contact fields requested")
    save_soda_csv(man, "permits_all_types_by_filed_year.csv", PERMITS_ID,
                  {"$select": "date_extract_y(filed_date) as year,permit_type,count(*) as rows",
                   "$group": "year,permit_type", "$order": "year,permit_type"}, refresh,
                  note="row counts of all permit types by filed year (server-side aggregate), to show the file's span")
    man.save()


# --------------------------------------------------------------------------- zoning rules

PER_LOT = {"RH-1(D)": 1, "RH-1": 1, "RH-1(S)": 2, "RH-2": 2, "RH-3": 3}
SQFT_PER_HOME = {"RM-1": 800, "RM-2": 600, "RM-3": 400, "RM-4": 200, "NC-1": 800, "NC-2": 800, "NC-S": 800, "NC-3": 600}
NO_HOMES = {"P", "OS"}
SQFT_PER_HOME_CONVENTION, FT_PER_FLOOR, COVERAGE = 1000.0, 10.0, 0.8


def height_ft(h) -> float:
    """'40-X' -> 40; '105-E' -> 105; 'OS' -> 0."""
    if not isinstance(h, str) or not h.strip():
        return np.nan
    if h.strip().upper().startswith("OS"):
        return 0.0
    m = re.match(r"\s*(\d+)", h)
    return float(m.group(1)) if m else np.nan


def uncapped(zone: str) -> bool:
    return zone.startswith("NCT") or zone.endswith(" NCT")


def homes_per_acre(zone, height, lot_sqft: float) -> float:
    if not isinstance(zone, str):
        return np.nan
    z = zone.strip().upper()
    if z in NO_HOMES:
        return 0.0
    if z in PER_LOT:
        return PER_LOT[z] * SQFT_PER_ACRE / lot_sqft if lot_sqft > 0 else np.nan
    if z in SQFT_PER_HOME:
        return SQFT_PER_ACRE / SQFT_PER_HOME[z]
    if uncapped(z):
        h = height_ft(height)
        return h / FT_PER_FLOOR * COVERAGE * SQFT_PER_ACRE / SQFT_PER_HOME_CONVENTION if np.isfinite(h) else np.nan
    return np.nan


# --------------------------------------------------------------------------- measure

def layer(name: str) -> pd.DataFrame:
    return X.read_vector(DIR / f"{name}.geojson", dst=CRS)


def lookup(px, py, L: pd.DataFrame, col: str) -> np.ndarray:
    k = X.first_within(np.asarray(px, float), np.asarray(py, float), list(L.geometry))
    return np.where(k >= 0, L[col].values[np.maximum(k, 0)], None)


def check_brackets() -> dict:
    """Count NCT polygons in each snapshot within the envelope: the 'before' layers must have none near each plan."""
    out = {}
    for name in ("zoning_2009", "zoning_2010", "zoning_2012", "zoning_2013"):
        z = layer(name)
        out[name] = sorted(z.loc[z.zoning_sim.astype(str).str.startswith("NCT"), "districtna"].astype(str).unique().tolist())
    return out


def stations(bart: str, radius: float = STOP_RADIUS_M) -> pd.DataFrame:
    s = X.read_vector(DIR / "rail_stops.geojson", dst=CRS)
    s = s[s.stop_type.astype(str).isin(["0", "1", "2", "12"])].reset_index(drop=True)
    b = s[(s.ntd_id.astype(str) == "90003") & (s.stop_name == bart) & (s.location_type.astype(str) == "1")]
    if len(b) != 1:
        raise RuntimeError(f"BART station {bart}: {len(b)} parent stops in the NTM layer")
    d = np.hypot(s.x.values - b.x.values[0], s.y.values - b.y.values[0])
    near = s[d <= radius].reset_index(drop=True)
    cx, cy, i = X.merge_stops(near.x.values, near.y.values, 75.0)
    st = near[["stop_name", "stop_type_text", "ntd_id"]].iloc[i].reset_index(drop=True)
    st["x"], st["y"] = cx, cy
    st.attrs["stops"] = sorted(set(near.stop_name.astype(str)))
    return st


def lots_on(eff: pd.Timestamp, name: str = "parcels") -> pd.DataFrame:
    p = layer(name)
    p = p[X.nonempty(list(p.geometry))].reset_index(drop=True)
    d = {c: pd.to_datetime(p[c], errors="coerce") if c in p else pd.Series(pd.NaT, index=p.index)
         for c in ("date_rec_add", "date_rec_drop", "date_map_add", "date_map_drop")}
    added = d["date_rec_add"].fillna(d["date_map_add"])
    dropped = d["date_rec_drop"].fillna(d["date_map_drop"])
    on = (added.isna() | (added <= eff)) & (dropped.isna() | (dropped > eff))
    p = p[on.values].copy()
    # one footprint per condominium set: the record whose blklot is the set's mapblklot, else the first
    p["_own"] = (p.blklot == p.mapblklot).astype(int)
    p = p.sort_values(["mapblklot", "_own"], ascending=[True, False]).drop_duplicates("mapblklot").reset_index(drop=True)
    p["acres"] = X.areas(list(p.geometry)) / ACRE
    p["x"], p["y"] = X.interior_points(list(p.geometry))
    return p


def norm(v) -> np.ndarray:
    """Upper-case, trimmed text (snapshots differ in case, e.g. 'Public' vs 'PUBLIC'); missing -> ''."""
    return np.array(["" if x is None or (isinstance(x, float) and np.isnan(x)) else str(x).strip().upper() for x in v])


def measure_place(place: str, cfg: dict, radius: float = STOP_RADIUS_M) -> tuple[dict, pd.DataFrame]:
    eff = pd.Timestamp(cfg["effective"])
    st = stations(cfg["bart"], radius)
    L = lots_on(eff)
    _, dist = X.nearest_lowest(L.x.values, L.y.values, st.x.values, st.y.values, QUARTER)
    L = L[np.isfinite(dist) & (dist <= QUARTER)].reset_index(drop=True)
    zb, za = layer(cfg["zoning_before"]), layer(cfg["zoning_after"])
    hb, ha = layer(cfg["height_before"]), layer(cfg["height_after"])
    L["zone_b"], L["zone_a"] = lookup(L.x, L.y, zb, "zoning_sim"), lookup(L.x, L.y, za, "zoning_sim")
    L["dist_b"], L["dist_a"] = lookup(L.x, L.y, zb, "districtna"), lookup(L.x, L.y, za, "districtna")
    L["h_b"], L["h_a"] = lookup(L.x, L.y, hb, "height"), lookup(L.x, L.y, ha, "height")
    sq = L.acres.values * SQFT_PER_ACRE
    L["hpa_b"] = [homes_per_acre(z, h, s) for z, h, s in zip(L.zone_b, L.h_b, sq)]
    L["hpa_a"] = [homes_per_acre(z, h, s) for z, h, s in zip(L.zone_a, L.h_a, sq)]
    L["changed"] = ((norm(L.zone_b) != norm(L.zone_a)) | (norm(L.dist_b) != norm(L.dist_a)) | (norm(L.h_b) != norm(L.h_a)))
    L["up"] = L.changed & (L.hpa_a > L.hpa_b)
    L["height_cut"] = L.changed & (L.h_a.map(height_ft) < L.h_b.map(height_ft))
    ch = L[L.changed]
    trans = (ch.assign(t=ch.zone_b.astype(str) + " " + ch.h_b.astype(str) + " -> " + ch.zone_a.astype(str) + " " + ch.h_a.astype(str))
             .groupby("t").agg(lots=("acres", "size"), acres=("acres", "sum"), up=("up", "sum")).sort_values("acres", ascending=False))
    tot, upa = float(L.acres.sum()), float(L.acres[L.up].sum())
    unk = int((L.changed & (L.hpa_a.isna() | L.hpa_b.isna())).sum())
    row = {
        "place": place, "effective": cfg["effective"],
        "stops": "; ".join(f"{n} ({t})" for n, t in zip(st.stop_name, st.stop_type_text)) + f" [NTM stops merged: {', '.join(st.attrs['stops'])}]",
        "stations_after_merge": len(st),
        "quarter_mile_lots": len(L), "quarter_mile_lot_acres": round(tot, 2),
        "changed_lots": int(L.changed.sum()), "changed_acres": round(float(L.acres[L.changed].sum()), 2),
        "upzoned_lots": int(L.up.sum()), "upzoned_acres": round(upa, 2),
        "height_cut_lots": int(L.height_cut.sum()), "height_cut_and_upzoned_lots": int((L.height_cut & L.up).sum()),
        "changed_not_upzoned_lots": int((L.changed & ~L.up).sum()), "changed_rule_unknown_lots": unk,
        "share": round(upa / tot, 4) if tot else np.nan,
        "share_changed_any": round(float(L.acres[L.changed].sum()) / tot, 4) if tot else np.nan,
        "passes_test1_under_30pct": bool(upa / tot < 0.30) if tot else None,
        "zoning_before": f"{LAYERS[cfg['zoning_before']][0]} + {LAYERS[cfg['height_before']][0]}",
        "zoning_after": f"{LAYERS[cfg['zoning_after']][0]} + {LAYERS[cfg['height_after']][0]}",
        "transitions": " | ".join(f"{t}: {r.lots} lots, {r.acres:.2f} ac, {int(r.up)} up" for t, r in trans.iterrows()),
    }
    return row, L


PLAN_DISTRICTS = {"sf_balboa_park_2009": ("NEIGHBORHOOD COMMERCIAL TRANSIT 1", "NEIGHBORHOOD COMMERCIAL TRANSIT-2",
                                          "OCEAN AVENUE NEIGHBORHOOD COMMERCIAL TRANSIT"),
                  "sf_glen_park_2012": ("GLEN PARK NEIGHBORHOOD COMMERCIAL TRANSIT",)}


def plan_wide(place: str, cfg: dict) -> tuple[dict, pd.DataFrame]:
    """Glen Park question: over all plan lots in the envelope (lots whose zoning or height changed between the
    snapshots and whose new district is one of the plan's NCT districts; not only within 1/4 mile), how many count as
    upzoned under the homes-per-acre rule and how many lost height. Changes between the snapshots that do not lead into
    a plan district (other ordinances, e.g. park land to OS) are counted separately."""
    L = lots_on(pd.Timestamp(cfg["effective"]))
    zb, za = layer(cfg["zoning_before"]), layer(cfg["zoning_after"])
    hb, ha = layer(cfg["height_before"]), layer(cfg["height_after"])
    zb_, za_ = lookup(L.x, L.y, zb, "districtna"), lookup(L.x, L.y, za, "districtna")
    hb_, ha_ = lookup(L.x, L.y, hb, "height"), lookup(L.x, L.y, ha, "height")
    zs_b, zs_a = lookup(L.x, L.y, zb, "zoning_sim"), lookup(L.x, L.y, za, "zoning_sim")
    ch = (norm(zb_) != norm(za_)) | (norm(hb_) != norm(ha_)) | (norm(zs_b) != norm(zs_a))
    other = ch & ~np.isin(norm(za_), PLAN_DISTRICTS[place])
    ch = ch & np.isin(norm(za_), PLAN_DISTRICTS[place])
    sq = L.acres.values * SQFT_PER_ACRE
    b = np.array([homes_per_acre(z, h, s) for z, h, s in zip(zs_b, hb_, sq)])
    a = np.array([homes_per_acre(z, h, s) for z, h, s in zip(zs_a, ha_, sq)])
    cut = np.array([height_ft(y) < height_ft(x) for x, y in zip(hb_, ha_)])
    L = L.assign(in_reform_area=ch & (a > b))   # the plan's upzoned lots (the reform area of the original 11)
    return {"place": place, "envelope_other_changed_lots_not_plan": int(other.sum()), "envelope_plan_lots": int(ch.sum()), "envelope_plan_upzoned_lots": int((ch & (a > b)).sum()),
            "envelope_plan_height_cut_lots": int((ch & cut).sum()),
            "envelope_plan_height_cut_and_upzoned_lots": int((ch & cut & (a > b)).sum()),
            "envelope_plan_acres": round(float(L.acres.values[ch].sum()), 2)}, L


def sf_stations() -> pd.DataFrame:
    """All National Transit Map rail stops (BART, Muni; stop types 0, 1, 2, 12) inside San Francisco (2024 census place),
    platforms within 150 m merged into one station (build_tod_station_lot_table.ntm_stations)."""
    pl = X.read_vector(RAW / "census_cb_2024" / "cb_2024_us_place_500k.zip", dst=CRS, columns=["NAME", "STATEFP"])
    city = pl[(pl.STATEFP == "06") & (pl.NAME == "San Francisco")]
    s = X.read_vector(DIR / "rail_stops.geojson", dst=CRS)
    s = s[s.stop_type.astype(str).isin(["0", "1", "2", "12"])].reset_index(drop=True)
    s = s[X.first_within(s.x.values, s.y.values, list(city.geometry)) >= 0].reset_index(drop=True)
    cx, cy, i = X.merge_stops(s.x.values, s.y.values, 75.0)
    st = s[["stop_name", "stop_type_text"]].iloc[i].reset_index(drop=True)
    st["x"], st["y"] = cx, cy
    st.attrs["n_stops"] = len(s)
    return st


def lot_count_coverage(place: str, cfg: dict, L: pd.DataFrame) -> dict:
    """The original 11's measure (run_tod_station_model.case_effects, column coverage minus comparison_coverage):
    each lot goes to its nearest station; in the 0-1/4 mile band, coverage = share of lots (count) in the reform area,
    at reform stations and at comparison stations (the city's other stations, in-city comparison as in
    station_cases/cluster_west.py). Reform stations: those within 250 m of the BART station (as above).
    L holds every envelope lot with in_reform_area. Lots outside the envelope cannot be in the reform area, so the
    comparison share's numerator is exact from the envelope; its denominator needs lots around every comparison
    station and is fetched only if the numerator is not zero."""
    st = sf_stations()
    b = stations(cfg["bart"])
    ref = np.zeros(len(st), bool)
    for x, y in zip(b.x, b.y):
        ref |= np.hypot(st.x.values - x, st.y.values - y) <= STOP_RADIUS_M
    k, d = X.nearest_lowest(L.x.values, L.y.values, st.x.values, st.y.values, QUARTER)
    inb = k >= 0
    is_ref = np.where(inb, ref[np.maximum(k, 0)], False)
    rl, cl = inb & is_ref, inb & ~is_ref
    cov = float(L.in_reform_area.values[rl].mean())
    cmp_num = int(L.in_reform_area.values[cl].sum())
    out = {"lot_count_share_reform": round(cov, 4), "reform_band_lots_count": int(rl.sum()),
           "comparison_stations": int((~ref).sum()), "comparison_upzoned_lots_in_band": cmp_num,
           "sf_ntm_rail_stops_in_city": st.attrs["n_stops"], "sf_stations_after_merge": len(st)}
    # denominator: every lot (station parcels, active on the effective date) whose nearest station is a comparison
    # station within 1/4 mile
    C = lots_on(pd.Timestamp(cfg["effective"]), "parcels_stations")
    kc, _ = X.nearest_lowest(C.x.values, C.y.values, st.x.values, st.y.values, QUARTER)
    cmp_den = int(((kc >= 0) & ~ref[np.maximum(kc, 0)]).sum())
    cc = cmp_num / cmp_den
    out.update(lot_count_share_comparison=round(cc, 5), comparison_band_lots_count=cmp_den,
               lot_count_share_difference=round(cov - cc, 4))
    out["passes_test1_lot_count_diff_under_30pct"] = bool(out["lot_count_share_difference"] < 0.30)
    return out


def permit_coverage() -> pd.DataFrame:
    p = pd.read_csv(DIR / "permits_new_construction.csv", dtype=str)
    for c in ("filed_date", "issued_date"):
        p[c] = pd.to_datetime(p[c], errors="coerce")
    p["proposed_units"] = pd.to_numeric(p.proposed_units, errors="coerce")
    p["existing_units"] = pd.to_numeric(p.existing_units, errors="coerce")
    # one row per permit (rows repeat for permits with several addresses): the largest proposed units
    q = p.sort_values("proposed_units", ascending=False).drop_duplicates("permit_number")
    withu = q[q.proposed_units > 0]
    earliest = {k: int(withu[k].dt.year.min()) for k in ("filed_date", "issued_date")}
    rows = []
    bps = bps_sf()
    for y in range(2002, 2019):
        f, i = withu[withu.filed_date.dt.year == y], withu[withu.issued_date.dt.year == y]
        rows.append({"year": y, "permits_with_units_filed": len(f), "proposed_units_filed": float(f.proposed_units.sum()),
                     "permits_with_units_issued": len(i), "proposed_units_issued": float(i.proposed_units.sum()),
                     "net_units_issued": float((i.proposed_units - i.existing_units.fillna(0)).sum()),
                     "census_bps_units_authorized_sf_county": bps.get(y, np.nan)})
    out = pd.DataFrame(rows)
    out["dbi_issued_over_bps"] = (out.proposed_units_issued / out.census_bps_units_authorized_sf_county).round(3)
    out.attrs["earliest"] = earliest
    out.attrs["first_filed_any"] = str(withu.filed_date.min().date())
    out.attrs["first_issued_any"] = str(withu.issued_date.min().date())
    return out


def bps_sf() -> dict:
    """Census Building Permits Survey, San Francisco County (06075) units authorized, from files already on disk
    (data/raw/tod_cases/bps_county 1996-2014; data/raw/census_bps_county 2015 on). Public domain."""
    out = {}
    for y in range(2002, 2019):
        f = RAW / ("tod_cases/bps_county" if y < 2015 else "census_bps_county") / f"co{y}a.txt"
        if not f.exists():
            continue
        for line in f.read_text(errors="replace").splitlines():
            c = line.split(",")
            if len(c) > 18 and c[1].strip() == "06" and c[2].strip() == "075":
                out[y] = float(c[7]) + float(c[10]) + float(c[13]) + float(c[16])
    return out


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--no-fetch", action="store_true")
    a = ap.parse_args(argv)
    if not a.no_fetch:
        fetch(a.refresh)
    OUT.mkdir(parents=True, exist_ok=True)
    br = check_brackets()
    print("NCT districts per snapshot (envelope):", json.dumps(br, indent=1))
    ok = (not any("BALBOA" in s.upper() or "OCEAN" in s.upper() for s in br["zoning_2009"])
          and not any("GLEN" in s.upper() for s in br["zoning_2012"]) and any("GLEN" in s.upper() for s in br["zoning_2013"])
          and len(br["zoning_2010"]) > 0)
    man = json.loads((DIR / "manifest.json").read_text())["files"]
    src = "; ".join(f"{k}: {v.get('dataset_id', 'NTM')} ({v['licence']})" for k, v in man.items())
    rows = []
    for place, cfg in PLACES.items():
        r, _ = measure_place(place, cfg)
        r5, _ = measure_place(place, cfg, 500.0)
        r["share_stops_within_500m_variant"] = r5["share"]
        r["stops_500m_variant"] = r5["stops"]
        pw, LA = plan_wide(place, cfg)
        r.update(pw)
        r.update(lot_count_coverage(place, cfg, LA))
        r["snapshot_bracket_check"] = "passed" if ok else "FAILED"
        r["method_notes"] = (
            "Share = upzoned lot acres / lot acres with representative point within 402 m of a reform station "
            "(as the original 11: district_share over station lot tables). Lots: acdm-wktn parcels active on the "
            "effective date, one footprint per condominium set. Upzoned: changed zoning or height district and more "
            "homes per acre allowed after (caps by right per SF Planning Code secs. 209.1, 711-713; NCT zones: height / "
            "10 ft x 80% coverage x 43,560 / 1,000 sq ft per home; conventions). Before/after zoning from SF Planning "
            "yearly snapshots on DataSF, bracketing checked by script (NCT absent before, present after). "
            "Comparison stops' coverage not subtracted (no comparison stop set for these candidates).")
        r["sources"] = src
        rows.append(r)
    D = pd.DataFrame(rows)
    D.to_csv(OUT / "sf_district_share.csv", index=False)
    P = permit_coverage()
    P["earliest_filed_year_with_units"] = P.attrs["earliest"]["filed_date"]
    P["earliest_issued_year_with_units"] = P.attrs["earliest"]["issued_date"]
    P["balboa_needs_2003_on"] = "covered" if P.attrs["earliest"]["issued_date"] <= 2003 and (P.permits_with_units_issued[P.year >= 2003] > 0).all() else "NOT covered"
    P["source"] = f"DataSF {PERMITS_ID} ({man['permits_new_construction.csv']['licence']}); Census BPS county files (public domain)"
    P.to_csv(OUT / "sf_permit_coverage.csv", index=False)
    print(D.drop(columns=["sources", "method_notes", "transitions"]).T.to_string())
    for t in D.transitions:
        print(t)
    print(P.drop(columns=["source"]).to_string())
    print("first filed / issued with units:", P.attrs["first_filed_any"], P.attrs["first_issued_any"])


if __name__ == "__main__":
    main()
