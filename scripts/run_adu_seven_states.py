"""ADU rerun with the 7 law states only, no Wisconsin permits and no Wisconsin rules (docs/adu/SEVEN_STATES_RERUN_PLAN.md,
locked before running; owner decisions 2026-12-14).

Fits: adopted; the 5 city series dropped (Seattle, Portland, Austin, Denver, Minneapolis); the same with the vacant-lot
share off. Wisconsin side: adopted, or version N (x = 0 everywhere, Madison floor off, ramp recomputed with x-bar = 0).
Range: hold-out of each of the 6 statewide states, t(5 df) x RMS log miss, as the adopted A3 range.

The adopted files are read, never written (level files go to a temporary folder, as run_adu_vermont_options.py does).
Outputs: reference/adu_seven_states.csv, reference/adu_seven_states_by_state.csv
Run: uv run python scripts/run_adu_seven_states.py
"""
from __future__ import annotations

import math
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
from missing_middleware.model import engine as e  # noqa: E402
from missing_middleware.paths import REFERENCE  # noqa: E402

OPT, CFG = vto.OPT, vto.CFG_A
STATES = pr.STATEWIDE_STATES
CITIES = tuple(pr.CITY_CODING)
NAMES = {"WA": "Washington", "OR": "Oregon", "RI": "Rhode Island", "MA": "Massachusetts", "ME": "Maine", "UT": "Utah"}


def fit(ctx, cities: bool, vacant: bool = True):
    p = rv.build(ctx["d"], ctx["pan"], vacant=vacant, cities=cities)
    if not cities:
        p = pr.subset(p, ~p.rows["series"].isin(CITIES).to_numpy())
        left = set(p.rows["series"]) & set(CITIES)
        if left:
            raise SystemExit(f"city series still in the fit: {left}")
    return p


def engine(ctx, ref_dir, p, version_n: bool):
    """The adopted engine step on fit p (as run_adu_vermont_options.engine_option), optionally with version N."""
    d, wi = ctx["d"], ctx["wi"]
    r, _, f, Y = rv.wi_results(p, CFG, d, ctx["G"], rv.FLOOR_NEW, ctx["pan"], set(), sens=False)
    lv = rv.level_frame(OPT, CFG, wi, Y, r["factor80"], p)
    lawc = f.beta[f.within_names.index("law")]
    pd.DataFrame([dict(option=OPT, config=CFG, cluster=c, level_with_law_k4=float(np.exp(a + lawc)))
                  for c, a in f.alpha.items()]).to_csv(ref_dir / "pooled_revision_stage2_levels.csv", index=False)
    lv.to_csv(ref_dir / "pooled_revision_wi_y_by_area.csv", index=False)
    pd.DataFrame([{**r, "option": OPT, "config": CFG}]).to_csv(ref_dir / "pooled_revision_wi.csv", index=False)
    vto.ref_points(p, ctx["pan"]).to_csv(ref_dir / "pooled_revision_reference_points.csv", index=False)
    areas = ctx["areas"].copy()
    if version_n:
        areas[["x_rate", "x_low", "x_high"]] = 0.0
    over = {}
    for pth, fac in (("lower", ram.bottom_states_factor(OPT, CFG)), ("central", 1.0), ("upper", float(r["factor80"]))):
        over[pth] = {"ramp": ram.pooled_ramp(OPT, CFG, fac, areas)}
        if version_n:
            over[pth]["floor_rate"] = 0.0
    out = e.run(areas, ram.load_scenario(**over), ctx["growth"], ram.load_area_levels(OPT, CFG), ctx["apaths"])
    bad = e.check_invariants(out)
    if bad:
        raise SystemExit(f"engine invariant failures: {bad}")
    t = e.five_year_totals(out).set_index("path")
    return {pth: float(t.loc[pth, "additional_units"]) for pth in ("lower", "central", "upper")} | {
        "baseline": float(t["baseline_units"].iloc[0]), "ramp_central": "|".join(f"{v:.4f}" for v in over["central"]["ramp"])}


def holdout(p):
    la = vto.loso(p, CFG, STATES)
    err = np.log(la["pred_rate"].astype(float) / la["obs_rate"].astype(float))
    rms = math.sqrt(float((err ** 2).mean()))
    t = float(stats.t.ppf(0.95, len(err) - 1))
    own = {}
    for s in err.index:
        o = err.drop(s)
        h = float(stats.t.ppf(0.95, len(o) - 1)) * math.sqrt(float((o ** 2).mean()))
        own[s] = (h, abs(float(err[s])) <= h)
    return la, err, rms, t, own


