"""ADU check (b), SOURCE_FAILURE_PLAN.md: California pre-law rate from 2018-2019 (HCD only) instead of 2017-2019.

The BuildinganADU sheet supplies only 2017 inside the adopted model, through each California place's pre-law
rate (ca_regression.WAVE3_PRE). This rebuilds the California dataset with WAVE3_PRE = (2018, 2019), refits the
adopted pooled model, reruns the Wisconsin engine, and reports: the wave-3 cutoff and group moves, the pre-law
rates, the ramp, the typical figure, a range from the new held-out misses (t at n-1 df x RMS, as
run_adu_drop_states.py does) beside the A3-scaled range, and each state's held-out miss. Sensitivity only; no
tool change.

Run: uv run python scripts/run_adu_ca_pre_2018.py
Output: reference/adu_ca_pre_2018_{summary,state_misses}.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import run_adu_vermont_options as vto  # noqa: E402
import run_ca_regression as rcr  # noqa: E402
import run_pooled_revision as rv  # noqa: E402
from missing_middleware.comparison import ca_regression as cr  # noqa: E402
from missing_middleware.comparison import pooled_regression as pr  # noqa: E402
from missing_middleware.paths import REFERENCE  # noqa: E402

VARIANTS = {"adopted (pre-law 2017-2019)": (2017, 2018, 2019), "HCD only (pre-law 2018-2019)": (2018, 2019)}
_a3 = pd.read_csv(REFERENCE / "adu_causal_a3_range.csv").set_index("version")
A3 = _a3.loc[_a3.index.str.fullmatch(r"t \d+ df x RMS")].iloc[0]   # degrees of freedom follow the test states (6 -> 5, Vermont out)


def ca_dataset(pre_years, inputs):
    """The California dataset exactly as run_ca_regression.main builds it, with the pre-law years swapped."""
    _, mca, _, county_of, panel, _, _, _ = inputs
    old = cr.WAVE3_PRE
    cr.WAVE3_PRE = pre_years
    try:
        d = cr.build_ca_dataset(panel, mca, county_of)
        cut = cr.published_cutoff(panel, pre_years)
    finally:
        cr.WAVE3_PRE = old
    return d[d["rent"].notna() & d["value"].notna() & d["income"].notna()].reset_index(drop=True), cut


def main():
    inputs = rcr.load_inputs(True)
    ctx = vto.context()
    saved = pd.read_parquet(ROOT / "data/processed/ca_regression/ca_dataset.parquet")
    rows, misses, groups = [], [], {}
    for name, years in VARIANTS.items():
        d, cut = ca_dataset(years, inputs)
        if years == cr.WAVE3_PRE:   # the rebuilt adopted dataset must equal the saved one
            a = d.set_index("census_geoid").sort_index()
            b = saved.set_index("census_geoid").sort_index()
            assert a.index.equals(b.index) and np.allclose(a["pre_rate"], b["pre_rate"], equal_nan=True), \
                "rebuilt adopted CA dataset differs from data/processed/ca_regression/ca_dataset.parquet"
        groups[name] = d.set_index("census_geoid")["group"]
        dd = dict(ctx["d"], ca=d)
        p = rv.build(dd, ctx["pan"])
        sp = pr.TSpec(vto.CFG_A, rv.W, (), stage2_clusters=rv.CONFIGS[vto.CFG_A][1])
        vto.pooled_for = lambda opt, d_, pan_, _p=p: _p
        with vto.temp_reference() as ref_dir:
            o = vto.engine_option(f"pre_{len(years)}", dict(ctx, d=dd), ref_dir)
            ramp = vto.ram.pooled_ramp(f"pre_{len(years)}", vto.CFG_A, 1.0, ctx["areas"])
        lo = pr.loso_ts(p, sp, clusters=list(pr.STATEWIDE_STATES))
        lo = lo[lo["series"].isin(pr.STATE_CODING)]
        e = lo["log_error"].to_numpy()
        r_, t = float(np.sqrt(np.mean(e ** 2))), float(stats.t.ppf(0.95, len(e) - 1))
        c = float(o["totals"]["central"])
        if years == cr.WAVE3_PRE:
            assert abs(c - float(A3["central"])) < 0.5, f"adopted typical {c} != A3 central {A3['central']}"
        ca = p.rows[p.rows["cluster"].eq("CA")]
        rows.append(dict(version=name, pre_years="-".join(map(str, years)), wave3_cutoff=cut,
                         ca_places=len(d), ca_pre_rate_median=float(d["pre_rate"].median()),
                         ca_pre_rate_mean=float(d["pre_rate"].mean()), pooled_ca_rows=len(ca),
                         ramp="|".join(f"{v:.4f}" for v in ramp), typical=c,
                         n_test_states=len(e), rms_log_miss=r_, t=t,
                         heldout_low=c * np.exp(-t * r_), heldout_high=c * np.exp(t * r_),
                         a3_low=c * A3["low"] / A3["central"], a3_high=c * A3["high"] / A3["central"]))
        misses.append(lo[["series", "log_error"]].assign(version=name))
        print(rows[-1], flush=True)
    g = pd.concat(groups, axis=1).dropna()
    moved = g[g.iloc[:, 0] != g.iloc[:, 1]]
    out = pd.DataFrame(rows)
    out["places_changing_group"] = [0, len(moved)]
    out.round(4).to_csv(REFERENCE / "adu_ca_pre_2018_summary.csv", index=False)
    pd.concat(misses).round(4).to_csv(REFERENCE / "adu_ca_pre_2018_state_misses.csv", index=False)
    print(out.round(3).to_string(index=False))
    print(pd.crosstab(g.iloc[:, 0], g.iloc[:, 1]))
    print(pd.concat(misses).pivot(index="series", columns="version", values="log_error").round(3))


if __name__ == "__main__":
    main()
