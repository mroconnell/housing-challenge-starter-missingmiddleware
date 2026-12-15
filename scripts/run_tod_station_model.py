"""Station-area model, step D (docs/tod/STATION_AREA_PLAN.md, LOCKED).

Stage 0 (no model): each case's effect per band = change in the reform stops' rate minus change in the comparison
stops' rate, in new homes per 1,000 existing homes per year; raw and scaled to full coverage. New York's and
Philadelphia's many rezonings are averaged into one case each (owner, 15:57). Pooled effect per band = average over
cases (each case once), with the range from leaving one case out. Scores: each left-out case predicted by the others'
average vs by zero (the two simple rules).

    uv run --all-extras python scripts/run_tod_station_model.py

A candidate case kept outside the training set (lot table in data/processed/tod_station_area/candidates/) is measured
alone, writing only its own file and leaving the committed outputs as they are:

    .venv/bin/python scripts/run_tod_station_model.py --candidate seattle_roosevelt_2012 --write tod_station_area_effects_roosevelt.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from missing_middleware.paths import REFERENCE  # noqa: E402

OUT = ROOT / "data" / "processed" / "tod_station_area"
CANDIDATES = OUT / "candidates"
# Austin 2009 lot source (CANDIDATE_CODING_2026-12-11, "Austin lot source"): None = the counted folder's file (the old
# appraisal-district build); a folder (--austin-lots-dir, e.g. candidates/austin_swap) = its lots_/events_austin_2009
# files are read instead when the counted folder is read. Nothing in the counted folder is overwritten.
AUSTIN_SRC: Path | None = None
AUSTIN_SWAP = CANDIDATES / "austin_swap"
BANDS = ["0-1/4", "1/4-1/2", "1/2-1"]


def cfg_of(case: str) -> dict:
    import build_tod_station_lot_table as B
    return {**B.CASES, **{k: v for k, (_, v) in B.adapter_cases().items()}}[case]


def windows(case: str) -> tuple[int, int]:
    import build_tod_station_lot_table as B
    cfg = {**B.CASES, **{k: v for k, (_, v) in B.adapter_cases().items()}}[case]
    return cfg["before"][1] - cfg["before"][0] + 1, cfg["after"][1] - cfg["after"][0] + 1


def city_of(case: str) -> str:
    return "New York" if case.startswith("nyc_") else "Philadelphia" if case.startswith("phl_") else case


def county_of(case: str) -> str:
    if case.startswith(("seattle", "bellevue")):
        return "king"
    if case.startswith("chicago"):
        return "cook"
    return next((k for k in ("la", "san_diego", "denver") if case.startswith(k)), "other")


def king_permit_years(case: str, E: pd.DataFrame, out: Path = OUT) -> pd.Series:
    """Actual permit year for King County completion records where a city permit (Seattle or Bellevue) for new homes
    sits on the same lot (within 40 m) and was issued 1 year after to 6 years before completion (hand check found the
    estimated year runs early in Seattle)."""
    import run_tod_station_area as SA
    from missing_middleware import geom_extra_station as X
    L = pd.read_parquet(out / f"lots_{case}.parquet", columns=["x", "y"])
    p = pd.concat([SA.permits("Seattle"), SA.permits("Bellevue")], ignore_index=True)
    i, _ = X.nearest_lowest(p.x.values, p.y.values, L.x.values, L.y.values, 40.0)
    j = p[i >= 0].assign(index_right=L.index.values[i[i >= 0]])
    py = j.groupby("index_right").year.apply(list)
    out = []
    for ix, cy in zip(E.lot_index, E.completed_year):
        ys = [y for y in py.get(ix, []) if pd.notna(cy) and -1 <= cy - y <= 6]
        out.append(max(ys) if ys else np.nan)
    return pd.Series(out, index=E.index, dtype=float)


def event_windows(case: str, D: pd.DataFrame, mode: str, src: Path = OUT, E: pd.DataFrame | None = None,
                  H: pd.DataFrame | None = None, traits: dict | None = None,
                  ai_helper_rows_not_for_counted_results: bool | None = None, log: list | None = None) -> pd.DataFrame:
    """Window totals per lot recomputed from the per-building events, on one date type for both sides of the case:
    mode "permit_est" (actual permit year, else completion year minus the county's gap) or "completed". Where a case
    has both a permit file and county year built for the same buildings without a one-to-one match (LA, San Diego),
    only the source used on both sides (county year built) is read, to avoid counting a building twice.

    Big-lot check (permit_est only): the scripted rules R1-R4 (missing_middleware/tod/big_lot_check.py, plan v3) on
    every lot with 100+ new homes in a window, plus New York's and Philadelphia's own scripted rule rows. The AI-helper
    hand-check rows are NOT applied (owner ruling); ai_helper_rows_not_for_counted_results=True (or the environment
    variable AI_HELPER_ROWS_NOT_FOR_COUNTED_RESULTS=1) restores the old behaviour, which is not for counted results.
    E and traits, when given, replace the events file and the lot traits the rules read (the Charlotte licensed
    fallback); H replaces the hand-check rows in the old behaviour only. log, when given, collects the rules' log."""
    import build_tod_station_lot_table as B
    from missing_middleware.tod import big_lot_check as BL
    E, yr = counted_events(case, mode, src, E)
    cfg = {**B.CASES, **{k: v for k, (_, v) in B.adapter_cases().items()}}[case]
    out = D.copy()
    for col, (a, b) in (("homes_before_win", cfg["before"]), ("homes_after_win", cfg["after"])):
        out[col] = E[yr.between(a, b)].groupby("lot_index").homes.sum().reindex(out.index).fillna(0)
    if mode != "permit_est":
        return out
    if BL.legacy_on(ai_helper_rows_not_for_counted_results):
        # NOT FOR COUNTED RESULTS: every hand-check row, AI-helper labels included (the behaviour before 2026-12-11)
        if H is None and traits is not None and traits.get("fallback"):
            raise ValueError("the AI-helper hand-check rows are on the counted table's lot numbers and cannot be "
                             "applied to the Charlotte fallback copy")
        H = B.load_hand_check() if H is None else H
        H = H[(H["case"] == case) & H["class"].isin(["wrong count", "duplicate"])]
    else:
        H = big_lot_rows(case, E, yr, cfg, src, traits, log)
    H = H[H.lot_index.isin(out.index)]
    for _, r in H.iterrows():
        col = "homes_after_win" if r["window"] == "after" else "homes_before_win"
        v = 0.0 if r["class"] == "duplicate" else r["homes_corrected"]
        if pd.notna(v):
            out.loc[r["lot_index"], col] = float(v)
    return out


def counted_events(case: str, mode: str = "permit_est", src: Path = OUT, E: pd.DataFrame | None = None
                   ) -> tuple[pd.DataFrame, pd.Series]:
    """The case's per-building events as the model counts them, and the year each is counted in (see event_windows)."""
    if E is None:
        E = pd.read_parquet(src / f"events_{case}.parquet")
    if "match" in E:
        E = E[E["match"] != "completed_only_near_permit"]
    elif E.completed_year.notna().any() and E.permit_year.notna().any():
        E = E[E.completed_year.notna()]
    if mode == "permit_est" and county_of(case) == "king" and E.permit_year.isna().all():
        E = E.copy()
        E["permit_year"] = king_permit_years(case, E, src)
    yr = permit_year_est(E, county_of(case)) if mode == "permit_est" else E.completed_year
    return E, yr


def big_lot_rows(case: str, E: pd.DataFrame, yr: pd.Series, cfg: dict, src: Path = OUT, traits: dict | None = None,
                 log: list | None = None) -> pd.DataFrame:
    """Counted big-lot corrections for a case, in the hand-check row shape: New York and Philadelphia's scripted rule
    rows (committed file), else rules R1-R4 run on the case's (already filtered) events E with window years yr."""
    from missing_middleware.tod import big_lot_check as BL
    if case.startswith(BL.SCRIPTED_RULE_PREFIXES):
        H = BL.scripted_rule_rows(case)
        if log is not None:
            log += [{"case": case, "rule": r, "window": w, "ran": False, "lots_in_scope": np.nan, "lots_changed": 0,
                     "homes_removed": 0.0, "reason": "New York / Philadelphia: own scripted rules "
                     "(scripts/build_tod_hand_check_rules.py) applied instead"} for r in BL.RULES for w in ("before", "after")]
        return H
    BL.scripted_rule_rows(case)          # the committed rule file must be present for every counted build
    if traits is None:
        traits = BL.case_traits(case, src)
    lag = max(LAG_BY_COUNTY.get(county_of(case), LAG_BY_SIZE).values())
    H, lg = BL.check(case, E, yr, cfg, traits, lag)
    if log is not None:
        log += lg
    return H


def charlotte_inputs(src: Path, use_fallback: bool) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame] | None:
    """Charlotte 2019 from the licensed fallback copy (reference/rehosted/tod_charlotte/, CC BY-NC-SA 4.0) when
    --use-fallback is passed or the counted tables from the live fetch and build are missing or unreadable; None
    means: read the counted tables as usual."""
    from missing_middleware.tod import charlotte_fallback as CF
    if src != OUT:
        return None
    reason = "--use-fallback passed" if use_fallback else None
    if reason is None:
        if not CF.counted_available(src):
            reason = "counted tables from the live fetch and build are missing"
        else:
            try:
                pd.read_parquet(src / f"lots_{CF.CASE}.parquet", columns=["band"])
                pd.read_parquet(src / f"events_{CF.CASE}.parquet", columns=["lot_index"])
            except Exception as e:  # noqa: BLE001 - any unreadable counted file sends the case to the fallback
                reason = f"counted tables unreadable ({type(e).__name__})"
    if reason is None:
        return None
    out = CF.load()
    CF.log_used(reason)
    return out


