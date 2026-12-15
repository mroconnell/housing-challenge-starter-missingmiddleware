"""ADU sensitivity: drop statewide-law states whose count sources fail the challenge's data rules (Ryan, 2026-12-02,
item 3). Refits the adopted pooled model without them, reruns the Wisconsin engine, and rebuilds the A3-style range
from the remaining non-California states' held-out misses (t at n-1 degrees of freedom). Side lines that rest on a
dropped state use the states left. Sensitivity only; no tool change.

Run: uv run python scripts/run_adu_drop_states.py
Output: reference/adu_drop_states.csv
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

import run_adu_model as ram  # noqa: E402
import run_adu_vermont_options as vto  # noqa: E402
import run_pooled_revision as rv  # noqa: E402
from missing_middleware.comparison import pooled_regression as pr  # noqa: E402
from missing_middleware.paths import REFERENCE  # noqa: E402

DROPS = {"none (adopted)": (),
         "no scriptable source: Massachusetts, Vermont": ("MA", "VT"),
         "hand-copied or blocked: Maine, Massachusetts, Rhode Island": ("ME", "MA", "RI"),
         "all but CA, WA, OR, UT: Maine, Massachusetts, Rhode Island, Vermont": ("ME", "MA", "RI", "VT"),
         "all but CA, WA, OR, VT: Maine, Massachusetts, Rhode Island, Utah": ("ME", "MA", "RI", "UT"),
         "all but CA, WA, OR: Maine, Massachusetts, Rhode Island, Utah, Vermont": ("ME", "MA", "RI", "UT", "VT"),
         "weaker laws (Mercatus): Rhode Island, Utah, Vermont": ("RI", "UT", "VT"),
         "blocked to scripts (rehost needed): Massachusetts, Rhode Island": ("MA", "RI"),
         "Massachusetts only (rehost terms weak; RI kept)": ("MA",),
         **{f"single source fails: {n}": (ab,) for ab, n in (("WA", "Washington"), ("OR", "Oregon"), ("UT", "Utah"),
                                                              ("ME", "Maine"), ("VT", "Vermont"), ("RI", "Rhode Island"))},
         # Law definition option 2 (by right and no owner-occupancy rule at the coded date; LAW_DATE_SOURCES.md):
         # RI, ME, UT allowed owner occupancy; VT unsettled, so run with and without it. Oregon is already coded from 2020.
         "definition option 2, Vermont kept: Rhode Island, Maine, Utah": ("RI", "ME", "UT"),
         "definition option 2, Vermont out: Rhode Island, Maine, Utah, Vermont": ("RI", "ME", "UT", "VT"),
         # Terms rule (audit's suggested reading, 2026-12-10): Maine MOCA "all rights reserved"; Utah DWS personal/informational use
         "terms rule: Maine, Utah": ("ME", "UT"),
         "terms rule: Maine, Utah, Massachusetts (rehost basis not cited)": ("ME", "UT", "MA"),
         # Browser reads 2026-12-10: RI passes; VT (CCRPC, "(c) Copyright", no licence) fails; MA mixed
         "terms rule: Maine, Utah, Vermont": ("ME", "UT", "VT"),
         "terms rule: Maine, Utah, Vermont, Massachusetts": ("ME", "UT", "VT", "MA")}
_bsf = ram.bottom_states_factor
_refl = ram.reference_lines


def _safe_ref(by_year, homes):
    """The median-path side line needs 4 states a year; with states dropped it may not exist (not reported here)."""
    try:
        return _refl(by_year, homes)
    except TypeError:
        return pd.DataFrame([dict(line_id="8_state_median", additional_5yr=np.nan)]), None


ram.reference_lines = _safe_ref


def main():
    ctx = vto.context()
    p_all = rv.build(ctx["d"], ctx["pan"])
    rows, misses = [], []
    for name, drop in DROPS.items():
        p = pr.subset(p_all, ~p_all.rows["cluster"].isin(drop).to_numpy())
        left = [s for s in pr.STATEWIDE_STATES if s not in drop]
        low_states = [s for s in ("RI", "OR") if s not in drop] or ["OR"]
        ram.bottom_states_factor = lambda opt, cfg, states=None, _s=low_states: _bsf(opt, cfg, states or _s)
        stage2 = tuple(c for c in rv.CONFIGS[vto.CFG_A][1] if c not in drop)
        sp = pr.TSpec(vto.CFG_A, rv.W, (), stage2_clusters=stage2)
        orig = rv.tspec
        rv.tspec = lambda n, w=None, _sp=sp: pr.TSpec(n, w or rv.W, (), stage2_clusters=_sp.stage2_clusters)
        vto.pooled_for = lambda opt, d_, pan_, _p=p: _p
        with vto.temp_reference() as ref_dir:
            o = vto.engine_option(f"drop_{len(drop)}", ctx, ref_dir)
        lo = pr.loso_ts(p, sp, clusters=left)
        los = lo[lo["series"].isin(pr.STATE_CODING)]
        e = los["log_error"].to_numpy()
        misses.extend(dict(dropped=name, series=r.series, log_error=r.log_error) for r in los.itertuples())
        rv.tspec = orig
        ram.bottom_states_factor = _bsf
        r_ = float(np.sqrt(np.mean(e ** 2)))
        t = float(stats.t.ppf(0.95, len(e) - 1))
        c = float(o["totals"]["central"])
        rows.append(dict(dropped=name, states_left=", ".join(["CA"] + left), n_test_states=len(e), rms_log_miss=r_,
                         mean_log_miss=float(np.mean(e)), t=t, typical=c, range_low=c * np.exp(-t * r_), range_high=c * np.exp(t * r_),
                         slow_side_line=float(o["totals"]["lower"]), slow_states="+".join(low_states)))
        print(rows[-1], flush=True)
    pd.DataFrame(rows).round(3).to_csv(REFERENCE / "adu_drop_states.csv", index=False)
    pd.DataFrame(misses).round(4).to_csv(REFERENCE / "adu_drop_states_misses.csv", index=False)
    print(pd.DataFrame(rows).round(0).to_string(index=False))


if __name__ == "__main__":
    main()
