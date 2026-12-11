"""TOD fake-law test: fake reform stops (docs/tod/FAKE_STOPS_PLAN.md, plan v2, locked on Ryan's "go" 2026-12-07).

Inside each of the 11 district places, comparison stops (never real reform stops) are split at random into a fake
"reform" group and a fake "comparison" group, and the central line's 1/4-mile effect is computed on that split:
    100 x (after homes / after years - before homes / before years) / lot acres, fake reform minus fake comparison,
with the counted window totals (run_tod_station_model.event_windows "permit_est", hand-check corrections), implausible
lots out, land counted once (acres_land). A split where either group has no existing homes or no land is redrawn (the
central drops such a case), at most MAX_TRIES times. Redraws and failed draws are counted per case and printed; if any
fake set has an empty slot (no usable split in MAX_TRIES), the run stops and reports it (no silent drops).

Sizes (plan section 4):
  main          k = real reform stops, capped at half the comparison stops (rounded down, at least 1); the cap is a
                convention.
  matched land  stops added in random order until the fake group holds the real reform group's share of the case's
                1/4-mile lot acres (reform / (reform + comparison)), capped at half the comparison acres; at least one
                stop is left as comparison.
Shared city draw (default; method fix 2026-12-11, audit spec). In each fake set, each city gets ONE random order of
its stations, keyed by stop_key (stop ids are numbered per case). Each case in the city takes, in that order, the first
k stations of its own comparison pool (after its spillover screen) as fake reform stops; its other comparison stops are
fake comparison. Matched land: stations are added in that same order until the acre share is met. Cities with several
cases: New York and Philadelphia (rezonings), Seattle (Mount Baker, Othello; Roosevelt if present), San Francisco
(Balboa Park, Glen Park, if present). If any case in a city has no usable split, the whole city order is redrawn (at
most MAX_TRIES); a case still failing after that is counted and left out of its city's mean. New York and Philadelphia:
the city's fake is the mean over its rezonings (those with a real effect, as the central).
Former method (--independent-draws; "former method, too narrow for multi-case cities (post hoc comparison)"): each
rezoning draws its own fake stops independently; Seattle: Mount Baker 2014 and Othello 2012 share 10 comparison
stations (matched by stop_key, asserted to be exactly 10), both fake groups drawn together without overlap from those
10, the stops not drawn being the shared fake comparison. Independent draws make the fake spread too narrow for New York
and Philadelphia, whose real mean averages overlapping cases. Nested (shared) draws make fake reform sets overlap more
than real ones (in NY, 57 of 158 real reform stations are shared): the shared draw is probably a little wide
(conservative), the independent draw a little narrow; the truth lies between. Both are reported; the shared draw is
primary.
Austin (1 comparison stop): main = 11 slots, Austin's slot an independent fresh draw for a randomly chosen other place.
Checks: 10 places without Austin; matched land; Seattle merged (one slot holding the mean of its two fakes; real
average recomputed the same way); spillover (comparison stops within 1/2 mile of any real reform stop in the same place,
all rezonings for New York and Philadelphia, stop table coordinates, left out of the draws).
Reported first: the smallest detectable effect, 2.486 x the SD of the fake averages. Then fake median, 5th and 95th
percentiles; Wisconsin homes (x 299.00, read from reference/tod_optiond_line.csv as the central: 4,874.1 / 100 x 5 x
1.2269; 33.5373 x 299.00 rounds to 10,028); range 10,028 - fake p95 to 10,028 - fake p5; point (33.54 - fake median) x
299.00; rank (share of fake sets >= the real average).

    OMP_NUM_THREADS=1 uv run --all-extras python scripts/run_tod_fake_stops.py --sanity-only   (no fakes drawn)
    OMP_NUM_THREADS=1 uv run --all-extras python scripts/run_tod_fake_stops.py   -> reference/tod_fake_stops*.csv (results, per place, draw counts)
        also: tod_fake_stops_detect_rank_shared.csv, tod_fake_stops_detect_rank_independent.csv (post hoc) and
        tod_fake_stops_detect_rank_change.csv (shared minus independent, Wisconsin homes near stops, Years 1-5)
    ... --independent-draws   -> the former method only, files suffixed _independent
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from missing_middleware.paths import REFERENCE  # noqa: E402

Z = 2.486
SEED, SETS = 20261207, 10_000
WI_FACTOR = 4874.1 / 100 * 5 * 1.2269          # 299.00; main() checks it against reference/tod_optiond_line.csv
# Re-locked 2026-12-11 to the counted run's 11-place average (docs/tod/STUDY_SET_RUN_2026-12-11.md): R1-R4, NY/PHL rule
# rows only, Austin from the city land-use swap (--austin-lots-dir). Locked 2026-12-07: 33.5373 (10,028).
SANITY_MEAN = 34.2136
CENTRAL = 10_230
LOCKED_2026_12_07 = (33.5373, 10_028)
TOOL_RANGE = (3922, 16335)
SPILL_M = 805.0                                 # 1/2 mile
MAX_TRIES = 200
BAND = "0-1/4"
SEATTLE_SHARED = 10
STATS: Counter = Counter()                      # (case, "redraws" | "failed") over the current fake_sets call
SEATTLE = ("seattle_mount_baker_2014", "seattle_othello_2012")
METHOD_LABEL = {"shared": "shared city draw (primary)",
                "independent": "former method, too narrow for multi-case cities (post hoc comparison)"}
TRAIN = ["New York", "Philadelphia", "austin_2009", "charlotte_2019", "chicago_2015", "denver_2018", "portland_2020",
         "seattle_mount_baker_2014", "seattle_othello_2012", "slc_2010", "stpaul_2011"]


@dataclass
class Case:
    """Per-stop totals of one case within 1/4 mile: d = after / ya - before / yb (homes a year), ac = lot acres,
    e = existing homes; index = stop_id."""
    name: str
    place: str
    reform: pd.DataFrame
    comp: pd.DataFrame
    near_reform: set          # comparison stop ids within 1/2 mile of a real reform stop in the same place
    keys: dict = field(default_factory=dict)   # stop_id -> stop_key (station identity across cases)

    def key(self, sid):
        return self.keys.get(sid, sid)

    @property
    def real(self) -> float:
        return effect(self.reform, self.comp)

    def acre_share(self) -> float:
        a, c = self.reform.ac.sum(), self.comp.ac.sum()
        return float(a / (a + c))


def effect(r: pd.DataFrame, c: pd.DataFrame) -> float:
    """The central's formula on two groups of stops (nan where a group has no existing homes or no land)."""
    if r.e.sum() <= 0 or c.e.sum() <= 0 or r.ac.sum() <= 0 or c.ac.sum() <= 0:
        return np.nan
    return float(100 * r.d.sum() / r.ac.sum() - 100 * c.d.sum() / c.ac.sum())


