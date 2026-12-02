"""ADU "typical place" variables test (docs/adu/PLACE_VARIABLES_PLAN.md, written and audited before any count).

Families
  A        within: today's three (value, income, size) + one or two of the 20 variables
  B        within, from scratch: one or two from the pool of 23 (the 20 + value, income, size), plus today's trio
  between  stage-2 singles: no term (today) or one state mean (the 20 + value + income)
Scores
  place    10-fold CV over California's 457 jurisdictions (CA_REGRESSION folds), held-out Poisson deviance per
           jurisdiction-year; the pooled model is refitted without the fold each time (every other state stays)
  state    7-state hold-out, root mean square log(predicted / observed) post-law rate, exactly as A3
Nested screen: A and B pick by inner place score (9 folds) inside each outer CA fold; between picks by inner state
score (6 states) inside each outer state. Shuffle check (200, seed 20261202) on candidates picked in 2+ outer folds.

Run: uv run python scripts/run_adu_place_variables.py [--check]   (--check: data and reproduction checks only)
Outputs: reference/adu_place_variables_*.csv
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import itertools
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import build_adu_predictive_panel as bp  # noqa: E402
import run_adu_vermont_options as vto  # noqa: E402
import run_pooled_revision as rv  # noqa: E402
from missing_middleware.comparison import ca_regression as cr  # noqa: E402
from missing_middleware.comparison import pooled_regression as pr  # noqa: E402
from missing_middleware.paths import REFERENCE  # noqa: E402

SEED = 20261202
N_SHUFFLE = 200
COND_CUT = 30.0
TIE = 0.001
STATES = pr.STATEWIDE_STATES
TWENTY = ["a01", "a05", "h16", "h12", "h11", "l01", "c01", "c14", "c07", "h14",
          "a11", "a10", "a12", "p07", "p09", "nomort", "a18", "p16", "h03", "m02"]
LOG_KINDS = {"dollar", "density"}
TODAY = ("value_dev", "income_dev", "log_homes")
LAWK = ("law", "local", "k1", "k2", "k3")
OCT_SETS = {"none": (), "value": ("value_dev",), "value_size": ("value_dev", "log_homes"),
            "hinge_size": ("value_dev", "hinge", "log_homes"), "value_income_size": TODAY,
            "value_income_size_renter": TODAY + ("renter_share",),
            "value_income_size_pre (reference only)": TODAY + ("pre_dev",)}

# ---------------------------------------------------------------------------------------------- data

def variable_table() -> pd.DataFrame:
    cells = bp.read_acs_cells()
    cells = cells.join(bp.land_areas(), how="left")
    v = bp.compute_variables(cells)
    ids = {vid.split("_")[0]: vid for vid in v.columns}
    out = pd.DataFrame({k: v[ids[k]] for k in TWENTY if k != "nomort"}, index=v.index)
    out["nomort"] = 1 - v[ids["c10"]]
    return out[TWENTY]


def kinds() -> dict:
    vk = pd.read_csv(REFERENCE / "adu_predictive_variables.csv").set_index("variable_id")["kind"]
    k = {vid.split("_")[0]: kind for vid, kind in vk.items()}
    k["nomort"] = "share"
    return {x: k[x] for x in TWENTY}


def member_keys(g: pd.Series, sl: pd.Series) -> pd.DataFrame:
    own = np.where(g.str.endswith("_UNINC"), "county:" + g.str[:5],
                   np.where(sl.eq("060"), "cousub:" + g, "place:" + g))
    county = np.where(sl.eq("060") | g.str.endswith("_UNINC"), "county:" + g.str[:5], "")
    return pd.DataFrame({"own": own, "county": county, "state": "state:" + g.str[:2]}, index=g.index)


def attach_variables(p: pr.Pooled, X: pd.DataFrame, K: dict) -> tuple[pr.Pooled, pd.DataFrame]:
    """Raw (log for dollar/density kinds) variable values on every member; missing -> county -> state."""
    mem = p.members.copy()
    keys = member_keys(mem["geoid"].astype(str), mem["sumlevel"].astype(str))
    fill_log = []
    for x in TWENTY:
        val = keys["own"].map(X[x])
        f1 = val.isna() & keys["county"].ne("")
        val[f1] = keys.loc[f1, "county"].map(X[x])
        f2 = val.isna()
        val[f2] = keys.loc[f2, "state"].map(X[x])
        fill_log.append(dict(variable=x, own=int((~f1 & ~f2).sum()), county=int((f1 & val.notna() & ~f2).sum()),
                             state=int(f2.sum()), still_missing=int(val.isna().sum())))
        if K[x] in LOG_KINDS:
            val = np.log(val.clip(lower=1e-6))
        mem[f"xr_{x}"] = val.astype(float)
    return pr.Pooled(p.rows, mem), pd.DataFrame(fill_log)


_design = pr.design


def design(m, terms):
    """pr.design plus 'x:<id>' terms: the member's raw value (log for dollar/density kinds) minus its state's
    homes-weighted mean over the distinct member geographies in this frame, the way value_dev is built."""
    base = tuple(t for t in terms if not t.startswith("x:"))
    X, names = _design(m, base)
    extra = [t for t in terms if t.startswith("x:")]
    if extra:
        u = m.drop_duplicates(["cluster", "geoid"])
        h = u["homes"].astype(float)
        cols = []
        for t in extra:
            raw = u[f"xr_{t[2:]}"].astype(float)
            mean = (raw * h).groupby(u["cluster"]).sum() / h[raw.notna()].groupby(u["cluster"]).sum()
            cols.append(m[f"xr_{t[2:]}"].to_numpy(float) - m["cluster"].map(mean).to_numpy(float))
        X = np.column_stack([X] + cols)
        names = names + extra
    return X, names


pr.design = design


def spec(within: tuple[str, ...]) -> pr.TSpec:
    w = tuple(within) + LAWK
    return pr.TSpec("cand", w, (), stage2_clusters=rv.CONFIGS[vto.CFG_A][1])

# ---------------------------------------------------------------------------------------------- scores

def state_errors(p, sp, held=STATES) -> pd.Series:
    lo = pr.loso_ts(p, sp, clusters=list(held))
    lo = lo[lo["series"].isin(pr.STATE_CODING)]
    return lo.set_index("held_out")["log_error"]


def rms(e) -> float:
    e = np.asarray(e, float)
    return float(np.sqrt(np.mean(e ** 2)))


def place_deviance(p, sp, fold_of: pd.Series, test_folds, train_drop=None) -> float:
    """Mean held-out Poisson deviance per CA jurisdiction-year over the given folds."""
    rows = p.rows
    tot, n = 0.0, 0
    for f in test_folds:
        te = rows["group_id"].map(fold_of).eq(f).to_numpy()
        tr = ~te
        if train_drop is not None:
            tr &= ~rows["group_id"].map(fold_of).isin(train_drop).to_numpy()
        fit = pr.fit_two_stage(pr.subset(p, tr), sp)
        sub = pr.subset(p, te)
        mm = pr.member_frame(sub)
        mtr = pr.member_frame(pr.subset(p, tr))
        X, nf = heldout_design(mm, mtr[mtr["cluster"].eq("CA")], sp.within)
        idx = [nf.index(nm) for nm in fit.within_names]
        rate = np.exp(fit.alpha["CA"] + X[:, idx] @ fit.beta)
        ex = mm["years"].to_numpy(float) * mm["homes"].to_numpy(float) / 1000
        mu = np.bincount(mm["ri"].to_numpy(), weights=rate * ex, minlength=len(sub.rows))
        y = sub.rows["count"].to_numpy(float)
        d = 2 * (np.where(y > 0, y * np.log(np.where(y > 0, y, 1) / mu), 0) - (y - mu))
        tot += float(d.sum())
        n += len(y)
    return tot / n


RAW_TERMS = {"value_dev": lambda m: np.log(m["value"].astype(float).to_numpy()),
             "income_dev": lambda m: np.log(m["income"].astype(float).to_numpy()),
             "log_homes": lambda m: np.log(m["homes"].astype(float).clip(lower=1).to_numpy() / pr.CENTRES["homes"]),
             "hinge": lambda m: np.minimum(np.log(m["value"].astype(float).to_numpy() / pr.VALUE_KNOT), 0.0),
             "renter_share": lambda m: m["renter_share"].astype(float).to_numpy()}


def _raw(m, t):
    return m[f"xr_{t[2:]}"].astype(float).to_numpy() if t.startswith("x:") else RAW_TERMS[t](m)


def heldout_design(mte, mtr, terms):
    """Design for held-out California rows: every market term is the place's raw value minus the homes-weighted
    mean over the TRAINING frame's distinct California places (audit fix 1); other terms as in pr.design."""
    X, names = pr.design(mte, terms)
    u = mtr.drop_duplicates(["cluster", "geoid"])
    h = u["homes"].astype(float).to_numpy()
    for j, nm in enumerate(names):
        if nm in RAW_TERMS or nm.startswith("x:"):
            r = _raw(u, nm)
            ok = ~np.isnan(r)
            X[:, j] = _raw(mte, nm) - np.average(r[ok], weights=h[ok])
    return X, names