def case_effects(mode: str = "stored", src: Path = OUT, only: str | None = None, use_fallback: bool = False) -> pd.DataFrame:
    """Effects of every case in src (default: the training cases); only = one case of src. Charlotte 2019 may come
    from its licensed fallback copy (charlotte_inputs); the places in rehosted_fallback.CASES from theirs
    (rehosted_fallback.inputs), on --use-fallback or when their counted tables are missing or unreadable."""
    from missing_middleware.tod import rehosted_fallback as RF
    from missing_middleware.tod.charlotte_fallback import CASE as CLT
    rows = []
    copies = {}       # case -> (lots, events, traits) from a rehosted fallback copy
    clt = charlotte_inputs(src, use_fallback) if not only or only == CLT else None
    if clt is not None:
        copies[CLT] = clt
    files = {f.stem.removeprefix("lots_"): f for f in src.glob("lots_*.parquet")}
    if AUSTIN_SRC is not None and src == OUT and "austin_2009" in files:
        files["austin_2009"] = Path(AUSTIN_SRC) / "lots_austin_2009.parquet"
    if src == OUT:
        # other places' rehosted copies (reference/rehosted/tod_<place>/, each under its source's own licence);
        # Austin's copy is of the city land-use swap, so it stands in only when that swap is the Austin source
        for case, (_, csrc, sfx) in RF.CASES.items():
            if sfx or (only and case != only):
                continue
            if csrc != OUT and not (case == "austin_2009" and AUSTIN_SRC is not None and Path(AUSTIN_SRC) == csrc):
                continue
            got = RF.inputs(case, csrc, use_fallback)
            if got is not None:
                copies[case] = got
    for case in copies:
        files[case] = None
    for case in sorted(files):
        f = files[case]
        if only and case != only:
            continue
        cols = ["group", "band", "homes_existing", "homes_before_win", "homes_after_win", "in_reform_area", "implausible", "acres_land"]
        if case in copies:
            c = copies[case]
            D = c[0][cols]
            if mode != "stored":
                D = event_windows(case, D, mode, src, E=c[1], traits=c[2])
        else:
            D = pd.read_parquet(f, columns=cols)
            if mode != "stored" and (f.parent / f"events_{case}.parquet").exists():
                D = event_windows(case, D, mode, f.parent)
        D = D[~D.implausible.fillna(False)]
        yb, ya = windows(case)
        g = D.groupby(["group", "band"]).agg(e=("homes_existing", "sum"), b=("homes_before_win", "sum"), a=("homes_after_win", "sum"),
                                             cov=("in_reform_area", "mean"), lots=("band", "size"), ac=("acres_land", "sum"))
        for band in BANDS:
            try:
                r, c = g.loc[("reform", band)], g.loc[("comparison", band)]
            except KeyError:
                continue
            if r.e <= 0 or c.e <= 0:
                continue
            dr = 1000 * (r.a / ya - r.b / yb) / r.e
            dc = 1000 * (c.a / ya - c.b / yb) / c.e
            # per 100 lot acres, land counted once (acres_land: stacked condo records share the parcel's land;
            # scripts/fix_tod_station_acres.py, owner OK 2026-11-02 18:04)
            pr = 100 * (r.a / ya - r.b / yb) / r.ac if r.ac > 0 else np.nan
            pc = 100 * (c.a / ya - c.b / yb) / c.ac if c.ac > 0 else np.nan
            rows.append({"case": case, "city": city_of(case), "band": band, "reform_change": dr, "comparison_change": dc,
                         "effect_raw": dr - dc, "effect_per_100_acres": pr - pc, "coverage": r["cov"], "comparison_coverage": c["cov"],
                         "reform_homes": r.e, "comparison_homes": c.e, "reform_new": r.a + r.b, "comparison_new": c.a + c.b})
    E = pd.DataFrame(rows)
    # per-city scaled effect kept for display only; the locked scaling is one pooled ratio per band (pooled_scaled)
    E["coverage_diff"] = E.coverage - E.comparison_coverage
    E["effect_scaled"] = E.effect_raw / E.coverage_diff.where(lambda x: x > 0)
    return E


