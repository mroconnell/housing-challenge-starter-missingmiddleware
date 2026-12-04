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
Smallest detectable effect (80% power, 5% two-sided): 2.80 x SD per place; pooled over the places as an equal-weight
mean, 2.80 x sqrt(sum SD^2) / n (places treated as independent).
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

Z = 2.80            # 1.96 + 0.84: 80% power, 5% two-sided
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


def principal_cities(pl: pd.DataFrame, exclude: set[str], last_year: int) -> list[str]:
    p = pl[pl.cbsa.notna() & ~pl.cbsa.isin(["", "99999"])]
    top = p.sort_values("hu10", ascending=False).drop_duplicates("cbsa")
    top = top[(top.hu10 >= MIN_HU) & ~top.geoid.isin(exclude)]
    top = top[~top.state.map(lambda s: cc.STATE_LAW_YEAR.get(s, 9999) <= last_year)]
    return list(top.geoid)


def pooled_mde(sds) -> float:
    sds = np.asarray([s for s in sds if np.isfinite(s)])
    return Z * float(np.sqrt((sds ** 2).sum())) / len(sds)


def main() -> None:
    import run_tod_causal_citywide as T
    bps, panel, pl, inv = T.bps_tables()
    C = pd.read_csv(REFERENCE / "tod_causal_citywide_11.csv")
    gain = C[(C.measure == "1A lot tables") & (C.scope == "0-1/4 mile only")].set_index("place").per_1000_per_year
    exclude = {T.CITY[p][0] for p in T.CITY} | {r.geoid for r in cc.REFORMS} | inv
    rows = []
    for place, case in CASE.items():
        c = T.cfg(case)
        eff = c["before"][1] + 1
        before, after = (eff - 5, eff - 1), (c["after"][0], min(c["after"][1], 2025))
        fakes_a = np.array([city_minus_rest(panel, pl, g, before, after) for g in principal_cities(pl, exclude, after[1])])
        fakes_a = fakes_a[np.isfinite(fakes_a)]
        b = T.did_place(place, case, None, panel, pl, inv)["main"]["fakes"]
        rows.append({"place": place, "before": f"{before[0]}-{before[1]}", "after": f"{after[0]}-{after[1]}",
                     "gain_per_1000_per_year": float(gain[place]),
                     "A_placebo_cities": len(fakes_a), "A_sd": float(np.std(fakes_a, ddof=1)),
                     "A_mde": Z * float(np.std(fakes_a, ddof=1)),
                     "B_placebos": len(b), "B_sd": float(np.std(b, ddof=1)), "B_mde": Z * float(np.std(b, ddof=1))})
    R = pd.DataFrame(rows)
    g = float(R.gain_per_1000_per_year.mean())
    for d in ("A", "B"):
        m = pooled_mde(R[f"{d}_sd"])
        verdict = "can't answer: stop" if m > RULE_FACTOR * g else "can see effects this size"
        rows.append({"place": f"POOLED design {d} ({len(R)} places)", "gain_per_1000_per_year": g, f"{d}_mde": m,
                     f"{d}_sd": float(np.sqrt((R[f'{d}_sd'] ** 2).sum()) / len(R)), "reading": verdict,
                     "mde_over_gain": m / g})
    out = pd.DataFrame(rows)
    out.to_csv(REFERENCE / "tod_shift_s3_power.csv", index=False)
    pd.set_option("display.width", 220)
    print(out.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
