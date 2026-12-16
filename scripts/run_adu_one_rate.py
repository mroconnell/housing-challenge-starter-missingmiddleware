"""ADU sensitivity "one rate for every place (no place facts)": the adopted fit with no within-state place terms (no
median home value, no median household income, no number of single-family homes; law and law-year terms only), run
through the adopted engine step (7 law states, no Wisconsin permit data, no vacant-lot share, reporting-share scale-up,
Washington from local compliance, pooled ramp per path, lower = Rhode Island and Oregon mean).

Home value is also dropped from the allocation fit, so every place gets the same rate (keeping the adopted value-only
allocation gives the same statewide totals: allocation only spreads the statewide rate across places).
Hold-out: each of the 6 non-California statewide states hidden in turn, root mean square log miss (as A3).

The adopted files are read, never written (level files go to a temporary folder, as run_adu_vermont_options.py does).
Output: reference/adu_one_rate.csv
Run: uv run python scripts/run_adu_one_rate.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import run_adu_seven_states as s7  # noqa: E402
import run_adu_vermont_options as vto  # noqa: E402
import run_pooled_regression as rp  # noqa: E402
import run_pooled_revision as rv  # noqa: E402
from missing_middleware.comparison import pooled_regression as pr  # noqa: E402
from missing_middleware.paths import REFERENCE  # noqa: E402

CFG = vto.CFG_A


def run_case(ctx, ref_dir, w, w_alloc):
    """Engine totals and hold-out miss with within terms w (statewide rate) and w_alloc (spread across places)."""
    orig = rv.tspec, rv.W_ALLOC
    rv.W_ALLOC = w_alloc
    rv.tspec = lambda n, ww=None: pr.TSpec(n, w if ww is None else ww, rv.CONFIGS[n][0], stage2_clusters=rv.CONFIGS[n][1])
    try:
        p = rv.build(ctx["d"], ctx["pan"])
        res = s7.engine(ctx, ref_dir, p, version_n=True)
        la, err, rms, t, own = s7.holdout(p)
    finally:
        rv.tspec, rv.W_ALLOC = orig
    return res, rms, t, sum(v[1] for v in own.values()), len(own), err


def main():
    ctx = vto.context()
    adopted = pd.read_csv(REFERENCE / "adu_model_statewide.csv").set_index("path")["additional_units"]
    a3 = pd.read_csv(REFERENCE / "adu_causal_a3_range.csv").set_index("version")
    a3 = a3[a3.index.str.fullmatch(r"t \d+ df x RMS")].iloc[0]
    none = rp.K
    cases = [("adopted (value, income, homes)", rv.W, rv.W_ALLOC),
             ("one rate for every place (no place facts)", none, none)]
    rows = []
    with vto.temp_reference() as ref_dir:
        for name, w, wa in cases:
            res, rms, t, inside, n, err = run_case(ctx, ref_dir, w, wa)
            rows.append(dict(case=name, within_terms="|".join(w), allocation_terms="|".join(wa),
                             lower_additional_5yr=res["lower"], central_additional_5yr=res["central"],
                             upper_additional_5yr=res["upper"], holdout_rms_log_miss=rms, t_multiplier=t,
                             holdout_inside=inside, holdout_states=n,
                             **{f"log_miss_{s}": float(err[s]) for s in err.index}))
            print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in rows[-1].items()}, flush=True)
    res = pd.DataFrame(rows)
    ad = res.iloc[0]
    for pth in ("lower", "central", "upper"):
        if abs(ad[f"{pth}_additional_5yr"] - float(adopted[pth])) > 0.5:
            raise SystemExit(f"adopted {pth} {ad[f'{pth}_additional_5yr']:.1f} != adu_model_statewide.csv {adopted[pth]:.1f}")
    if abs(ad.holdout_rms_log_miss - float(a3.rms)) > 5e-4:
        raise SystemExit(f"adopted hold-out RMS {ad.holdout_rms_log_miss:.4f} != A3 {float(a3.rms):.4f}")
    res["difference_central"] = res.central_additional_5yr - ad.central_additional_5yr
    res.round(4).to_csv(REFERENCE / "adu_one_rate.csv", index=False)
    print(res[["case", "lower_additional_5yr", "central_additional_5yr", "upper_additional_5yr",
               "holdout_rms_log_miss"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