def condition_ok(p, within) -> bool:
    mk = [t for t in within if t not in LAWK]
    if len(mk) < 2:
        return True
    m = pr.member_frame(p).drop_duplicates(["cluster", "geoid"]).reset_index(drop=True)
    X, names = pr.design(m, spec(tuple(mk)).within)
    X = pr.center_within(X, names, m)
    cols = [names.index(t) for t in spec(tuple(mk)).within if t in names and t not in LAWK]
    Z = X[:, cols]
    if np.linalg.matrix_rank(Z) < Z.shape[1]:
        return False
    Z = (Z - Z.mean(0)) / Z.std(0)
    return float(np.linalg.cond(Z)) <= COND_CUT


def between_state_errors(p, base_sp, term, held=STATES, train_states=None) -> pd.Series:
    """Stage 2 with one state-mean term (or none): alphas from the stage-1 fit without the held-out state."""
    out = {}
    ev = pr.eval_mask(p.rows)
    for c in held:
        tr = p.rows["cluster"].ne(c).to_numpy()
        if train_states is not None:
            tr &= p.rows["cluster"].isin(list(train_states) + [k for k in p.rows.cluster.unique() if k not in STATES + ("CA",)] + ["CA"]).to_numpy()
        fit = pr.fit_two_stage(pr.subset(p, tr), base_sp)
        use = list(fit.stage2["cluster"])
        z = state_means(p, term) if term else None
        Z = np.column_stack([np.ones(len(use))] + ([z.loc[use].to_numpy()] if term else []))
        g = np.linalg.lstsq(Z, fit.alpha.loc[use].to_numpy(), rcond=None)[0]
        a_hat = g[0] + (g[1] * z.loc[c] if term else 0.0)
        te = (~tr) & ev & p.rows["cluster"].eq(c).to_numpy()
        sub = pr.subset(p, te)
        m = pr.member_frame(sub)
        rate = fit.predict_members(m, alpha=np.full(len(m), a_hat))
        ex = m["years"].to_numpy(float) * m["homes"].to_numpy(float) / 1000
        mu = np.bincount(m["ri"].to_numpy(), weights=rate * ex, minlength=len(sub.rows))
        r = sub.rows.assign(pred=mu, homes=sub.row_homes().to_numpy())
        r = r[r["series"].isin(pr.STATE_CODING)]
        hy = (r["years"] * r["homes"]).sum() / 1000
        out[c] = float(np.log((r["pred"].sum() / hy) / (r["count"].sum() / hy)))
    return pd.Series(out)


