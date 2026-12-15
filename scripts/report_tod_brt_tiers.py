"""Report-only BRT tiers (docs/tod/RAPID_BUS_STANDARD_PLAN_2026-12-14.md, amendments 1 and 2). No tool change.

    uv run --all-extras python scripts/report_tod_brt_tiers.py

Prints stops, stations, statewide 1/4-mile lot acres, central and range for each tier. Needs the NTM location layer,
the MCTS GTFS and the Madison GTFS (read-only, AQ-082; fetch_tod_transit.py --only madison_gtfs). Per-stop served-by
flags go to data/processed/tod_station_area/brt_served_flags_2026-12-14.parquet (never committed). Only counts are
published. Madison counts: Data provided under license granted by City of Madison, WI, Metro Transit.
"""
import sys, json, zipfile
sys.path.insert(0, 'scripts'); sys.path.insert(0, '.')
import numpy as np, pandas as pd
import build_tod_statewide_land_scale as B
from missing_middleware import geom as G
from missing_middleware.tod import transit as T
X, SW = B.X, B.SW
Q = 402.0
cs = X.read_vector(SW.COUSUB, dst=SW.CRS_M).reset_index(drop=True)
_, g = SW.stations(cs)          # every rail/rapid stop of the location layer, with muni
L = pd.concat([B.city_lots(), B.other_lots()], ignore_index=True)
H = dict(e=34.213562479435204, lo=3829.876073646953, hi=16744.58562085987, fac=4874.1 / 100 * 5 * 1.2269)
CITY = [SW.MILWAUKEE_CITY, SW.MADISON_CITY]
def tier(mask, label):
    s = g[mask]
    n = 0; xs = []; ys = []
    for part in (s[s.muni.isin(CITY)], s[~s.muni.isin(CITY)]):
        if len(part):
            cx, cy, _ = X.merge_stops(part.x.values, part.y.values, 75.0); xs += list(cx); ys += list(cy)
    d = X.nearest_lowest(L.px.values, L.py.values, np.array(xs), np.array(ys), B.MILE)[1]
    a = L.acres[d <= Q].sum(); k = a / 100 * 5 / H["fac"]
    print(f"{label}: stops {len(s)}, stations {len(xs)}, acres {a:,.1f}, central {H['e']*a/100*5:,.0f}, range {H['lo']*k:,.0f}-{H['hi']*k:,.0f}")
    return {"tier": label, "stops": len(s), "stations": len(xs), "acres_quarter": round(a, 3),
            "central": round(H["e"] * a / 100 * 5, 1), "range_low": round(H["lo"] * k, 1), "range_high": round(H["hi"] * k, 1)}
