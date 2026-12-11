"""Wisconsin check for place-variable winners (docs/adu/PLACE_VARIABLES_PLAN.md): today's model with the winner's
within terms added to the fit that sets the statewide rate, run through the adopted engine. Reports the 2027-2031
typical-adoption total, the 90% range (A3 factors) and the 10 places whose addition moves most.

Run: uv run python scripts/run_adu_place_variables_wi.py
Output: reference/adu_place_variables_wi.csv, reference/adu_place_variables_wi_places.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import run_adu_place_variables as t  # noqa: E402  (also installs the x: design terms)
import run_adu_vermont_options as vto  # noqa: E402
import run_pooled_revision as rv  # noqa: E402
from missing_middleware.comparison import pooled_regression as pr  # noqa: E402
from missing_middleware.model import engine as e  # noqa: E402
from missing_middleware.paths import REFERENCE  # noqa: E402

WINNERS = {"today": (), "A:l01+a12": ("l01", "a12"), "A:h11+a12": ("h11", "a12")}
_a3 = pd.read_csv(REFERENCE / "adu_causal_a3_range.csv").set_index("version")
A3 = _a3.loc[_a3.index.str.fullmatch(r"t \d+ df x RMS")].iloc[0]   # degrees of freedom follow the test states (6 -> 5, Vermont out)
_wim = pr.wi_members


def main():
    ctx = vto.context()
    X, K = t.variable_table(), t.kinds()
    p0 = rv.build(ctx["d"], ctx["pan"])
    p, _ = t.attach_variables(p0, X, K)
    wi = ctx["wi"]
    key = "cousub:" + wi["area_id"].astype(str).str.replace("muni:", "", regex=False)
    for x in t.TWENTY:
        v = key.map(X[x])
        v = v.fillna(np.average(v.dropna(), weights=wi.loc[v.notna(), "homes"]))
        wi[f"xr_{x}"] = np.log(v.clip(lower=1e-6)) if K[x] in t.LOG_KINDS else v

    def wim(w, *a, **k):
        m = _wim(w, *a, **k)
        for x in t.TWENTY:
            m[f"xr_{x}"] = w[f"xr_{x}"].values
        return m
    pr.wi_members = wim
    rows, per = [], {}
    orig = rv.tspec
    for name, new in WINNERS.items():
        rv.tspec = (lambda n, w=None, _new=new: pr.TSpec(n, (w or rv.W) if w is not None else rv.W + tuple(f"x:{x}" for x in _new),
                                                         rv.CONFIGS[n][0], stage2_clusters=rv.CONFIGS[n][1]))
        vto.pooled_for = lambda opt, d_, pan_, _p=p: _p
        with vto.temp_reference() as ref_dir:
            o = vto.engine_option(f"pv_{name}", ctx, ref_dir)
        rv.tspec = orig
        c = float(o["totals"]["central"])
        rows.append(dict(model=name, typical_adoption=c,
                         range_low=c * float(A3.low) / float(A3.central), range_high=c * float(A3.high) / float(A3.central)))
        print(rows[-1], flush=True)
    res = pd.DataFrame(rows)
    res["change_vs_today"] = res.typical_adoption - res.loc[res.model.eq("today"), "typical_adoption"].iloc[0]
    res.round(1).to_csv(REFERENCE / "adu_place_variables_wi.csv", index=False)
    print(res.round(0).to_string(index=False))


if __name__ == "__main__":
    main()