def city_level(E: pd.DataFrame) -> pd.DataFrame:
    """One row per city and band: New York and Philadelphia averaged over their rezonings."""
    num = ["reform_change", "comparison_change", "effect_raw", "effect_scaled", "effect_per_100_acres", "coverage", "coverage_diff"]
    return E.groupby(["city", "band"])[num].mean().reset_index()


def pooled(C: pd.DataFrame, col: str) -> pd.DataFrame:
    out = []
    for band, g in C.groupby("band"):
        v = g.set_index("city")[col].dropna()
        if len(v) < 2:
            continue
        loo = pd.Series({k: v.drop(k).mean() for k in v.index})
        out.append({"band": band, "cities": len(v), "average": v.mean(), "loo_low": loo.min(), "loo_high": loo.max(),
                    "median": v.median(), "mae_others_average": (v - loo).abs().mean(), "mae_zero": v.abs().mean()})
    return pd.DataFrame(out)


def pooled_scaled(C: pd.DataFrame, col: str = "effect_per_100_acres") -> pd.Series:
    """Locked coverage scaling (plan, audit section F): one pooled ratio of sums per band, no cap: sum over cities of
    the measured effect / sum over cities of the coverage difference (reform minus comparison), each city once."""
    g = C.dropna(subset=[col, "coverage_diff"]).groupby("band")
    return g[col].sum() / g["coverage_diff"].sum()