def k_main(n_reform: int, n_comp: int) -> int:
    return max(1, min(n_reform, n_comp // 2))


def pick_land(rng, comp: pd.DataFrame, share: float) -> np.ndarray:
    """Random order; add stops until the fake group's acres reach min(share, 1/2) of the comparison acres. At least one
    stop stays comparison."""
    order = rng.permutation(comp.index.values)
    target = min(share, 0.5) * comp.ac.sum()
    cum = np.cumsum(comp.ac.reindex(order).values)
    n = int(np.searchsorted(cum, target) + 1)
    return order[:min(n, len(order) - 1)]


def split_effect(d: np.ndarray, ac: np.ndarray, e: np.ndarray, m: np.ndarray) -> float:
    """effect() on arrays: m marks the fake reform stops, the rest are the fake comparison."""
    r_e, c_e, r_ac, c_ac = e[m].sum(), e[~m].sum(), ac[m].sum(), ac[~m].sum()
    if r_e <= 0 or c_e <= 0 or r_ac <= 0 or c_ac <= 0:
        return np.nan
    return float(100 * d[m].sum() / r_ac - 100 * d[~m].sum() / c_ac)


def fake_once(rng, c: Case, how: str, spill: bool) -> float:
    comp = c.comp.drop(index=[s for s in c.comp.index if s in c.near_reform]) if spill else c.comp
    n = len(comp)
    if n < 2:
        return np.nan
    d, ac, e = comp.d.values, comp.ac.values, comp.e.values
    k = k_main(len(c.reform), n)
    share = min(c.acre_share(), 0.5)
    for t in range(MAX_TRIES):
        m = np.zeros(n, bool)
        if how == "main":
            m[rng.choice(n, k, replace=False)] = True
        else:
            order = rng.permutation(n)
            cum = np.cumsum(ac[order])
            m[order[:min(int(np.searchsorted(cum, share * ac.sum()) + 1), n - 1)]] = True
        v = split_effect(d, ac, e, m)
        if np.isfinite(v):
            STATS[(c.name, "redraws")] += t
            return v
    STATS[(c.name, "redraws")] += MAX_TRIES
    STATS[(c.name, "failed")] += 1
    return np.nan


def seattle_joint(rng, cases: dict, how: str, spill: bool) -> tuple[float, float]:
    """Both Seattle fakes from the 10 shared comparison stops, without overlap; the rest = shared fake comparison."""
    a, b = cases[SEATTLE[0]], cases[SEATTLE[1]]
    # stop ids are numbered per case: match stations by stop_key
    A = a.comp.rename(index=a.key)
    B = b.comp.rename(index=b.key)
    shared = sorted(set(A.index) & set(B.index))
    if a.keys and b.keys:
        assert len(shared) == SEATTLE_SHARED, f"Seattle shared comparison stations: {len(shared)}"
    if spill:
        near = {a.key(s) for s in a.near_reform} | {b.key(s) for s in b.near_reform}
        shared = [s for s in shared if s not in near]
    A, B = A.loc[shared], B.loc[shared]                    # same stations; totals from each case's own lot table
    for t in range(MAX_TRIES):
        if how == "main":
            ka, kb = k_main(len(a.reform), len(shared)), k_main(len(b.reform), len(shared))
            draw = rng.choice(np.array(shared), ka + kb, replace=False)
            sa, sb = draw[:ka], draw[ka:]
        else:
            sa = pick_land(rng, A, a.acre_share())
            rest = A.drop(index=sa)
            sb = pick_land(rng, B.loc[rest.index], b.acre_share())
        rest = [s for s in shared if s not in set(sa) | set(sb)]
        if not rest:
            continue
        va, vb = effect(A.loc[sa], A.loc[rest]), effect(B.loc[sb], B.loc[rest])
        if np.isfinite(va) and np.isfinite(vb):
            STATS[("seattle_joint", "redraws")] += t
            return va, vb
    STATS[("seattle_joint", "redraws")] += MAX_TRIES
    STATS[("seattle_joint", "failed")] += 1
    return np.nan, np.nan


def city_group(case: str, place: str) -> str:
    """The city whose cases share one random station order per fake set."""
    if place in ("New York", "Philadelphia"):
        return place
    if case.startswith("seattle_"):
        return "Seattle"
    if case.startswith(("sf_", "san_francisco")) or "balboa" in case or "glen_park" in case:
        return "San Francisco"
    return place


def pool(c: Case, spill: bool) -> pd.DataFrame:
    """A case's comparison stops, less those within 1/2 mile of a real reform stop if spill."""
    return c.comp.drop(index=[s for s in c.comp.index if s in c.near_reform]) if spill else c.comp


def city_fakes(rng, cs: list, how: str, spill: bool, city: str) -> dict:
    """Shared city draw: one random order of the city's stations (by stop_key); each case takes, in that order, the
    first k of its own pool (main) or stations until its acre share is met (land). Returns {case: fake effect}."""
    pools = {c.name: pool(c, spill) for c in cs}
    out = {}
    use = []
    for c in cs:
        if len(pools[c.name]) < 2:
            STATS[(c.name, "too_few_stops")] += 1
            out[c.name] = np.nan
        else:
            use.append(c)
    if not use:
        return out
    keys = sorted({c.key(s) for c in use for s in pools[c.name].index}, key=str)
    at = {k: i for i, k in enumerate(keys)}
    prep = []
    for c in use:
        p = pools[c.name]
        pos = np.array([at[c.key(s)] for s in p.index])
        prep.append((c, pos, p.d.values, p.ac.values, p.e.values, len(p)))
    vals = {}
    for t in range(MAX_TRIES):
        rank = np.empty(len(keys), int)
        rank[rng.permutation(len(keys))] = np.arange(len(keys))      # rank[station] = place in the city order
        vals = {}
        for c, pos, d, ac, e, n in prep:
            o = np.argsort(rank[pos], kind="stable")                  # this case's pool, in the city order
            m = np.zeros(n, bool)
            if how == "main":
                m[o[:k_main(len(c.reform), n)]] = True
            else:
                share = min(c.acre_share(), 0.5)
                cum = np.cumsum(ac[o])
                m[o[:min(int(np.searchsorted(cum, share * ac.sum()) + 1), n - 1)]] = True
            vals[c.name] = split_effect(d, ac, e, m)
        if all(np.isfinite(v) for v in vals.values()):
            STATS[(city, "redraws")] += t
            out.update(vals)
            return out
    STATS[(city, "redraws")] += MAX_TRIES
    for k, v in vals.items():
        if not np.isfinite(v):
            STATS[(k, "failed")] += 1
    out.update(vals)
    return out


# ---------------------------------------------------------------------------------------------------------------------
def load(src: Path | None = None) -> dict[str, Case]:
    import run_tod_station_model as M
    src = src or M.OUT
    T = pd.read_csv(REFERENCE / "tod_stop_table.csv", usecols=["case", "role", "stop_id", "stop_key", "lat", "lon"],
                    low_memory=False)
    T["place"] = T.case.map(M.city_of)
    out = {}
    for f in sorted(src.glob("lots_*.parquet")):
        case = f.stem.removeprefix("lots_")
        place = M.city_of(case)
        if place not in TRAIN:
            continue
        if case == "austin_2009" and M.AUSTIN_SRC is not None and src == M.OUT:
            f = Path(M.AUSTIN_SRC) / f.name                 # --austin-lots-dir (the city land-use swap)
        D = pd.read_parquet(f, columns=["group", "band", "stop_id", "homes_existing", "homes_before_win", "homes_after_win",
                                        "in_reform_area", "implausible", "acres_land"])
        if (f.parent / f"events_{case}.parquet").exists():
            D = M.event_windows(case, D, "permit_est", f.parent)
        D = D[~D.implausible.fillna(False) & (D.band == BAND)]
        yb, ya = M.windows(case)
        g = D.groupby("stop_id").agg(group=("group", "first"), a=("homes_after_win", "sum"), b=("homes_before_win", "sum"),
                                     ac=("acres_land", "sum"), e=("homes_existing", "sum"))
        g["d"] = g.a / ya - g.b / yb
        t = T[T.case == case].set_index("stop_id")
        missing = set(g.index) - set(t.index)
        assert not missing, f"{case}: lot-table stop ids not in the stop table: {sorted(missing)[:10]}"
        rs = T[(T.place == place) & (T.role == "reform")]   # every real reform stop in the place (all rezonings)
        near = set()
        if len(rs):
            for sid, r in t[t.role == "comparison"].iterrows():
                if haversine(r.lat, r.lon, rs.lat.values, rs.lon.values).min() <= SPILL_M:
                    near.add(sid)
        out[case] = Case(case, place, g[g.group == "reform"], g[g.group == "comparison"], near, t.stop_key.to_dict())
    return out


def haversine(lat, lon, lats, lons) -> np.ndarray:
    p = np.pi / 180
    a = np.sin((lats - lat) * p / 2) ** 2 + np.cos(lat * p) * np.cos(lats * p) * np.sin((lons - lon) * p / 2) ** 2
    return 2 * 6_371_000 * np.arcsin(np.sqrt(a))


def real_by_place(cases: dict) -> pd.Series:
    r = pd.Series({k: c.real for k, c in cases.items()}).dropna()
    return r.groupby(lambda k: cases[k].place).mean()


def place_fake(rng, cases: dict, by_place: dict, place: str, how: str, spill: bool) -> float:
    """Former method: one fresh fake for a place, each rezoning drawn on its own (mean over its rezonings for New York
    and Philadelphia)."""
    vals = [fake_once(rng, cases[k], how, spill) for k in by_place[place]]
    vals = [v for v in vals if np.isfinite(v)]       # a failed rezoning is counted in STATS, not hidden
    return float(np.mean(vals)) if vals else np.nan


def shared_place_values(rng, cases: dict, by_place: dict, places: list, how: str, spill: bool) -> dict:
    """Shared city draw for the given places: one city order per city; a place's fake = mean over its cases."""
    cities: dict[str, list] = {}
    for p in places:
        for k in by_place[p]:
            cities.setdefault(city_group(k, p), []).append(k)
    vals = {}
    for city, ks in cities.items():
        vals.update(city_fakes(rng, [cases[k] for k in ks], how, spill, city))
    out = {}
    for p in places:
        v = [vals[k] for k in by_place[p] if np.isfinite(vals[k])]   # a failed case is counted in STATS, not hidden
        out[p] = float(np.mean(v)) if v else np.nan
    return out


def fake_sets(cases: dict, how: str = "main", spill: bool = False, sets: int = SETS, seed: int = SEED,
              independent: bool = False) -> pd.DataFrame:
    """One row per fake set: each place's fake (Austin: a borrowed fresh draw) and the averages of the versions.
    Default: shared city draw. independent=True: the former method (each case drawn on its own; Seattle joint)."""
    rng = np.random.default_rng(seed)
    STATS.clear()
    real = pd.Series({k: c.real for k, c in cases.items()})
    by_place: dict[str, list] = {}
    for k, c in cases.items():
        if np.isfinite(real[k]):
            by_place.setdefault(c.place, []).append(k)
    usable = [p for p in by_place if p != "austin_2009"]
    rows = []
    for _ in range(sets if not independent else 0):
        row = shared_place_values(rng, cases, by_place, usable, how, spill)
        donor = usable[rng.integers(len(usable))]
        # Austin's slot: a fresh draw for a random other place (its whole city redrawn, the donor's value taken)
        donor_city = city_group(by_place[donor][0], donor)
        mates = [p for p in usable if any(city_group(k, p) == donor_city for k in by_place[p])]
        row["austin_2009"] = shared_place_values(rng, cases, by_place, mates, how, spill)[donor]
        row["austin_donor"] = donor
        rows.append(row)
    for _ in range(sets if independent else 0):
        row = {}
        sa, sb = seattle_joint(rng, cases, how, spill)
        row[SEATTLE[0]], row[SEATTLE[1]] = sa, sb
        for p in usable:
            if p not in SEATTLE:
                row[p] = place_fake(rng, cases, by_place, p, how, spill)
        donor = usable[rng.integers(len(usable))]
        row["austin_2009"] = place_fake(rng, cases, by_place, donor, how, spill)
        row["austin_donor"] = donor
        rows.append(row)
    F = pd.DataFrame(rows)
    ten = list(usable)
    empty = F[ten + ["austin_2009"]].isna()
    if empty.any().any():
        raise SystemExit(f"stopped: {int(empty.any(axis=1).sum())} fake sets have an empty slot "
                         f"({empty.sum()[empty.sum() > 0].to_dict()}); counts {dict(STATS)}")
    F["avg_11"] = F[ten + ["austin_2009"]].mean(axis=1)
    F["avg_10"] = F[ten].mean(axis=1)
    sea = F.reindex(columns=list(SEATTLE)).mean(axis=1)          # nan (skipped) where no Seattle case is drawn
    others = [p for p in ten if p not in SEATTLE]
    F["avg_seattle_merged"] = pd.concat([F[others + ["austin_2009"]], sea.rename("seattle")], axis=1).mean(axis=1)
    return F


def summarise(F: pd.DataFrame, col: str, real_avg: float, label: str, factor: float = WI_FACTOR) -> dict:
    x = F[col].dropna().values
    lo, med, hi = np.percentile(x, [5, 50, 95])
    sd = float(np.std(x, ddof=1))
    return {"version": label, "fake_sets": len(x), "real_average": real_avg,
            "smallest_detectable": Z * sd, "detectable_over_real": Z * sd / real_avg,
            "fake_median": med, "fake_p5": lo, "fake_p95": hi,
            "fake_median_wi": med * factor, "fake_p5_wi": lo * factor, "fake_p95_wi": hi * factor,
            "range_low_wi": (real_avg - hi) * factor, "range_high_wi": (real_avg - lo) * factor,
            "point_wi": (real_avg - med) * factor, "rank_share_at_or_above_real": float((x >= real_avg).mean()),
            "reading": "stands out from chance" if real_avg > hi else "can't tell from chance"}


def detect_rank(F: pd.DataFrame, col: str, real_avg: float, label: str, method: str, factor: float = WI_FACTOR) -> dict:
    """Smallest detectable effect and the real result's rank among the fake sets, in the effect's units and in tool
    units (extra homes near stops, Wisconsin, Years 1-5 = effect per 100 lot acres a year x 4,874.1 / 100 x 5 x 1.2269)."""
    x = F[col].dropna().values
    sd = Z * float(np.std(x, ddof=1))
    at_or_above = int((x >= real_avg).sum())
    return {"method": method, "method_label": METHOD_LABEL[method], "version": label, "fake_sets": len(x),
            "real_average": real_avg, "smallest_detectable_per_100_acres_year": sd,
            "smallest_detectable_wi_homes_years_1_5": sd * factor, "detectable_over_real": sd / real_avg,
            "fake_sets_at_or_above_real": at_or_above, "rank_share_at_or_above_real": at_or_above / len(x),
            "real_rank_from_top": at_or_above + 1, "rank_out_of": len(x) + 1}


def run_method(cases, method: str, sets: int, fac: float, real11: float, real10: float, real_sea: float, rp: pd.Series):
    """All versions under one draw method: (summary rows, per-place rows, draw counts, detect/rank rows)."""
    rows, per_place, counts, dr = [], [], [], []
    for how, spill, tag in (("main", False, "main"), ("land", False, "matched land"), ("main", True, "spillover")):
        F = fake_sets(cases, how, spill, sets, independent=(method == "independent"))
        counts += [{"method": method, "version": tag, "case": k, "count": kind, "n": v} for (k, kind), v in sorted(STATS.items())]
        versions = [("avg_11", real11, f"{tag}: 11 slots (Austin borrowed)")]
        if tag == "main":
            versions += [("avg_10", real10, "check: 10 places without Austin"),
                         ("avg_seattle_merged", real_sea, "check: Seattle merged")]
        for col, real, label in versions:
            rows.append({"method": method, **summarise(F, col, real, label, fac)})
            dr.append(detect_rank(F, col, real, label, method, fac))
        if tag == "main":
            for p in rp.index:
                x = F[p].dropna().values
                per_place.append({"method": method, "place": p, "real_effect": rp[p], "fake_median": np.median(x),
                                  "fake_p5": np.percentile(x, 5), "fake_p95": np.percentile(x, 95), "fake_sets": len(x),
                                  "note": "borrowed from another place each set" if p == "austin_2009" else ""})
    return rows, per_place, counts, dr


def main() -> None:
    import run_tod_station_model as M
    ap = argparse.ArgumentParser()
    ap.add_argument("--sanity-only", action="store_true", help="check the real effects only; draw no fakes")
    ap.add_argument("--sets", type=int, default=SETS)
    ap.add_argument("--independent-draws", action="store_true",
                    help=f"{METHOD_LABEL['independent']}: run only that method; files suffixed _independent")
    ap.add_argument("--quiet", action="store_true", help="print only 'ok' and timings (smoke checks)")
    ap.add_argument("--austin-lots-dir", nargs="?", const=str(M.AUSTIN_SWAP), default=None,
                    help="read Austin 2009 from this folder (the city land-use swap, the default when given bare); the "
                         "counted run of 2026-12-11 and the re-locked sanity constant use it")
    a = ap.parse_args()
    if a.austin_lots_dir:
        M.AUSTIN_SRC = Path(a.austin_lots_dir)
    cases = load()
    # sanity: per case = case_effects("permit_est"); plain average over 11 places = SANITY_MEAN (re-locked 2026-12-11;
    # needs --austin-lots-dir, the city land-use swap)
    stored = M.case_effects("permit_est")
    stored = stored[(stored.band == BAND) & stored.city.isin(TRAIN)].set_index("case").effect_per_100_acres
    mine = pd.Series({k: c.real for k, c in cases.items()}).dropna()
    assert set(mine.index) == set(stored.index), set(mine.index) ^ set(stored.index)
    assert np.allclose(mine.sort_index().values, stored.sort_index().values, atol=1e-9)
    rp = real_by_place(cases)
    assert len(rp) == 11 and round(rp.mean(), 4) == SANITY_MEAN, (
        f"11-place average {rp.mean():.4f} != re-locked {SANITY_MEAN}"
        + ("" if M.AUSTIN_SRC is not None else " (the counted run reads Austin with --austin-lots-dir)"))
    real11 = float(rp.mean())
    od = pd.read_csv(REFERENCE / "tod_optiond_line.csv").set_index("line").loc["optiond_average"]
    fac = float(od.wi_acres_quarter) / 100 * 5 * float(od.statewide_scale)      # the central's factor
    assert abs(fac - WI_FACTOR) < 1e-9 and round(real11 * fac) == CENTRAL, (fac, real11 * fac)
    real10 = float(rp.drop("austin_2009").mean())
    sea_real = rp[list(SEATTLE)].mean()
    real_sea = float(pd.concat([rp.drop(list(SEATTLE)), pd.Series({"seattle": sea_real})]).mean())
    # per place: stops and acres, real and fake (main k), spillover exclusions
    info = []
    for k, c in cases.items():
        kk = k_main(len(c.reform), len(c.comp)) if len(c.comp) >= 2 else 0
        info.append({"case": k, "place": c.place, "real_effect": c.real, "reform_stops": len(c.reform),
                     "comparison_stops": len(c.comp), "fake_k_main": kk, "reform_acres": c.reform.ac.sum(),
                     "comparison_acres": c.comp.ac.sum(), "reform_acre_share": c.acre_share(),
                     "comparison_stops_within_half_mile_of_reform": len(c.near_reform)})
    I = pd.DataFrame(info)
    say = (lambda *x, **k: None) if a.quiet else print
    say(f"sanity ok: 11-place real average {real11:.4f} (x {fac:.2f} = {real11 * fac:,.0f})")
    if a.sanity_only:
        print(I.groupby("place")[["reform_stops", "comparison_stops", "fake_k_main", "comparison_stops_within_half_mile_of_reform"]].median())
        return
    import time
    primary = "independent" if a.independent_draws else "shared"
    sfx = "_independent" if a.independent_draws else ""
    t0 = time.perf_counter()
    rows, per_place, counts, dr = run_method(cases, primary, a.sets, fac, real11, real10, real_sea, rp)
    timings = {primary: time.perf_counter() - t0}
    R = pd.DataFrame(rows)
    R["method_label"] = METHOD_LABEL[primary]
    R["tool_range_wi"] = f"{TOOL_RANGE[0]:,} to {TOOL_RANGE[1]:,}"
    R.to_csv(REFERENCE / f"tod_fake_stops{sfx}.csv", index=False)
    P = pd.DataFrame(per_place).merge(I.groupby("place")[["reform_stops", "comparison_stops", "fake_k_main", "reform_acres",
                                                          "comparison_acres"]].median().reset_index(), on="place", how="left")
    P.to_csv(REFERENCE / f"tod_fake_stops_by_place{sfx}.csv", index=False)
    C = pd.DataFrame(counts)
    C.to_csv(REFERENCE / f"tod_fake_stops_draw_counts{sfx}.csv", index=False)
    D = {primary: pd.DataFrame(dr)}
    if primary == "shared":                     # the former method, post hoc, for the detect/rank comparison only
        t0 = time.perf_counter()
        _, _, c2, dr2 = run_method(cases, "independent", a.sets, fac, real11, real10, real_sea, rp)
        timings["independent"] = time.perf_counter() - t0
        D["independent"] = pd.DataFrame(dr2)
        pd.DataFrame(c2).to_csv(REFERENCE / "tod_fake_stops_draw_counts_independent_posthoc.csv", index=False)
    for m, X in D.items():
        X.to_csv(REFERENCE / f"tod_fake_stops_detect_rank_{m}.csv", index=False)
    if len(D) == 2:
        S, O = D["shared"].set_index("version"), D["independent"].set_index("version")
        CH = pd.DataFrame({
            "smallest_detectable_wi_homes_shared": S.smallest_detectable_wi_homes_years_1_5,
            "smallest_detectable_wi_homes_independent": O.smallest_detectable_wi_homes_years_1_5,
            "change_wi_homes_shared_minus_independent": S.smallest_detectable_wi_homes_years_1_5
            - O.smallest_detectable_wi_homes_years_1_5,
            "fake_sets_at_or_above_real_shared": S.fake_sets_at_or_above_real,
            "fake_sets_at_or_above_real_independent": O.fake_sets_at_or_above_real,
            "fake_sets": S.fake_sets}).reset_index()
        CH["note"] = ("shared draw primary (probably a little wide, conservative); independent draw = "
                      + METHOD_LABEL["independent"] + "; the truth lies between")
        CH.to_csv(REFERENCE / "tod_fake_stops_detect_rank_change.csv", index=False)
    if a.quiet:
        print("ok", " ".join(f"{m} {t:.1f}s" for m, t in timings.items()))
        return
    pd.set_option("display.width", 250)
    print(R.round(3).to_string(index=False))
    print(P.round(2).to_string(index=False))
    print("redraws and failed draws (failed cases in New York and Philadelphia are left out of that city's mean):")
    print(C[C.n > 0].to_string(index=False) if len(C) else "none")
    for m, X in D.items():
        print(X.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
