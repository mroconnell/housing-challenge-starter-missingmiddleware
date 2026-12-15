"""TOD smoothed timing ramp: leave-one-place-out test of four pre-stated shapes (docs/tod/SMOOTH_RAMP_PLAN_2026-12-15.md).

Chosen after the measured ramp was seen. Input: reference/tod_first_year_check.csv, section "per place" (years 1-5,
extra new homes per 100 lot acres a year). Seattle Mount Baker and Othello are one place (their plain mean): 10 places.
Each candidate gives five yearly shares; a held-out place's predicted year k = share k x its own five-year sum.
Score = mean squared error over 10 places x 5 years. Lowest wins; within 5% of the lowest is a tie, and the simplest
tied shape wins (even < straight line < logistic < measured). Writes reference/tod_smooth_ramp_check.csv.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "reference"
SRC = REF / "tod_first_year_check.csv"
OUT = REF / "tod_smooth_ramp_check.csv"
YCOLS = [f"year{k}" for k in range(1, 6)]
SEATTLE = ("Seattle Mount Baker", "Seattle Othello")
ORDER = ("even", "straight_line", "logistic", "measured")   # simplest first
LABELS = {"even": "(a) even, 20% a year", "straight_line": "(b) straight-line rise, 1:2:3:4:5",
          "logistic": "(c) logistic, 2 parameters (m, s)", "measured": "(d) measured place-equal shares (current)"}
TIE = 0.05
M_GRID = np.round(np.arange(0.0, 8.0 + 1e-9, 0.01), 2)
S_GRID = np.round(np.arange(0.05, 4.0 + 1e-9, 0.01), 2)


def places() -> pd.DataFrame:
    t = pd.read_csv(SRC)
    t = t[t.section == "per place"].set_index("name")[YCOLS].astype(float)
    if len(t) != 11 or not set(SEATTLE) <= set(t.index):
        raise ValueError("expected the 11 place rows with both Seattle stations")
    sea = t.loc[list(SEATTLE)].mean().rename("Seattle")
    return pd.concat([t.drop(index=list(SEATTLE)), sea.to_frame().T])


def logistic_shares(m: np.ndarray, s: np.ndarray) -> np.ndarray:
    """Shares for every (m, s) pair: p_k = [L(k) - L(k-1)] / [L(5) - L(0)], L(t) = 1 / (1 + exp(-(t - m) / s))."""
    t = np.arange(0, 6, dtype=float)
    L = 1.0 / (1.0 + np.exp(-(t[None, :] - m[:, None]) / s[:, None]))
    d = np.diff(L, axis=1)
    return d / (L[:, 5] - L[:, 0])[:, None]


MM, SS = (g.ravel() for g in np.meshgrid(M_GRID, S_GRID, indexing="ij"))   # m major, then s: argmin = smallest m, then s
GRID_SHARES = logistic_shares(MM, SS)


def sse(shares: np.ndarray, Y: np.ndarray) -> np.ndarray:
    """Sum of squared errors of predicted (share x own five-year sum) vs measured, for each row of shares."""
    S = Y.sum(axis=1)
    pred = shares[:, None, :] * S[None, :, None]
    return ((pred - Y[None, :, :]) ** 2).sum(axis=(1, 2))


def fit(name: str, Y: np.ndarray) -> tuple[np.ndarray, dict]:
    if name == "even":
        return np.full(5, 0.2), {}
    if name == "straight_line":
        return np.arange(1, 6) / 15.0, {}
    if name == "measured":
        mu = Y.mean(axis=0)
        return (mu / mu.sum() if mu.sum() > 0 else np.full(5, np.nan)), {}
    i = int(np.argmin(sse(GRID_SHARES, Y)))
    return GRID_SHARES[i], {"m": float(MM[i]), "s": float(SS[i])}


def loo(Y: np.ndarray) -> tuple[dict, dict, list]:
    """Leave-one-place-out errors: {candidate: (places x 5) absolute errors}, the same on the share scale (/|S|), rows."""
    err, err_s, rows = {c: [] for c in ORDER}, {c: [] for c in ORDER}, []
    for i in range(len(Y)):
        train = np.delete(Y, i, axis=0)
        S = Y[i].sum()
        for c in ORDER:
            sh, par = fit(c, train)
            d = sh * S - Y[i]
            err[c].append(d ** 2)
            err_s[c].append((d / abs(S)) ** 2)
            rows.append((i, c, sh, d ** 2, par))
    return err, err_s, rows


def pick(score: dict) -> tuple[str, list, float]:
    best = min(v for v in score.values() if np.isfinite(v))
    tied = [c for c in ORDER if np.isfinite(score[c]) and score[c] <= best * (1 + TIE)]
    return tied[0], tied, best


def mean_or_nan(e: list) -> float:
    a = np.asarray(e, dtype=float)
    return float(a.mean()) if np.isfinite(a).all() else float("nan")


def main() -> None:
    P = places()
    Y = P.to_numpy()
    err, err_s, lrows = loo(Y)
    rows = [{"section": "per place", "candidate": c, "place": P.index[i], "five_year_sum": Y[i].sum(),
             **{f"share_y{k + 1}": sh[k] for k in range(5)}, **{f"sq_err_y{k + 1}": e[k] for k in range(5)},
             "mse": float(e.mean()), **par} for i, c, sh, e, par in lrows]
    score = {c: mean_or_nan(err[c]) for c in ORDER}
    winner, tied, best = pick(score)
    score_s = {c: mean_or_nan(err_s[c]) for c in ORDER}
    win_s, _, best_s = pick(score_s)
    for c in ORDER:
        sh, par = fit(c, Y)
        rows.append({"section": "score", "candidate": c, "place": "all 10", "mse": score[c], "rmse": np.sqrt(score[c]),
                     "ratio_to_best": score[c] / best, "tied_with_best": c in tied, "winner": c == winner,
                     "share_scale_mse": score_s[c], "share_scale_ratio_to_best": score_s[c] / best_s,
                     "share_scale_winner": c == win_s, "label": LABELS[c],
                     **{f"share_y{k + 1}": sh[k] for k in range(5)}, **par})
    for j, name in enumerate(P.index):   # report-only: drop one place from the whole set, rerun the test on 9
        e9, _, _ = loo(np.delete(Y, j, axis=0))
        sc9 = {c: mean_or_nan(e9[c]) for c in ORDER}
        w9, _, b9 = pick(sc9)
        rows.append({"section": "drop one place (report only)", "place": name, "candidate": w9,
                     "winner_changes": w9 != winner, **{f"mse_{c}": sc9[c] for c in ORDER}})
    notes = ["chosen after the measured ramp was seen (plan docs/tod/SMOOTH_RAMP_PLAN_2026-12-15.md, locked before scoring)",
             "10 places: Seattle = plain mean of Mount Baker and Othello",
             "predicted year k = share k x the held-out place's own five-year sum; score = mean squared error over 10 x 5",
             "unit: (extra new homes per 100 lot acres a year) squared",
             "share-scale score (report only): each place's yearly errors divided by |its five-year sum|, then squared",
             "score rows: shares fitted on all 10 places; if measured wins the tool keeps the current 11-row shares",
             f"tie: within {TIE:.0%} of the lowest MSE (a convention, not a test; about 2.5% in RMSE); simplest wins: "
             + " < ".join(ORDER)]
    rows += [{"section": "note", "label": n} for n in notes]
    out = pd.DataFrame(rows)
    out.to_csv(OUT, index=False, lineterminator="\n", float_format="%.6g")
    pd.set_option("display.width", 250)
    print(out[out.section == "score"][["candidate", "mse", "rmse", "ratio_to_best", "winner", "share_scale_mse",
                                       "share_scale_winner", "m", "s"] + [f"share_y{k}" for k in range(1, 6)]].to_string())
    print(out[out.section.str.startswith("drop")][["place", "candidate", "winner_changes"] + [f"mse_{c}" for c in ORDER]].to_string())
    d = out[out.section == "per place"].pivot_table(index="place", columns="candidate", values="mse")
    print(d.round(1).to_string())


if __name__ == "__main__":
    main()
