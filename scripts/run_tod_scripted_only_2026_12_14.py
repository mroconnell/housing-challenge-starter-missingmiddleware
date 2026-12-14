"""TOD rerun with script-fetched sources only (docs/tod/SCRIPTED_ONLY_RERUN_PLAN_2026-12-14.md, locked before running).
Research outputs only: nothing the tool reads is written.

Owner rule (2026-12-14): TOD numbers use only script-fetched sources. Changes from the 2026-12-11 counted run:
    - Chicago gets no R1 code list (the Cook County class definitions come from a Lincoln Institute copy, not a script):
      big_lot_check.r1_values("cook") returns None here. R2-R4 unchanged; Chicago stays in the set.
    - reference/tod_zoning_rules_{milwaukee,madison}.csv are never opened (an audit hook stops the run if they are).
Everything else is the 2026-12-11 driver's set 1 code, imported unchanged (scripts/run_tod_study_set_2026_12_11.py).

    uv run --all-extras python scripts/run_tod_scripted_only_2026_12_14.py prep     # cases (pickled) + sanity check
    uv run --all-extras python scripts/run_tod_scripted_only_2026_12_14.py fakes    # shared draw, 10,000 sets, seed 20261207
    uv run --all-extras python scripts/run_tod_scripted_only_2026_12_14.py report   # reference/tod_run_2026-12-14_scripted_*.csv

Pickles go to $TOD_SCRIPTED_RUN_DIR (default data/processed/tod_station_area/run_2026-12-14_scripted, a new folder).
"""
from __future__ import annotations

import sys

_BANNED = ("tod_zoning_rules_milwaukee", "tod_zoning_rules_madison")


def _audit(event, args):
    if event == "open" and args and any(b in str(args[0]) for b in _BANNED):
        raise RuntimeError(f"scripted-only run: banned input opened: {args[0]}")


sys.addaudithook(_audit)

import argparse  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import pickle  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import t as student_t  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from missing_middleware.paths import REFERENCE  # noqa: E402

import run_tod_study_set_2026_12_11 as S  # noqa: E402

F, M, BL = S.F, S.M, S.BL
WORK = Path(os.environ.get("TOD_SCRIPTED_RUN_DIR", M.OUT / "run_2026-12-14_scripted"))
PFX = "tod_run_2026-12-14_scripted_"
FAC = S.FAC
OLD = {"central": 10_230, "range_low": 3_830, "range_high": 16_745, "rms": 12_698, "inside": 7}
_r1_orig = BL.r1_values


def r1_no_cook(place):
    """R1 lists as committed, except Cook County (Chicago): no list, as Charlotte."""
    return None if place == "cook" else _r1_orig(place)


def factor_check() -> float:
    """The tool factor from rule-free land only: Wisconsin 1/4-mile lot acres (wi_lots_station acres_land, via
    tod_station_area_wisconsin_versions.csv) x 5 x the 1/4-mile acre ratio from tod_station_areas.csv `acres`."""
    V = pd.read_csv(REFERENCE / "tod_station_area_wisconsin_versions.csv").set_index("band").loc["0-1/4"]
    sa = pd.read_csv(REFERENCE / "tod_station_areas.csv")
    q = sa[sa.band == "rapid_quarter"]
    scale = q.acres.sum() / q[q.city.isin(["Milwaukee city", "Madison city"])].acres.sum()
    f = float(V.wi_acres) / 100 * 5 * scale
    assert abs(f - FAC) < 0.05, (f, FAC)   # FAC uses the scale rounded to 1.2269
    return f


def load_set1(cook_list: bool) -> dict:
    BL.r1_values = _r1_orig if cook_list else r1_no_cook
    BL._TRAITS.clear()
    S.check_mode("counted")
    try:
        return S.load_cases(S.case_sources(M.AUSTIN_SWAP), merged=False)
    finally:
        BL.r1_values = r1_no_cook
        BL._TRAITS.clear()


def prep() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    base = load_set1(cook_list=True)
    m0 = S.place_effects(base).mean()
    print(f"sanity (Chicago R1 list on): {m0:.4f} per 100 ac = {m0 * FAC:,.0f} homes", flush=True)
    assert abs(m0 - F.SANITY_MEAN) < 5e-5, m0
    new = load_set1(cook_list=False)
    pickle.dump({"set1": new, "set1_cook_on": base}, open(WORK / "prep.pkl", "wb"))
    print(f"new central: {S.place_effects(new).mean():.4f}; prep {time.perf_counter() - t0:.0f}s", flush=True)


def fakes() -> None:
    P = pickle.load(open(WORK / "prep.pkl", "rb"))
    t0 = time.perf_counter()
    assert (F.SETS, F.SEED) == (10_000, 20261207)
    Fr = F.fake_sets(P["set1"], "main", False, independent=False)
    pickle.dump({"F": Fr, "stats": dict(F.STATS), "secs": time.perf_counter() - t0}, open(WORK / "set1_shared_main.pkl", "wb"))
    print(f"fakes done {time.perf_counter() - t0:.0f}s", flush=True)


