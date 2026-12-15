"""California held out of the ADU fit (post hoc side check), on the current main fit and with the 5 city series back in.

The main fit has been states only since 2026-12-14 (owner decision; docs/adu/SEVEN_STATES_RERUN_RESULTS.md). California is
predicted from the other states, and the result is set against California's observed post-law rate. Unit: ADU permits
per 1,000 single-family homes per year. A check, not used by the tool.

Run: uv run python scripts/check_adu_california_holdout.py
Output: reference/adu_causal_a3_california_holdout_states_only.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import run_adu_seven_states as s7  # noqa: E402
import run_adu_vermont_options as vto  # noqa: E402
import run_pooled_revision as rv  # noqa: E402
from missing_middleware.comparison import pooled_regression as pr  # noqa: E402
from missing_middleware.paths import REFERENCE  # noqa: E402


def main():
    ctx = vto.context()
    out = []
    for name, cities in (("main: 7 states only", False), ("sensitivity: 5 city series back in", True)):
        lo = pr.loso_ts(s7.fit(ctx, cities, True), rv.tspec(s7.CFG), clusters=["CA"])
        out.append(lo.assign(fit=name))
    res = pd.concat(out, ignore_index=True)
    res = res[["fit"] + [c for c in res.columns if c != "fit"]]
    res.to_csv(REFERENCE / "adu_causal_a3_california_holdout_states_only.csv", index=False, float_format="%.4f")
    print(res.to_string())


if __name__ == "__main__":
    main()
