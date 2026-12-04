"""TOD shift tests, S3: power check before S4 (docs/tod/SHIFT_TEST_PLAN.md section 4, S3; Ryan's "go" 2026-12-04).

Question: can whole-city permit counts see effects the size of the station-area gains at all? Two designs:
  A  city against the rest of its own metro (the S4 design): change in the city's new homes per 1,000 existing homes a
     year, after minus before, minus the same for the other permit places of its metro (CBSA), pooled.
  B  city against similar cities elsewhere (the 2026-11-02 Test 1B design): its fake-reform estimates, as already run.
Noise from fake reforms in places WITHOUT a reform (no reform city's outcome is read for A):
  A  every principal city (largest permit place of its CBSA, 2010 homes >= 50,000) that is not a reform or inventory
     city and whose state passed no statewide law by the window's end, with each training place's own before and after
     years. Its city-minus-rest estimate is noise. SD over those cities = one place's noise.
  B  the Test 1B fake reforms (did_place fakes) for the same windows.
Size match (audit 2026-12-04, as Test 1's rule): design A placebo cities have 1/2 to 2 times the place's 2010 homes
(counts reported; widened by 1.5 until at least 3 cities, as Test 1 did); the version with all principal cities is shown as a check.
Smallest detectable effect: Z x SD with Z = 2.486 (80% power at a 10% two-sided test, the 90% detectable size used
elsewhere in the TOD work). Pooled noise (equal-weight mean of the places): 10,000 fake sets, seed SEED; each set takes
one placebo estimate per place window, no city twice in a set; the SD of the set means. The formula
sqrt(sum SD^2) / n (places independent) is reported beside it as a check.
Measured gain: the station-area extra homes within 1/4 mile per 1,000 existing city homes a year (Test 1A,
reference/tod_causal_citywide_11.csv), pooled the same way.
Reading rule (fixed in the plan): pooled smallest detectable effect more than 2 x the pooled gain: "the whole-city data
can't answer this", stop, S4 is not run. The factor 2 is a convention.
Places: the 9 places with a single reform date (New York and Philadelphia have stacked rezonings and no single window,
as in Test 1B). Limit: only permit places with a 2010 Census place match count; unincorporated county areas are not in
the "rest of metro".

    OMP_NUM_THREADS=1 uv run --all-extras python scripts/run_tod_shift_s3_power.py  -> reference/tod_shift_s3_power.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from missing_middleware.paths import REFERENCE  # noqa: E402
from missing_middleware.tod import control_cities as cc  # noqa: E402

Z = 2.486           # 1.645 + 0.841: 80% power, 10% two-sided (the 90% detectable size)
SEED, SETS = 20261204, 10_000
RULE_FACTOR = 2.0   # convention, fixed in the plan
MIN_HU = 50_000
CASE = {"Austin 2009": "austin_2009", "Charlotte 2019": "charlotte_2019", "Chicago 2015": "chicago_2015",
        "Denver 2018": "denver_2018", "Portland 2020": "portland_2020", "Seattle Mount Baker 2014": "seattle_mount_baker_2014",
        "Seattle Othello 2012": "seattle_othello_2012", "Salt Lake City 2010": "slc_2010", "Saint Paul 2011": "stpaul_2011"}


def city_minus_rest(panel: pd.DataFrame, pl: pd.DataFrame, geoid: str, before, after) -> float:
    """(city after - before) - (rest of its CBSA after - before), new homes per 1,000 2010 homes a year. Rest of metro =
    the other linked permit places of the CBSA with a value in every window year (units summed / homes summed)."""
    st = pl.set_index("geoid")
    cbsa = st.loc[geoid, "cbsa"]
    yrs = cc.years(before) + cc.years(after)
    W = panel.pivot(index="geoid", columns="year", values="units").reindex(columns=yrs)
    full = W.notna().all(axis=1)
    if not full.get(geoid, False):
        return np.nan
    rest = [g for g in st.index[(st.cbsa == cbsa)] if g != geoid and full.get(g, False)]
    if not rest:
        return np.nan

    def change(units: pd.DataFrame, homes: float) -> float:
        r = units.sum(axis=0) / homes * 1000
        return float(r[cc.years(after)].mean() - r[cc.years(before)].mean())

    return change(W.loc[[geoid]], st.loc[geoid, "office_hu10"]) - change(W.loc[rest], st.loc[rest, "office_hu10"].sum())


def principal_cities(pl: pd.DataFrame, exclude: set[str], last_year: int, hu_band=None) -> list[str]:
    p = pl[pl.cbsa.notna() & ~pl.cbsa.isin(["", "99999"])]
    top = p.sort_values("hu10", ascending=False).drop_duplicates("cbsa")
    top = top[(top.hu10 >= MIN_HU) & ~top.geoid.isin(exclude)]
    top = top[~top.state.map(lambda s: cc.STATE_LAW_YEAR.get(s, 9999) <= last_year)]
    if hu_band is not None:
        top = top[top.hu10.between(*hu_band)]
    return list(top.geoid)


def pooled_mde(sds) -> float:
    """Check formula: places independent, equal-weight mean."""
    sds = np.asarray([s for s in sds if np.isfinite(s)])
    return Z * float(np.sqrt((sds ** 2).sum())) / len(sds)


def fake_set_sd(fakes: list[pd.Series], sets: int = SETS, seed: int = SEED) -> float:
    """SD of the mean over places of one placebo per place (no city twice in a set); fakes[i] is indexed by city."""
    rng = np.random.default_rng(seed)
    means = []
    for _ in range(sets):
        used, vals = set(), []
        for f in fakes:
            ids = [c for c in f.index if c not in used]
            if not ids:
                raise ValueError("a placebo pool ran out of cities not yet used in the set")
            c = ids[rng.integers(len(ids))]
            used.add(c)
            vals.append(f[c])
        means.append(np.mean(vals))
    return float(np.std(means, ddof=1))


def main() -> None:
    import run_tod_causal_citywide as T
    bps, panel, pl, inv = T.bps_tables()
    C = pd.read_csv(REFERENCE / "tod_causal_citywide_11.csv")
    gain = C[(C.measure == "1A lot tables") & (C.scope == "0-1/4 mile only")].set_index("place").per_1000_per_year
    exclude = {T.CITY[p][0] for p in T.CITY} | {r.geoid for r in cc.REFORMS} | inv
    rows, fakes = [], {"A": [], "A_all": [], "B": []}
    for place, case in CASE.items():
        c = T.cfg(case)
        eff = c["before"][1] + 1
        before, after = (eff - 5, eff - 1), (c["after"][0], min(c["after"][1], 2025))
        hu = float(pl.set_index("geoid").loc[T.CITY[place][0], "hu10"])
        est = lambda ids: pd.Series({g: city_minus_rest(panel, pl, g, before, after) for g in ids}).dropna()  # noqa: E731
        lo, hi = hu / 2, hu * 2       # Test 1's rule: widen the band by 1.5 until at least 3 placebo cities
        while len(principal_cities(pl, exclude, after[1], (lo, hi))) < 3:
            lo, hi = lo / 1.5, hi * 1.5
        fa = est(principal_cities(pl, exclude, after[1], (lo, hi)))
        fall = est(principal_cities(pl, exclude, after[1]))
        d = T.did_place(place, case, None, panel, pl, inv)["main"]
        fb = pd.Series(d["fakes"], index=d["fake_ids"]).dropna()
        for k, f in (("A", fa), ("A_all", fall), ("B", fb)):
            fakes[k].append(f)
        rows.append({"place": place, "before": f"{before[0]}-{before[1]}", "after": f"{after[0]}-{after[1]}",
                     "city_hu10": hu, "gain_per_1000_per_year": float(gain[place]),
                     "A_size_band": f"x{lo / hu:.2f}-x{hi / hu:.2f}", "A_placebo_cities": len(fa), "A_sd": float(fa.std(ddof=1)), "A_mde": Z * float(fa.std(ddof=1)),
                     "A_all_placebo_cities": len(fall), "A_all_sd": float(fall.std(ddof=1)),
                     "A_all_mde": Z * float(fall.std(ddof=1)),
                     "B_placebos": len(fb), "B_sd": float(fb.std(ddof=1)), "B_mde": Z * float(fb.std(ddof=1))})
    R = pd.DataFrame(rows)
    g = float(R.gain_per_1000_per_year.mean())
    for d, lab in (("A", "A city vs rest of metro, size-matched"), ("A_all", "A city vs rest of metro, all principal cities (check)"),
                   ("B", "B city vs similar cities (Test 1B fakes)")):
        sd = fake_set_sd(fakes[d])
        m = Z * sd
        rows.append({"place": f"POOLED {lab} ({len(R)} places)", "gain_per_1000_per_year": g,
                     f"{d}_sd": sd, f"{d}_mde": m, "mde_formula_check": pooled_mde(R[f"{d}_sd"]),
                     "mde_over_gain": m / g,
                     "reading": "can't answer: stop" if m > RULE_FACTOR * g else "can see effects this size"})
    out = pd.DataFrame(rows)
    out.to_csv(REFERENCE / "tod_shift_s3_power.csv", index=False)
    pd.set_option("display.width", 250)
    print(out.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