_SM = {}


def state_means(p, term) -> pd.Series:
    if term in _SM:
        return _SM[term]
    m = pr.member_frame(p)
    u = m.drop_duplicates(["cluster", "geoid"])
    col = {"value": np.log(u["value"].astype(float)), "income": np.log(u["income"].astype(float))}.get(term)
    if col is None:
        col = u[f"xr_{term}"]
    h = u["homes"].astype(float)
    s = (col * h).groupby(u["cluster"]).sum() / h[col.notna()].groupby(u["cluster"]).sum()
    _SM[term] = s
    return s

# ---------------------------------------------------------------------------------------------- run

def candidates():
    a = [("A", "today", TODAY)] + [("A", x, TODAY + (x,)) for x in TWENTY] + \
        [("A", f"{x}+{y}", TODAY + (x, y)) for x, y in itertools.combinations(TWENTY, 2)]
    pool = TWENTY + ["value_dev", "income_dev", "log_homes"]
    b = [("B", "today", TODAY)] + [("B", x, (x,)) for x in pool] + \
        [("B", f"{x}+{y}", (x, y)) for x, y in itertools.combinations(pool, 2)]
    return a, b


def mk(within):
    return tuple(t if t in ("value_dev", "income_dev", "log_homes", "hinge", "renter_share", "pre_dev") or t.startswith("x:")
                 else f"x:{t}" for t in within)


_P = None
_FOLD = None