def wisconsin_versions(C: pd.DataFrame) -> pd.DataFrame:
    """The two pre-registered Wisconsin versions by band, extra homes over 5 years on Milwaukee and Madison lots near
    rail and rapid stops: raw = pooled average effect per 100 lot acres x Wisconsin lot acres; scaled = pooled ratio x
    Wisconsin coverage (share of the band's lots the law would upzone) x acres."""
    W = pd.read_parquet(OUT / "wi_lots_station.parquet", columns=["band", "acres_land", "in_reform_area"])
    w = W.groupby("band").agg(acres=("acres_land", "sum"), coverage=("in_reform_area", "mean"))
    raw = C.groupby("band").effect_per_100_acres.mean()
    ratio = pooled_scaled(C)
    out = pd.DataFrame({"wi_acres": w.acres, "wi_coverage": w.coverage, "pooled_effect_per_100_acres": raw,
                        "pooled_ratio_per_100_acres_full_coverage": ratio})
    out["raw_5yr"] = 5 * out.pooled_effect_per_100_acres * out.wi_acres / 100
    out["scaled_5yr"] = 5 * out.pooled_ratio_per_100_acres_full_coverage * out.wi_coverage * out.wi_acres / 100
    out.loc["total"] = out[["raw_5yr", "scaled_5yr"]].sum()
    return out


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--dates", choices=["stored", "permit_est", "completed"], default="permit_est")
    ap.add_argument("--candidate", help="measure one case from data/processed/tod_station_area/candidates/ only")
    ap.add_argument("--write", help="with --candidate: file name in reference/ for its effects (same columns as by_city)")
    ap.add_argument("--use-fallback", action="store_true",
                    help="read every place that has a rehosted fallback copy (reference/rehosted/tod_<place>/, each "
                         "under its source's own licence; Charlotte CC BY-NC-SA 4.0) from that copy instead of the "
                         "counted tables; a copy is used anyway when its counted tables are missing")
    ap.add_argument("--austin-lots-dir", nargs="?", const=str(AUSTIN_SWAP), default=None,
                    help="read Austin 2009 from this folder's lots_/events_austin_2009.parquet (the city land-use swap: "
                         f"{AUSTIN_SWAP}, the default when the flag is given bare) instead of the counted folder's file")
    ap.add_argument("--ai-helper-rows-not-for-counted-results", action="store_true",
                    help="NOT FOR COUNTED RESULTS: apply every row of reference/tod_hand_check_corrections.csv "
                         "(AI-helper labels included) instead of the scripted big-lot check R1-R4")
    a = ap.parse_args()
    global AUSTIN_SRC
    if a.austin_lots_dir:
        AUSTIN_SRC = Path(a.austin_lots_dir)
    from missing_middleware.tod import big_lot_check as BL
    if a.ai_helper_rows_not_for_counted_results:
        BL.AI_HELPER_ROWS_NOT_FOR_COUNTED_RESULTS = True
    write = not BL.AI_HELPER_ROWS_NOT_FOR_COUNTED_RESULTS     # the old behaviour never overwrites counted outputs
    if a.candidate:
        C = city_level(case_effects(a.dates, CANDIDATES, a.candidate))
        pd.set_option("display.width", 200)
        print(C.round(2).to_string(index=False))
        if a.write and write:
            C.round(4).to_csv(REFERENCE / a.write, index=False)
        return
    E = case_effects(a.dates, use_fallback=a.use_fallback)
    C = city_level(E)
    pd.set_option("display.width", 200)
    print(C.round(2).to_string(index=False))
    for col in ("effect_raw", "effect_scaled", "effect_per_100_acres"):
        print(f"\n{col}:")
        print(pooled(C, col).round(2).to_string(index=False))
    if write:
        C.round(4).to_csv(REFERENCE / "tod_station_area_effects_by_city.csv", index=False)
    print("\npooled ratio per 100 acres at full coverage (locked scaling):", pooled_scaled(C).round(2).to_dict())
    if (OUT / "wi_lots_station.parquet").exists():
        V = wisconsin_versions(C)
        print("\nWisconsin, pre-registered versions (Milwaukee + Madison, extra homes over 5 years):")
        print(V.round(2).to_string())
        if write:
            V.round(3).to_csv(REFERENCE / "tod_station_area_wisconsin_versions.csv")