def main():
    ctx = vto.context()
    adopted = pd.read_csv(REFERENCE / "adu_model_statewide.csv").set_index("path")["additional_units"]
    rows, st_rows = [], []
    cases = [  # name, cities in fit, vacant-lot share, version N
        ("adopted", True, True, False),
        ("step 2 only: version N on the adopted fit", True, True, True),
        ("step 1 only: cities dropped, Wisconsin side as adopted", False, True, False),
        ("main: 7 states only + version N", False, True, True),
        ("sensitivity: main with no vacant-lot share", False, False, True),
    ]
    fits = {}
    with vto.temp_reference() as ref_dir:
        for name, cities, vacant, vn in cases:
            key = (cities, vacant)
            if key not in fits:
                p = fit(ctx, cities, vacant)
                fits[key] = (p, *holdout(p))
            p, la, err, rms, t, own = fits[key]
            res = engine(ctx, ref_dir, p, vn)
            c = res["central"]
            rows.append(dict(case=name, cities_in_fit=cities, vacant_lot_share=vacant, version_n=vn,
                             n_fit_rows=len(p.rows), typical_5yr=c, range_low=c * math.exp(-t * rms),
                             range_high=c * math.exp(t * rms), rms_log_miss=rms, t_multiplier=t,
                             inside=sum(v[1] for v in own.values()), n_states=len(own),
                             like_or_ri_lower=res["lower"], upper_path=res["upper"],
                             current_law_baseline_5yr=res["baseline"], ramp_central=res["ramp_central"]))
            print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in rows[-1].items()})
            if name.startswith("main"):
                for s in err.index:
                    st_rows.append(dict(state=NAMES.get(s, s), obs_rate=float(la.loc[s, "obs_rate"]),
                                        pred_rate=float(la.loc[s, "pred_rate"]), log_miss=float(err[s]),
                                        wi_if_missed_like_this=c * math.exp(-float(err[s])),
                                        own_low=c * math.exp(-own[s][0]), own_high=c * math.exp(own[s][0]),
                                        inside=own[s][1]))
    res = pd.DataFrame(rows)
    a = res.iloc[0]
    if abs(a.typical_5yr - adopted["central"]) > 0.5:
        raise SystemExit(f"adopted case {a.typical_5yr:.1f} != adu_model_statewide.csv {adopted['central']:.1f}")
    a3 = pd.read_csv(REFERENCE / "adu_causal_a3_range.csv").iloc[0]
    if abs(a.rms_log_miss - float(a3.rms)) > 5e-4:
        raise SystemExit(f"adopted hold-out RMS {a.rms_log_miss:.4f} != A3 {float(a3.rms):.4f}")
    main_row = res[res.case.str.startswith("main")].iloc[0]
    base = float(a.current_law_baseline_5yr)
    lo_f, hi_f = main_row.range_low / main_row.typical_5yr, main_row.range_high / main_row.typical_5yr
    m = main_row.typical_5yr - base
    res = pd.concat([res, pd.DataFrame([dict(case="sensitivity: main minus today's ADUs (adopted current-law baseline)",
                                             cities_in_fit=False, vacant_lot_share=True, version_n=True,
                                             typical_5yr=m, range_low=m * lo_f, range_high=m * hi_f,
                                             rms_log_miss=main_row.rms_log_miss, current_law_baseline_5yr=base)])],
                    ignore_index=True)
    res["overlap_with_all_housing_baseline_approx"] = np.where(res.case.str.startswith("main"), 0.42 * base, np.nan)
    res.round(4).to_csv(REFERENCE / "adu_seven_states.csv", index=False)
    pd.DataFrame(st_rows).round(4).to_csv(REFERENCE / "adu_seven_states_by_state.csv", index=False)
    pd.set_option("display.width", 250)
    print(res[["case", "typical_5yr", "range_low", "range_high", "rms_log_miss", "inside"]].round(3).to_string(index=False))
    print(pd.DataFrame(st_rows).round(3).to_string(index=False))


if __name__ == "__main__":
    main()