def _init(p, fold):
    global _P, _FOLD
    _P, _FOLD = p, fold


def _job(args):
    kind, cid, within, test_folds, drop = args
    sp = spec(mk(within))
    if kind == "place":
        return cid, place_deviance(_P, sp, _FOLD, test_folds, drop)
    return cid, rms(state_errors(_P, sp))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--workers", type=int, default=max(2, (os.cpu_count() or 4) - 1))
    args = ap.parse_args()
    ctx = vto.context()
    p0 = rv.build(ctx["d"], ctx["pan"])
    X, K = variable_table(), kinds()
    p1, fills = attach_variables(p0, X, K)
    p = p1
    fills.to_csv(REFERENCE / "adu_place_variables_fills.csv", index=False)
    # reproduction: today's model with fixed terms equals A3 (0.136)
    e0 = state_errors(p, spec(mk(TODAY)))
    e_ad = state_errors(p0, rv.tspec(vto.CFG_A))
    print("today, fixed terms:", round(rms(e0), 4), " adopted:", round(rms(e_ad), 4))
    if abs(rms(e0) - rms(e_ad)) > 1e-3:
        raise SystemExit("fixed-term version of today's model does not reproduce the adopted hold-out score")
    ca = sorted(p.rows.loc[p.rows.cluster.eq("CA"), "group_id"].unique())
    fold = pd.Series(cr.kfold_ids(len(ca)), index=ca)
    print(fills[fills.still_missing.gt(0)].to_string() if fills.still_missing.gt(0).any() else "no missing values left")
    if args.check:
        print("check only:", len(candidates()[0]), "A and", len(candidates()[1]), "B candidates")
        return
    folds = list(range(10))
    a, b = candidates()
    cands = {f"{fam}:{cid}": w for fam, cid, w in a + b}
    skipped = [c for c, w in cands.items() if not condition_ok(p, mk(w))]
    pd.Series(skipped, name="candidate").to_csv(REFERENCE / "adu_place_variables_skipped.csv", index=False)
    live = {c: w for c, w in cands.items() if c not in skipped}
    print(f"{len(live)} within candidates live, {len(skipped)} skipped for collinearity")
    with cf.ProcessPoolExecutor(args.workers, initializer=_init, initargs=(p, fold)) as ex:
        # plain scores
        plain_place = dict(ex.map(_job, [("place", c, w, folds, None) for c, w in live.items()], chunksize=4))
        plain_state = dict(ex.map(_job, [("state", c, w, None, None) for c, w in live.items()], chunksize=4))
        # nested place screen, A and B separately
        picks = []
        for fam in ("A", "B"):
            fc = {c: w for c, w in live.items() if c.startswith(fam + ":")}
            for outer in folds:
                inner = [f for f in folds if f != outer]
                sc = dict(ex.map(_job, [("place", c, w, inner, [outer]) for c, w in fc.items()], chunksize=4))
                best = min(sc.values())
                tied = [c for c, v in sc.items() if v <= best * (1 + TIE)]
                today = f"{fam}:today"
                pick = today if today in tied else sorted(tied, key=lambda c: (len(fc[c]), c))[0]
                held = place_deviance(p, spec(mk(fc[pick])), fold, [outer])
                held_today = place_deviance(p, spec(mk(fc[today])), fold, [outer])
                picks.append(dict(family=fam, outer_fold=outer, pick=pick, inner_score=sc[pick],
                                  outer_deviance=held, outer_deviance_today=held_today))
                print(fam, outer, pick, round(held, 4), round(held_today, 4), flush=True)
    pk = pd.DataFrame(picks)
    # between family
    base = spec(mk(TODAY))
    bterms = [None] + TWENTY + ["value", "income"]
    plain_between = {t or "none": rms(between_state_errors(p, base, t)) for t in bterms}
    bpicks = []
    for s in STATES:
        others = [o for o in STATES if o != s]
        sc = {}
        for t in bterms:
            e = between_state_errors(pr.subset(p, p.rows.cluster.ne(s).to_numpy()), base, t, held=others)
            sc[t or "none"] = rms(e)
        best = min(sc.values())
        tied = [k for k, v in sc.items() if v <= best * (1 + TIE)]
        pick = "none" if "none" in tied else sorted(tied)[0]
        err = between_state_errors(p, base, None if pick == "none" else pick, held=[s]).iloc[0]
        bpicks.append(dict(family="between", outer_state=s, pick=pick, inner_score=sc[pick], outer_log_error=err))
    bp_ = pd.DataFrame(bpicks)
    # October reference rows
    octo = []
    for name, w in OCT_SETS.items():
        sp = spec(mk(w))
        octo.append(dict(set=name, state_score=rms(state_errors(p, sp)), place_score=place_deviance(p, sp, fold, folds)))
    # shuffle check on candidates picked in 2+ outer folds (within) or 2+ outer states (between)
    rng = np.random.default_rng(SEED)
    sh_rows = []
    counts = pk.groupby("pick").size()
    for c in counts[counts >= 2].index:   # 2+ of 10 California folds (convention)
        if c.endswith(":today"):
            continue
        w = live[c]
        new = [t for t in w if t in TWENTY]
        real = plain_place[c]
        draws = []
        for _ in range(N_SHUFFLE):
            mem = p.members.copy()
            cl = mem["group_id"].map(p.rows.drop_duplicates("group_id").set_index("group_id")["cluster"])
            for t in new:
                col = f"xr_{t}"
                mem[col] = mem.groupby(cl)[col].transform(lambda s: s.sample(frac=1, random_state=int(rng.integers(1 << 31))).to_numpy())
            draws.append(place_deviance(pr.Pooled(p.rows, mem), spec(mk(w)), fold, folds))
        sh_rows.append(dict(candidate=c, real=real, shuffle_p10=float(np.percentile(draws, 10)),
                            shuffle_median=float(np.median(draws)), flagged=bool(real >= np.percentile(draws, 10))))
    bc = bp_.groupby("pick").size()
    for t in bc[bc >= 2].index:
        if t == "none":
            continue
        real = plain_between[t]
        z0 = state_means(p, t).copy()
        draws = []
        for _ in range(N_SHUFFLE):
            st2 = [c for c in z0.index if c in ("CA",) + STATES]
            z1 = z0.copy()
            z1.loc[st2] = rng.permutation(z0.loc[st2].to_numpy())
            _SM[t] = z1
            draws.append(rms(between_state_errors(p, base, t)))
        _SM[t] = z0
        sh_rows.append(dict(candidate=f"between:{t}", real=real, shuffle_p10=float(np.percentile(draws, 10)),
                            shuffle_median=float(np.median(draws)), flagged=bool(real >= np.percentile(draws, 10))))
    # outputs
    sc = pd.DataFrame({"candidate": list(live), "place_score": [plain_place[c] for c in live],
                       "state_score": [plain_state[c] for c in live]})
    sc.round(5).to_csv(REFERENCE / "adu_place_variables_scores.csv", index=False)
    pd.DataFrame([{"term": k, "state_score": v} for k, v in plain_between.items()]).round(5).to_csv(
        REFERENCE / "adu_place_variables_between.csv", index=False)
    pk.round(5).to_csv(REFERENCE / "adu_place_variables_nested_within.csv", index=False)
    bp_.round(5).to_csv(REFERENCE / "adu_place_variables_nested_between.csv", index=False)
    pd.DataFrame(octo).round(5).to_csv(REFERENCE / "adu_place_variables_october.csv", index=False)
    pd.DataFrame(sh_rows).round(5).to_csv(REFERENCE / "adu_place_variables_shuffle.csv", index=False)
    summ = []
    for fam in ("A", "B"):
        g = pk[pk.family.eq(fam)]
        summ.append(dict(family=fam, honest=float(g.outer_deviance.mean()), today=float(g.outer_deviance_today.mean()),
                         score="place deviance per CA jurisdiction-year (lower is better)",
                         top_pick=g.pick.value_counts().index[0], top_pick_folds=int(g.pick.value_counts().iloc[0])))
    summ.append(dict(family="between", honest=rms(bp_.outer_log_error), today=rms(e0),
                     score="state RMS log error (lower is better)",
                     top_pick=bp_.pick.value_counts().index[0], top_pick_folds=int(bp_.pick.value_counts().iloc[0])))
    pd.DataFrame(summ).round(5).to_csv(REFERENCE / "adu_place_variables_summary.csv", index=False)
    pd.set_option("display.width", 220)
    print(pd.DataFrame(summ).round(4).to_string(index=False))
    print(pd.DataFrame(octo).round(4).to_string(index=False))
    print(pd.DataFrame(sh_rows).round(4).to_string(index=False))


if __name__ == "__main__":
    main()