# ---------------------------------------------------------------------- dates (owner, 17:33: permit year, completion
# year, and a third column: permit year, actual where known, else estimated from completion minus the typical gap)
# Gap measured in LA, where 8,091 lots have both an LADBS new-building permit and a county year built 1 year before to
# 6 years after it: median gap 1 year for 1, 2-4 and 5-49 homes, 2 years for 50+ homes (means 1.04, 0.70, 1.53, 1.91).
# The gap is a property of each county's records: San Diego (860 lots with city permit and county effective year):
# medians 1, 1, 2, 2 (means 1.01, 1.27, 1.90, 2.00); Denver (6,690 matched): 0 in every size group. Counties with no
# matched pairs use the LA/San Diego gap, flagged.
LAG_BY_SIZE = {"1": 1, "2-4": 1, "5-49": 1, "50+": 2}
LAG_BY_COUNTY = {"la": LAG_BY_SIZE, "san_diego": {"1": 1, "2-4": 1, "5-49": 2, "50+": 2}, "denver": {"1": 0, "2-4": 0, "5-49": 0, "50+": 0},
                 # King County (Seattle permits vs county year built, 4,522 lots): median 1 in every size group
                 "king": {"1": 1, "2-4": 1, "5-49": 1, "50+": 1},
                 # Cook County: earliest year built across Assessor sheets trails permits by about a year (Chicago helper)
                 "cook": {"1": 1, "2-4": 1, "5-49": 1, "50+": 1}}


def permit_year_est(E: pd.DataFrame, county: str = "la") -> pd.Series:
    lag = LAG_BY_COUNTY.get(county, LAG_BY_SIZE)
    size = pd.cut(E.homes, [0, 1, 4, 49, np.inf], labels=list(lag)).astype(str)
    est = E.completed_year - size.map(lag).astype(float)
    return E.permit_year.where(E.permit_year.notna(), est)


if __name__ == "__main__":
    main()
