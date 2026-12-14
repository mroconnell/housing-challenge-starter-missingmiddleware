"""Middle housing hold-out prediction check (docs/middle/HOLDOUT_CHECK.md; post hoc, check only).

Predict each law state's Test 1 effect (M2, reported only, main) from the mean of the other three; report each miss
and the RMS miss in rate units, tool units (extra 2-4 unit homes in Wisconsin over Years 1-5) and log ratio.
Run: uv run python scripts/middle_holdout_check.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "reference"
WI_SF_HOMES = 1_839_569
YEAR1_SHARE = -0.2136  # measured first-year share (run_middle_wisconsin.py ramp)


def main() -> None:
    s = pd.read_csv(REF / "middle_test1_states.csv")
    s = s[(s["mode"] == "real") & (s["measure"] == "M2") & s["data"].str.startswith("reported") & (s["version"] == "main")]
    s = s.set_index("state")[["diff", "log_ratio"]]
    assert len(s) == 4, s
    tool = WI_SF_HOMES / 1000 * (4 + YEAR1_SHARE)
    rows = []
    for st in s.index:
        rest = s.drop(st)
        pred_d, pred_l = rest["diff"].mean(), rest["log_ratio"].mean()
        rows.append(dict(state=st, actual_rate=s.at[st, "diff"], predicted_rate=pred_d, miss_rate=s.at[st, "diff"] - pred_d,
                         actual_tool=s.at[st, "diff"] * tool, predicted_tool=pred_d * tool,
                         miss_tool=(s.at[st, "diff"] - pred_d) * tool,
                         actual_log=s.at[st, "log_ratio"], predicted_log=pred_l, miss_log=s.at[st, "log_ratio"] - pred_l))
    out = pd.DataFrame(rows)
    rms = {c: float(np.sqrt((out[c] ** 2).mean())) for c in ("miss_rate", "miss_tool", "miss_log")}
    out = pd.concat([out, pd.DataFrame([dict(state="RMS miss (small sample, 4 states)", **rms)])], ignore_index=True)
    out.round(4).to_csv(REF / "middle_holdout_check.csv", index=False)
    print(out.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
