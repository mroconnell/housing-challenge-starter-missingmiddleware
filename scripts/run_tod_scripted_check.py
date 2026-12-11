"""Scripted big-lot check R1-R4 (docs/tod/SCRIPTED_BIG_LOT_CHECK_PLAN.md v3): per-rule log and pass check.

Runs the check exactly as the station model applies it (run_tod_station_model.counted_events + big_lot_rows, permit_est
dates) on every case: the training places in data/processed/tod_station_area/, the candidates (Seattle Roosevelt, San
Francisco) in its candidates/ folder, and New York and Philadelphia (their own scripted rule rows; R1-R4 do not run
there). Charlotte is also run on its licensed fallback copy, which must give the same log as the counted tables.

Writes reference/tod_scripted_check_summary.csv: by case, rule and window, whether the rule ran (and why not), the lots
in scope (100+ new homes in the window), the lots changed and the homes removed. No lot rows, no ids. No effect, rate
or reform-minus-comparison figure is computed.

Pass check (plan, set before the run): the whole check is run twice and the two logs must be identical.

    uv run --all-extras python scripts/run_tod_scripted_check.py [--no-write]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from missing_middleware.paths import REFERENCE  # noqa: E402

SUMMARY = REFERENCE / "tod_scripted_check_summary.csv"


def cases() -> list[tuple[str, Path]]:
    import run_tod_station_model as SM
    out = []
    for src in (SM.OUT, SM.CANDIDATES):
        for f in sorted(src.glob("events_*.parquet")):
            case = f.stem.removeprefix("events_")
            if (src / f"lots_{case}.parquet").exists():
                out.append((case, src))
    return out


def run_once() -> tuple[pd.DataFrame, pd.DataFrame]:
    """(log of every rule, window and case; lots changed per case by the rules, as (case, lot_index, window, rule))."""
    import run_tod_station_model as SM
    from missing_middleware.tod import big_lot_check as BL
    logs, rows = [], []
    for case, src in cases():
        if case.startswith(BL.SCRIPTED_RULE_PREFIXES):
            lg = []
            SM.big_lot_rows(case, None, None, None, src, None, lg)
        else:
            cfg = SM.cfg_of(case)
            E, yr = SM.counted_events(case, "permit_est", src)
            lg = []
            H = SM.big_lot_rows(case, E, yr, cfg, src, None, lg)
            rows.append(H[["case", "lot_index", "window", "rule"]])
        for r in lg:
            r["source"] = "counted tables" if src == SM.OUT else "candidates"
        logs += lg
    # Charlotte on the licensed fallback copy (must match the counted tables)
    from missing_middleware.tod import charlotte_fallback as CF
    L, E0, traits = CF.load()
    E, yr = SM.counted_events(CF.CASE, "permit_est", SM.OUT, E0)
    lg = []
    SM.big_lot_rows(CF.CASE, E, yr, SM.cfg_of(CF.CASE), SM.OUT, traits, lg)
    for r in lg:
        r["source"] = "fallback copy"
    logs += lg
    S = BL.summary(logs).assign(source=[r["source"] for r in logs])
    R = pd.concat(rows, ignore_index=True) if rows else pd.DataFrame(columns=["case", "lot_index", "window", "rule"])
    return S, R


def ai_helper_lots() -> pd.Series:
    """Lots per case that the AI-helper rows changed (wrong count or duplicate; New York / Philadelphia rule rows left
    out). Lot counts only."""
    H = pd.read_csv(REFERENCE / "tod_hand_check_corrections.csv")
    H = H[H["class"].isin(["wrong count", "duplicate"]) & ~H.case.str.startswith(("nyc_", "phl_"))]
    return H.drop_duplicates(["case", "lot_index"]).groupby("case").size()


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-write", action="store_true")
    a = ap.parse_args(argv)
    from missing_middleware.tod import big_lot_check as BL
    S1, R1 = run_once()
    BL._TRAITS.clear()                 # the second run re-reads every input
    S2, R2 = run_once()
    same = S1.equals(S2) and R1.equals(R2)
    print(f"pass check (two runs identical): {'PASS' if same else 'FAIL'}")
    clt = S1[S1.case == "charlotte_2019"]
    a_, b_ = (clt[clt.source == s].drop(columns="source").reset_index(drop=True) for s in ("counted tables", "fallback copy"))
    print(f"Charlotte counted tables vs fallback copy, same log: {'yes' if a_.equals(b_) else 'NO'}")
    pd.set_option("display.width", 220)
    main_ = S1[S1.source != "fallback copy"]
    single = main_[~main_.case.str.startswith(("nyc_", "phl_"))]
    print("\nWhere each rule ran (lots in scope / lots changed, by window; reason if not run):")
    for case, g in single.groupby("case"):
        parts = []
        for rule, gr in g.groupby("rule"):
            if gr.ran.any():
                parts.append(f"{rule}: " + ", ".join(f"{w} {int(x.lots_changed)}/{int(x.lots_in_scope)}" + ("" if x.ran else " (not run)")
                                                       for w, x in gr.set_index("window").iterrows()))
            else:
                parts.append(f"{rule}: not run ({gr.reason.iloc[0]})")
        print(f"  {case}\n    " + "\n    ".join(parts))
    print(f"  New York and Philadelphia ({main_.case.str.startswith(('nyc_', 'phl_')).groupby(main_.case).any().sum()} "
          f"cases): own scripted rules; R1-R4 not run")
    ai = ai_helper_lots()
    rr = R1.drop_duplicates(["case", "lot_index"]).groupby("case").size()
    side = pd.DataFrame({"ai_helper_row_lots": ai, "r1_r4_lots": rr}).fillna(0).astype(int)
    side.index.name = "case"
    print("\nLots changed, AI-helper rows vs scripted rules R1-R4 (lot counts only):")
    print(side.to_string())
    if not a.no_write and same:
        S1.to_csv(SUMMARY, index=False)
        print(f"\nwrote {SUMMARY.relative_to(ROOT)} ({len(S1)} rows)")


if __name__ == "__main__":
    main()