rail = g.agency.isin(["City of Milwaukee", "City of Kenosha", "Northeast Illinois Regional Commuter Railroad Corporation"])
mad = g.agency.eq("City of Madison"); cn1 = g.agency.eq("Milwaukee County")
tier(np.ones(len(g), bool), "All qualifying today (location layer)")
tier(rail.values, "Locked BRT tier (no clean NTD-NTM match; = rail+streetcar+Metra)")
tier((rail & g.agency.ne("Northeast Illinois Regional Commuter Railroad Corporation")).values, "Rail only, no Metra")
tier((rail | mad).values, "M2: + Route A within 30 m of NTM line (labelled exception)")
# 15 m check for Route A
from missing_middleware import geom_extra_tod as XT
rl = G.read_geojson("data/raw/tod_transit/ntm/routes.geojson").to_crs(SW.CRS_M)
r = rl.attrs; lines = [rl.polys[i] for i in np.flatnonzero((r.ntd_id.astype(str) == "50005") & (r.route_short_name == "A"))]
gm = g[mad]
near15 = XT.points_near_lines(gm.x.values, gm.y.values, lines, 15.0)
m15 = rail.values.copy(); m15[np.flatnonzero(mad.values)[near15]] = True
tier(m15, "M2 at 15 m (check)")
def gtfs(f, short):
    with zipfile.ZipFile(f) as z:
        rt, tr, st = (pd.DataFrame(T.read_gtfs_table(z, n)) for n in ("routes.txt", "trips.txt", "stop_times.txt"))
        cal = pd.DataFrame(T.read_gtfs_table(z, "calendar.txt")) if "calendar.txt" in z.namelist() else pd.DataFrame()
        cd = pd.DataFrame(T.read_gtfs_table(z, "calendar_dates.txt")) if "calendar_dates.txt" in z.namelist() else pd.DataFrame()
    ids = set(rt.route_id[rt.route_short_name.str.strip() == short])
    t = tr[tr.route_id.isin(ids)]
    s = st[st.trip_id.isin(set(t.trip_id))]
    served = set(s.stop_id.str.strip())
    # busiest weekday service: the service_id set active on the weekday date with most trips of the route
    dates = {}
    if len(cal):
        for _, c in cal.iterrows():
            for d in pd.date_range(c.start_date, c.end_date):
                if d.weekday() < 5 and c[["monday","tuesday","wednesday","thursday","friday"][d.weekday()]] == "1":
                    dates.setdefault(d.strftime("%Y%m%d"), set()).add(c.service_id)
    if len(cd):
        for _, c in cd.iterrows():
            d = pd.Timestamp(c.date)
            if d.weekday() < 5:
                (dates.setdefault(c.date, set()).add if c.exception_type == "1" else dates.setdefault(c.date, set()).discard)(c.service_id)
    best = max(dates, key=lambda d: t.service_id.isin(dates[d]).sum())
    tt = t[t.service_id.isin(dates[best])]
    ss = s[s.trip_id.isin(set(tt.trip_id))].merge(tt[["trip_id", "direction_id"]], on="trip_id")
    ss["sec"] = ss.departure_time.map(lambda v: sum(int(a) * b for a, b in zip(v.split(":"), (3600, 60, 1))))
    out = {}
    for dr, g0 in ss.groupby("direction_id"):
        stop = g0.stop_id.value_counts().idxmax()
        x = np.sort(g0.sec[g0.stop_id == stop].values)
        w = x[(x >= 7 * 3600) & (x <= 9 * 3600)]
        # gaps within 7-9, including the gap into the window from the previous trip
        prev = x[x < 7 * 3600][-1:] ; nxt = x[x > 9 * 3600][:1]
        seq = np.r_[prev, w, nxt]
        out[dr] = round(float(np.diff(seq).max() / 60), 1) if len(seq) > 1 else None
    return served, best, out, len(ids)
served, day, hw, nr = gtfs("data/raw/tod_transit/gtfs/50008_mcts.zip", "CN1")
print("CN1 GTFS: busiest weekday", day, "peak max gap by direction (min)", hw)
cs1 = cn1.values & g.stop_id.astype(str).str.strip().isin(served).values
print(f"CN1 line rule {int(cn1.sum())} stops; served by CN1 trips {int(cs1.sum())} ({cs1.sum()/cn1.sum():.0%})")
tier((rail | mad).values | cs1, "M2 + CN1 served-by (CN1 not NTD RB; report only)")
tier((rail | mad | cn1).values, "M2 + CN1 line rule (report only)")
print("Route A stops 30 m:", int(mad.sum()), "15 m:", int(near15.sum()))

mserved, mday, mhw, mnr = gtfs("data/raw/tod_transit/gtfs/50005_madison.zip", "A")
ms = mad.values & g.stop_id.astype(str).str.strip().isin(mserved).values
print("Route A GTFS: routes", mnr, "busiest weekday", mday, "peak max gap by direction (min)", mhw)
print(f"Route A line rule {int(mad.sum())} stops; served by Route A trips {int(ms.sum())} ({ms.sum()/mad.sum():.0%})")
tier(rail.values | ms, "Rail + Route A served-by (Madison GTFS)")
B = tier(rail.values | ms | cs1, "Rail + Route A served-by + CN1 served-by")
# The B sensitivity of the rail main line (docs/tod/RAIL_MAIN_LINE_PLAN_2026-12-14.md section 5): counts only
pd.DataFrame([B | {"label": "effect measured at rail stations, applied to bus rapid transit",
                   "post_hoc": "post hoc: this rule was chosen after the numbers were seen",
                   "reason": "the owner holds bus stops to a very high standard, and no studied place had bus rapid transit",
                   "credit": "Madison counts: Data provided under license granted by City of Madison, WI, Metro Transit."}]
             ).to_csv(SW.REFERENCE / "tod_sensitivity_brt_at_rail_rate.csv", index=False, lineterminator="\n")
print("wrote reference/tod_sensitivity_brt_at_rail_rate.csv")

out = g[mad | cn1][["agency", "stop_id"]].copy()
out["served_by_route"] = np.where(out.agency.eq("City of Madison"), ms[(mad | cn1).values], cs1[(mad | cn1).values])
f = SW.RAW.parent / "processed" / "tod_station_area" / "brt_served_flags_2026-12-14.parquet"
if not f.exists():
    out.to_parquet(f, index=False)
    print("wrote", f)