def holdout(rp: pd.Series, Fr: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """METHOD_DETAILS_2026-12-14 section 5, set 1: Seattle one place (mean of Mount Baker and Othello; its fakes the
    per-set mean of the two). Predict each place by the plain mean of the others; RMS miss; inside own fake range
    (prediction + own fake p5 .. p95); the locked t-interval and min-max counts beside."""
    sea = list(S.SEA2)
    eff = pd.concat([rp.drop(sea), pd.Series({"Seattle": rp[sea].mean()})])
    fk = {p: Fr[p].dropna().values for p in eff.index if p != "Seattle"}
    fk["Seattle"] = Fr[sea].mean(axis=1).dropna().values
    n = len(eff)
    rows = []
    for p in eff.index:
        oth = eff.drop(p)
        pred = oth.mean()
        lo5, hi95 = np.percentile(fk[p], [5, 95])
        half = student_t.ppf(0.95, n - 2) * oth.std(ddof=1) * np.sqrt(1 + 1 / (n - 1))
        a = eff[p]
        rows.append({"place": S.place_label(p), "actual_per_100_acres_year": a, "predicted_per_100_acres_year": pred,
                     "miss_per_100_acres_year": a - pred, "fake_low_per_100_acres_year": pred + lo5,
                     "fake_high_per_100_acres_year": pred + hi95, "inside_own_fake_range": bool(pred + lo5 <= a <= pred + hi95),
                     "t_low_per_100_acres_year": pred - half, "t_high_per_100_acres_year": pred + half,
                     "inside_t_interval": bool(abs(a - pred) <= half), "inside_others_min_max": bool(oth.min() <= a <= oth.max())})
    H = pd.DataFrame(rows)
    for c in ("actual", "predicted", "miss", "fake_low", "fake_high", "t_low", "t_high"):
        H[f"{c}_wi_homes"] = H[f"{c}_per_100_acres_year"] * FAC
    rms = float(np.sqrt((H.miss_per_100_acres_year ** 2).mean()))
    summ = {"places": n, "mean_of_places_per_100_acres_year": float(eff.mean()), "rms_miss_per_100_acres_year": rms,
            "rms_miss_wi_homes": rms * FAC, "inside_own_fake_range": int(H.inside_own_fake_range.sum()),
            "inside_t_interval": int(H.inside_t_interval.sum()), "inside_others_min_max": int(H.inside_others_min_max.sum())}
    return H, summ


def report() -> None:
    P = pickle.load(open(WORK / "prep.pkl", "rb"))
    J = pickle.load(open(WORK / "set1_shared_main.pkl", "rb"))
    Fr = J["F"]
    fac = factor_check()
    rp, rp0 = S.place_effects(P["set1"]), S.place_effects(P["set1_cook_on"])
    real = rp.mean()
    sm = F.summarise(Fr, "avg_11", real, "all slots (Austin borrowed)", FAC)
    dr = F.detect_rank(Fr, "avg_11", real, "all slots (Austin borrowed)", "shared", FAC)
    lo = S.loo(rp, S.set1_units(rp))
    lo["unit_left_out"] = lo.unit_left_out.map(S.place_label)
    note = "Chicago: no R1 list (scripted-only rule); zoning rule tables not read"
    head = pd.DataFrame([{
        "set": "set1", "slots": len(rp), "central_per_100_acres_year": real, "central_wi_homes": real * FAC,
        "range_low_wi_homes": sm["range_low_wi"], "range_high_wi_homes": sm["range_high_wi"],
        "fake_p5_per_100_acres_year": sm["fake_p5"], "fake_p95_per_100_acres_year": sm["fake_p95"],
        "smallest_detectable_per_100_acres_year": dr["smallest_detectable_per_100_acres_year"],
        "smallest_detectable_wi_homes": dr["smallest_detectable_wi_homes_years_1_5"],
        "fake_sets_at_or_above_real": dr["fake_sets_at_or_above_real"], "real_rank_from_top": dr["real_rank_from_top"],
        "rank_out_of": dr["rank_out_of"], "fake_sets": sm["fake_sets"], "reading": sm["reading"],
        "loo_low_wi_homes": lo.central_wi_homes.min(), "loo_high_wi_homes": lo.central_wi_homes.max(),
        "factor_wi_homes_per_unit_effect": fac, "note": note, "licence_note": S.NC_LABEL}])
    head.to_csv(REFERENCE / f"{PFX}headline.csv", index=False)
    lo.insert(0, "set", "set1")
    lo.to_csv(REFERENCE / f"{PFX}leave_one_out.csv", index=False)
    PE = pd.DataFrame({"effect_per_100_acres_year_scripted": rp, "effect_per_100_acres_year_2026_12_11": rp0})
    PE["change_per_100_acres_year"] = PE.iloc[:, 0] - PE.iloc[:, 1]
    PE["effect_wi_homes_scripted"] = PE.iloc[:, 0] * FAC
    bp = Fr[rp.index].agg(lambda x: pd.Series(np.percentile(x.dropna(), [5, 50, 95]), index=["fake_p5", "fake_median", "fake_p95"])).T
    PE = PE.join(bp)
    PE.index = PE.index.map(S.place_label)
    PE.rename_axis("place").to_csv(REFERENCE / f"{PFX}place_effects.csv")
    H, hs = holdout(rp, Fr)
    H.to_csv(REFERENCE / f"{PFX}holdout.csv", index=False)
    json.dump({"id": "holdout", "title": "Hold Out Prediction", "version": "set1, scripted-only",
               "label": "post hoc check, not in the tool", "unit": "extra homes near stops, Wisconsin, Years 1-5",
               **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in hs.items()}},
              open(REFERENCE / f"{PFX}holdout_summary.json", "w"), indent=1)
    pd.set_option("display.width", 250)
    print(head.T.to_string())
    print(lo.round(2).to_string(index=False))
    print(PE.round(3).to_string())
    print(H.round(2).to_string(index=False))
    print(json.dumps(hs, indent=1))
    print("draw stats:", J["stats"], f"{J['secs']:.0f}s")


def main() -> None:
    BL.r1_values = r1_no_cook
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prep", "fakes", "report", "all"])
    a = ap.parse_args()
    if a.cmd in ("prep", "all"):
        prep()
    if a.cmd in ("fakes", "all"):
        fakes()
    if a.cmd in ("report", "all"):
        report()


if __name__ == "__main__":
    main()
