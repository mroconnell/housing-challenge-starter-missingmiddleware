"""BC Bill 47 transit-oriented areas (TOAs), City of Vancouver: edge test (difference in discontinuities).

Exploratory, not audited, owner-requested. Rules: docs/tod/BC_TOA_EDGE_PLAN.md (locked before any count).
Reads data/raw/tod_bc_toa/ (see its manifest.json). Writes reference/tod_bc_toa_edge.csv (summaries only).

Standard library only (no numpy), so it runs on any Python 3.10+. Run with -I:
    python -I scripts/run_tod_bc_toa_edge.py

Units: distances in metres (local flat projection around 49.25 N); areas in acres; rates in homes per 100 lot
acres a year.
"""
from __future__ import annotations

import csv
import json
import math
import random
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "tod_bc_toa"
OUT = ROOT / "reference" / "tod_bc_toa_edge.csv"

# ---------------------------------------------------------------- projection (metres)
LAT0, LON0 = 49.25, -123.10
_phi = math.radians(LAT0)
M_LAT = 111132.92 - 559.82 * math.cos(2 * _phi) + 1.175 * math.cos(4 * _phi)  # metres per degree latitude
M_LON = 111412.84 * math.cos(_phi) - 93.5 * math.cos(3 * _phi)  # metres per degree longitude
SQM_PER_ACRE = 4046.8564224


def proj(lon: float, lat: float) -> tuple[float, float]:
    return ((lon - LON0) * M_LON, (lat - LAT0) * M_LAT)


# ---------------------------------------------------------------- stations: B.C. Reg. 265/2023 schedule
# (name, longitude, latitude, kind) copied from the regulation (saved in data/raw/tod_bc_toa/bc_reg_265_2023.html;
# checked against it at run time).
STATIONS = [
    ("29th Avenue", -123.045929, 49.244197, "open"),
    ("Arbutus", -123.152824, 49.263830, "planned"),
    ("Broadway-City Hall", -123.114467, 49.263080, "open"),
    ("Bridgeport", -123.125889, 49.195529, "open"),
    ("Burrard", -123.119331, 49.285622, "open"),
    ("Commercial-Broadway", -123.068444, 49.262940, "open"),
    ("Dunbar Loop", -123.185592, 49.234479, "bus"),
    ("Gilmore", -123.013492, 49.264950, "open"),
    ("Granville", -123.115660, 49.283164, "open"),
    ("Great Northern Way-Emily Carr", -123.095094, 49.267081, "planned"),
    ("Joyce-Collingwood", -123.031791, 49.238399, "open"),
    ("King Edward", -123.115450, 49.249175, "open"),
    ("Kootenay Loop", -123.026260, 49.281284, "bus"),
    ("Langara-49th Avenue", -123.116554, 49.225731, "open"),
    ("Main Street-Science World", -123.100329, 49.273146, "open"),
    ("Marine Drive", -123.117058, 49.209779, "open"),
    ("Mount Pleasant", -123.101139, 49.262920, "planned"),
    ("Nanaimo", -123.055705, 49.248237, "open"),
    ("Oakridge-41st Avenue", -123.116295, 49.233739, "open"),
    ("Oak-VGH", -123.124488, 49.263387, "planned"),
    ("Olympic Village", -123.114786, 49.266564, "open"),
    ("Renfrew", -123.045271, 49.258924, "open"),
    ("Rupert", -123.032850, 49.260754, "open"),
    ("South Granville", -123.138440, 49.263594, "planned"),
    ("Stadium-Chinatown", -123.109156, 49.279287, "open"),
    ("Vancouver City Centre", -123.118177, 49.282413, "open"),
    ("VCC-Clark", -123.078783, 49.265761, "open"),
    ("Waterfront", -123.111532, 49.285929, "open"),
    ("Yaletown-Roundhouse", -123.121999, 49.274571, "open"),
]
CAMBIE = {"King Edward", "Oakridge-41st Avenue", "Langara-49th Avenue", "Marine Drive"}
DOWNTOWN = {"Waterfront", "Burrard", "Granville", "Vancouver City Centre", "Yaletown-Roundhouse", "Stadium-Chinatown"}
PLANNED_DROP_M, BUS_DROP_M = 950.0, 550.0

# Broadway Plan approximate box (Vine St to Clark Dr, 1st Ave to 16th Ave), from the City's street-intersection points
# (Vine & W 1st, Vine & W 16th, Clark & E 14th/15th/16th). Approximation, labelled in the plan.
BP_BOX = (-123.1579, -123.0775, 49.2568, 49.2709)  # west, east, south, north

# ---------------------------------------------------------------- windows
BEFORE = (date(2017, 1, 1), date(2023, 11, 30))
AFTER_MAIN_START = date(2024, 7, 1)
AFTER_SENS_START = date(2023, 12, 1)


def years(a: date, b: date) -> float:
    """Window length in years, both ends inclusive."""
    return ((b - a).days + 1) / 365.25


# ---------------------------------------------------------------- geometry helpers
def ring_area(r) -> float:
    s = 0.0
    for i in range(len(r) - 1):
        s += r[i][0] * r[i + 1][1] - r[i + 1][0] * r[i][1]
    return abs(s) / 2.0


def point_in_ring(x: float, y: float, r) -> bool:
    inside = False
    n = len(r)
    j = n - 1
    for i in range(n):
        xi, yi = r[i]
        xj, yj = r[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def point_in_poly(x: float, y: float, polys) -> bool:
    """polys: list of polygons, each a list of rings (outer first, then holes), projected."""
    for rings in polys:
        if point_in_ring(x, y, rings[0]) and not any(point_in_ring(x, y, h) for h in rings[1:]):
            return True
    return False


def seg_dist(px, py, ax, ay, bx, by) -> float:
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def dist_point_poly(px: float, py: float, polys) -> float:
    """Shortest distance (m) from a point to a (multi)polygon; 0 if the point is inside."""
    if point_in_poly(px, py, polys):
        return 0.0
    best = math.inf
    for rings in polys:
        for r in rings:
            for i in range(len(r) - 1):
                d = seg_dist(px, py, r[i][0], r[i][1], r[i + 1][0], r[i + 1][1])
                if d < best:
                    best = d
    return best


def edge_side(d: float, c: float, h: float, donut: float = 0.0):
    """Side of edge c for a lot at distance d: 'in' if c-h <= d <= c (more allowed), 'out' if c < d <= c+h;
    None if outside the bandwidth or within the donut."""
    if abs(d - c) < donut:
        return None
    if c - h <= d <= c:
        return "in"
    if c < d <= c + h:
        return "out"
    return None


# ---------------------------------------------------------------- unit reader
WORDNUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
NUM = r"(\d{1,4}|one|two|three|four|five|six|seven|eight|nine|ten)"
UNITWORD = r"(?:units|homes|dwellings|dwelling unit|residential unit)\b"
TOTAL_RE = re.compile(r"total of\s+" + NUM + r"\s+((?:[a-z\-/()]+\s+){0,3}?)" + UNITWORD)
COUNT_RE = re.compile(r"\b" + NUM + r"\s+((?:[a-z\-/()]+\s+){0,3}?)" + UNITWORD)
BAD_WORDS = re.compile(r"lock|storey|stor(?:age)?|parking|a/c|\bac\b|air|hrv|mechanical|heat|condens|hvac|rooftop|"
                       r"commercial|retail|office|cru|amenity|bike|bicycle|electrical|loading|hotel|room|"
                       r"sleeping|housekeeping")  # sleeping/housekeeping: added after the first run (fix)
# Fix after the first run (labelled in the plan's results): street addresses ("<house number> <street> St - dwelling unit") and a
# builder's name ("360 Dream Homes Ltd") were read as counts. A match is now dropped if a word between the number and
# "units" is a street word, if the unit word is singular and N > 1, or if "ltd/inc/corp" follows.
STREET = {"n", "s", "e", "w", "av", "ave", "avenue", "st", "street", "dr", "drive", "rd", "road", "blvd", "way", "pl",
          "place", "cres", "crescent", "ln", "mews", "hwy", "mall", "kingsway", "broadway", "-"}
COMPANY_RE = re.compile(r"\s*(?:ltd|inc|corp|limited)\b")


def _bad(m, t) -> bool:
    words = m.group(2).split()
    singular = not m.group(0).rstrip().endswith("s")
    return (bool(BAD_WORDS.search(m.group(2))) or any(w in STREET for w in words)
            or (singular and _n(m.group(1)) != 1) or bool(COMPANY_RE.match(t, m.end())))
SITE_RE = re.compile(r"below grade|below-grade|site permit|project site|site work")
DEFAULTS = {
    "Single Detached House": 1, "Laneway House": 1, "Infill Single Detached House": 1, "Infill": 1,
    "Freehold Rowhouse": 1, "Dwelling Unit": 1, "Dwelling Unit for a Caretaker": 1, "Micro Dwelling": 1,
    "Secondary Suite": 1, "1FD on Sites w/ More Than One Principal Building": 1,
    "Single Detached House w/Sec Suite": 2, "1FD w/ Family Suite": 2, "Principal Dwelling Unit w/Lock Off": 2,
    "Duplex": 2, "Infill Duplex": 2, "Infill Two-Family Dwelling": 2, "2FD on Sites w/ Mult Principal Bldg": 2,
    "Duplex w/Secondary Suite": 4,
}


def _n(s: str) -> int:
    return WORDNUM[s] if s in WORDNUM else int(s)


def read_units(desc: str | None, cats) -> tuple[int, str]:
    """Homes on one permit and how they were read: 'total', 'count', 'category' or 'unread' (0)."""
    t = (desc or "").lower().replace("\r", " ").replace("\n", " ")
    for m in TOTAL_RE.finditer(t):
        if not _bad(m, t):
            n = _n(m.group(1))
            if 0 < n <= 1500:
                return n, "total"
    best = 0
    for m in COUNT_RE.finditer(t):
        if _bad(m, t):
            continue
        n = _n(m.group(1))
        if 0 < n <= 1500:
            best = max(best, n)
    if best:
        return best, "count"
    d = max((DEFAULTS.get(c, 0) for c in (cats or [])), default=0)
    return (d, "category") if d else (0, "unread")


def combine(items) -> int:
    """Homes on one parcel in one window from its permits: items = [(units, how, is_site)].
    Identical text-read numbers count once; site/below-grade permits count only if larger than the rest."""
    text_nums, cat_sum, site_max = set(), 0, 0
    for u, how, site in items:
        if site:
            site_max = max(site_max, u)
        elif how in ("total", "count"):
            text_nums.add(u)
        else:
            cat_sum += u
    other = sum(text_nums) + cat_sum
    return site_max if site_max > other else other


# ---------------------------------------------------------------- loading
def load_polys(geom):
    if not geom:
        return None
    if geom["type"] == "Polygon":
        cs = [geom["coordinates"]]
    elif geom["type"] == "MultiPolygon":
        cs = geom["coordinates"]
    else:
        return None
    return [[[proj(x, y) for x, y, *_ in ring] for ring in poly] for poly in cs]


def check_station_table() -> int:
    html = (RAW / "bc_reg_265_2023.html").read_text(encoding="utf-8", errors="replace")
    missing = [n for n, lon, lat, _ in STATIONS if f"{lon:.6f}" not in html or f"{lat:.6f}" not in html]
    if missing:
        print("FLAG: station coordinates not found in regulation file:", missing)
    return len(missing)


def build_lots():
    parks = []
    for f in json.load(open(RAW / "parks_polygon_representation.geojson"))["features"]:
        p = load_polys(f.get("geometry"))
        if p:
            xs = [x for poly in p for x, _ in poly[0]]
            ys = [y for poly in p for _, y in poly[0]]
            parks.append((min(xs), max(xs), min(ys), max(ys), p))
    st = [(n, *proj(lon, lat), k) for n, lon, lat, k in STATIONS]
    open_st = [s for s in st if s[3] == "open"]
    other_st = [s for s in st if s[3] != "open"]
    bx0, by0 = proj(BP_BOX[0], BP_BOX[2])
    bx1, by1 = proj(BP_BOX[1], BP_BOX[3])
    lots, dropped = [], defaultdict(int)
    for f in json.load(open(RAW / "property_parcel_polygons.geojson"))["features"]:
        P = load_polys(f.get("geometry"))
        if not P:
            dropped["no geometry"] += 1
            continue
        area = sum(ring_area(rs[0]) - sum(ring_area(h) for h in rs[1:]) for rs in P)
        if area < 30 or area > 200000:
            dropped["area under 30 m2 or over 20 ha"] += 1
            continue
        pts = [pt for rs in P for pt in rs[0][:-1]]
        cx = sum(x for x, _ in pts) / len(pts)
        cy = sum(y for _, y in pts) / len(pts)
        if any(a <= cx <= b and c <= cy <= d and point_in_poly(cx, cy, pp) for a, b, c, d, pp in parks):
            dropped["centre in a park"] += 1
            continue
        rad = max(math.hypot(x - cx, y - cy) for x, y in pts)
        cd = sorted((math.hypot(sx - cx, sy - cy), n, sx, sy) for n, sx, sy, _ in open_st)
        best, bname = math.inf, None
        for c0, n, sx, sy in cd:
            if c0 - rad > best:
                break
            d = dist_point_poly(sx, sy, P)
            if d < best:
                best, bname = d, n
        near_planned = near_bus = False
        for n, sx, sy, k in other_st:
            lim = PLANNED_DROP_M if k == "planned" else BUS_DROP_M
            if math.hypot(sx - cx, sy - cy) - rad <= lim and dist_point_poly(sx, sy, P) <= lim:
                if k == "planned":
                    near_planned = True
                else:
                    near_bus = True
        lots.append(dict(
            P=P, cx=cx, cy=cy, rad=rad, acres=area / SQM_PER_ACRE, d=best, st=bname, dc=cd[0][0], st_c=cd[0][1],
            bp=bx0 <= cx <= bx1 and by0 <= cy <= by1, planned=near_planned, bus=near_bus,
            cambie=bname in CAMBIE, downtown=bname in DOWNTOWN))
    return lots, dict(dropped)


def link_permits(lots, latest_holder):
    """Assign permits to lots; returns per-lot window sums and data-check counts."""
    CELL = 100.0
    grid = defaultdict(list)
    for i, L in enumerate(lots):
        x0, x1 = L["cx"] - L["rad"], L["cx"] + L["rad"]
        y0, y1 = L["cy"] - L["rad"], L["cy"] + L["rad"]
        for gx in range(int(math.floor(x0 / CELL)), int(math.floor(x1 / CELL)) + 1):
            for gy in range(int(math.floor(y0 / CELL)), int(math.floor(y1 / CELL)) + 1):
                grid[(gx, gy)].append(i)
    feats = json.load(open(RAW / "issued_building_permits.geojson"))["features"]
    latest = max(date.fromisoformat(f["properties"]["issuedate"][:10]) for f in feats if f["properties"].get("issuedate"))
    latest_holder.append(latest)
    wins = {"before": BEFORE, "after": (AFTER_MAIN_START, latest), "after_s": (AFTER_SENS_START, latest)}
    per = defaultdict(lambda: defaultdict(list))  # lot -> (window, kind) -> items
    chk = defaultdict(int)
    for f in feats:
        p = f["properties"]
        tow = p.get("typeofwork")
        uses = p.get("propertyuse") or []
        if tow == "New Building" and ("Dwelling Uses" in uses or "Live-Work Uses" in uses):
            kind = "new"
        elif tow == "Demolition / Deconstruction" and "Dwelling Uses" in uses:
            kind = "demo"
        else:
            continue
        if not p.get("issuedate"):
            chk[f"{kind}: no issue date"] += 1
            continue
        dt = date.fromisoformat(p["issuedate"][:10])
        ws = [w for w, (a, b) in wins.items() if a <= dt <= b]
        if not ws:
            continue
        u, how = read_units(p.get("projectdescription"), p.get("specificusecategory"))
        site = bool(SITE_RE.search((p.get("projectdescription") or "").lower()))
        for w in ws:
            chk[f"{kind} {w}: permits"] += 1
            chk[f"{kind} {w}: read by {how}"] += 1
        g = f.get("geometry")
        if not g or g.get("type") != "Point":
            for w in ws:
                chk[f"{kind} {w}: unlinked (no point)"] += 1
            continue
        x, y = proj(*g["coordinates"][:2])
        cand = grid.get((int(math.floor(x / CELL)), int(math.floor(y / CELL))), [])
        hit = next((i for i in cand if point_in_poly(x, y, lots[i]["P"])), None)
        if hit is None:
            near = [(dist_point_poly(x, y, lots[i]["P"]), i) for gx in (-1, 0, 1) for gy in (-1, 0, 1)
                    for i in grid.get((int(math.floor(x / CELL)) + gx, int(math.floor(y / CELL)) + gy), [])]
            near = [t for t in near if t[0] <= 30.0]
            hit = min(near)[1] if near else None
        if hit is None:
            for w in ws:
                chk[f"{kind} {w}: unlinked (no lot within 30 m)"] += 1
            continue
        for w in ws:
            per[hit][(w, kind)].append((u, how, site))
    for i, L in enumerate(lots):
        for w in wins:
            new = combine(per[i][(w, "new")]) if per[i].get((w, "new")) else 0
            lost = combine(per[i][(w, "demo")]) if per[i].get((w, "demo")) else 0
            L[f"{w}_created"] = new
            L[f"{w}_net"] = new - lost
            L[f"{w}_permits"] = len(per[i].get((w, "new"), []))
    return wins, dict(chk)


# ---------------------------------------------------------------- estimator
def side_sums(lots, c, h, donut, dkey, outcome, after):
    """Per station cluster: {cluster: {side: [acres, sum dRate, sum beforeRate, n lots, permits b, permits a,
    homes b, homes a]}}."""
    yb = years(*BEFORE)
    S = defaultdict(lambda: {"in": [0.0] * 8, "out": [0.0] * 8})
    for L in lots:
        s = edge_side(L[dkey], c, h, donut)
        if s is None:
            continue
        cl = L["st"] if dkey == "d" else L["st_c"]
        b = L[f"before_{outcome}"] / yb
        a = L[f"{after}_{outcome}"] / L["_ya"][after]
        v = S[cl][s]
        v[0] += L["acres"]; v[1] += a - b; v[2] += b; v[3] += 1
        v[4] += L["before_permits"]; v[5] += L[f"{after}_permits"]
        v[6] += L[f"before_{outcome}"]; v[7] += L[f"{after}_{outcome}"]
    return S


def stat(S, clusters):
    tot = {"in": [0.0] * 8, "out": [0.0] * 8}
    for cl in clusters:
        for s in ("in", "out"):
            for k in range(8):
                tot[s][k] += S[cl][s][k]
    if tot["in"][0] <= 0 or tot["out"][0] <= 0:
        return None, None, tot
    eff = 100 * tot["in"][1] / tot["in"][0] - 100 * tot["out"][1] / tot["out"][0]
    bal = 100 * tot["in"][2] / tot["in"][0] - 100 * tot["out"][2] / tot["out"][0]
    return eff, bal, tot


def pct(v, q):
    v = sorted(v)
    if not v:
        return None
    k = (len(v) - 1) * q
    lo, hi = math.floor(k), math.ceil(k)
    return v[lo] + (v[hi] - v[lo]) * (k - lo)


def estimate(lots, c, h=75.0, donut=0.0, dkey="d", outcome="net", after="after", draws=1000, seed=20261201):
    S = side_sums(lots, c, h, donut, dkey, outcome, after)
    cl = sorted(S)
    eff, bal, tot = stat(S, cl)
    rng = random.Random(seed)
    E, B, miss = [], [], 0
    for _ in range(draws):
        e, b, _t = stat(S, [rng.choice(cl) for _ in cl]) if cl else (None, None, None)
        if e is None:
            miss += 1
            continue
        E.append(e); B.append(b)
    return dict(effect=eff, lo=pct(E, 0.05), hi=pct(E, 0.95), balance=bal, bal_lo=pct(B, 0.05), bal_hi=pct(B, 0.95),
                lots_in=int(tot["in"][3]), lots_out=int(tot["out"][3]), acres_in=tot["in"][0], acres_out=tot["out"][0],
                permits_before_in=int(tot["in"][4]), permits_before_out=int(tot["out"][4]),
                permits_after_in=int(tot["in"][5]), permits_after_out=int(tot["out"][5]),
                homes_before_in=tot["in"][6], homes_before_out=tot["out"][6],
                homes_after_in=tot["in"][7], homes_after_out=tot["out"][7],
                clusters=len(cl), missing_draws=miss)


def reading(r):
    if r["effect"] is None or r["lots_in"] < 20 or r["lots_out"] < 20:
        return "not estimable"
    bal_ok = r["bal_lo"] is not None and r["bal_lo"] <= 0 <= r["bal_hi"]
    word = "positive" if r["lo"] > 0 else "negative" if r["hi"] < 0 else "no detectable change"
    return word if bal_ok else word + "; fails balance (not usable)"


def main() -> None:
    nbad = check_station_table()
    lots_all, dropped = build_lots()
    latest = []
    wins, chk = link_permits(lots_all, latest)
    ya = {"after": years(*wins["after"]), "after_s": years(*wins["after_s"])}
    for L in lots_all:
        L["_ya"] = ya
    main_lots = [L for L in lots_all if not (L["bp"] or L["planned"] or L["bus"])]
    variants = [
        ("main (75 m)", main_lots, {}),
        ("bandwidth 40 m", main_lots, dict(h=40.0)),
        ("bandwidth 150 m", main_lots, dict(h=150.0)),
        ("donut 25 m (75 m)", main_lots, dict(donut=25.0)),
        ("after from 2023-12-01", main_lots, dict(after="after_s")),
        ("created only (not net)", main_lots, dict(outcome="created")),
        ("new residential permits (count)", main_lots, dict(outcome="permitcount")),
        ("distance to lot centre", main_lots, dict(dkey="dc")),
        ("without Cambie stations", [L for L in main_lots if not L["cambie"]], {}),
        ("Cambie stations only", [L for L in main_lots if L["cambie"]], {}),
        ("without downtown stations", [L for L in main_lots if not L["downtown"]], {}),
        ("owner literal: planned stations and bus loops not dropped", [L for L in lots_all if not L["bp"]], {}),
        ("Broadway Plan included (nothing dropped)", lots_all, {}),
    ]
    for L in lots_all:  # outcome "permitcount" = count of new residential building permits
        for w in ("before", "after", "after_s"):
            L[f"{w}_permitcount"] = L[f"{w}_permits"]
    rows = []
    for c in (200.0, 400.0, 800.0, 1200.0):
        for name, lots, kw in variants:
            r = estimate(lots, c, **kw)
            r.update(edge_m=int(c), variant=name, bandwidth_m=kw.get("h", 75.0), reading=reading(r))
            rows.append(r)
            print(f"{int(c):>5} m | {name:<58} | eff {r['effect'] if r['effect'] is None else round(r['effect'],1)}"
                  f" ({r['lo'] and round(r['lo'],1)} to {r['hi'] and round(r['hi'],1)}) | bal "
                  f"{r['balance'] is not None and round(r['balance'],1)} ({r['bal_lo'] and round(r['bal_lo'],1)} to "
                  f"{r['bal_hi'] and round(r['bal_hi'],1)}) | lots {r['lots_in']}/{r['lots_out']} | {r['reading']}")
    cols = ["edge_m", "variant", "bandwidth_m", "effect", "lo", "hi", "balance", "bal_lo", "bal_hi", "reading",
            "lots_in", "lots_out", "acres_in", "acres_out", "permits_before_in", "permits_before_out",
            "permits_after_in", "permits_after_out", "homes_before_in", "homes_before_out", "homes_after_in",
            "homes_after_out", "clusters", "missing_draws"]
    with open(OUT, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["# BC Bill 47 TOA edge test, City of Vancouver. Exploratory, not audited, owner-requested. "
                    "Units: effect/balance = net new homes permitted per 100 lot acres a year (inside minus outside; "
                    "effect is after minus before); lo/hi = 90% interval, 1,000 station-cluster bootstrap draws. "
                    f"Before 2017-01-01..2023-11-30; after 2024-07-01..{latest[0]}. Plan: docs/tod/BC_TOA_EDGE_PLAN.md"])
        w.writerow(cols)
        for r in rows:
            w.writerow([round(r[k], 2) if isinstance(r[k], float) else ("" if r[k] is None else r[k]) for k in cols])
    print("\nlatest issue date:", latest[0], "| after years:", round(ya["after"], 3), "| before years:",
          round(years(*BEFORE), 3))
    print("station coordinate mismatches:", nbad)
    print("lots kept:", len(lots_all), "| main sample lots:", len(main_lots), "| dropped:", dropped)
    print("in Broadway box:", sum(L["bp"] for L in lots_all), "| near planned:", sum(L["planned"] for L in lots_all),
          "| near bus loop:", sum(L["bus"] for L in lots_all))
    for k in sorted(chk):
        print(" ", k, chk[k])
    # station-point check against the City's open station layer
    cityst = json.load(open(RAW / "rapid_transit_stations.geojson"))["features"]
    offs = []
    for n, lon, lat, k in STATIONS:
        if k != "open":
            continue
        x, y = proj(lon, lat)
        dd = [math.hypot(x - proj(*f["geometry"]["coordinates"][:2])[0], y - proj(*f["geometry"]["coordinates"][:2])[1])
              for f in cityst if f.get("geometry")]
        offs.append((round(min(dd)), n))
    print("regulation point to nearest City station point (m):", sorted(offs))


if __name__ == "__main__":
    sys.exit(main())
