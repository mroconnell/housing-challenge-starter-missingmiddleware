"""Scripted big-lot check for the TOD station model, rules R1-R4 (docs/tod/SCRIPTED_BIG_LOT_CHECK_PLAN.md, plan v3; its
"Audit fixes (v3)" section is binding).

It replaces the AI-helper rows of reference/tod_hand_check_corrections.csv (owner ruling: those labels are not used in
counted results). New York and Philadelphia keep their own scripted rule rows (scripts/build_tod_hand_check_rules.py),
which are applied from the same file as before; R1-R4 do not run there.

Scope (audit fix 4): every lot whose raw new homes in a window are 100+, in every place and every role (reform,
comparison, and the lots the fake-stops test draws from, since all read run_tod_station_model.event_windows). A rule
only changes records counted in such a lot-window.

    R1 not homes      the lot's property use/class code is on the place's cited list (reference/tod_r1_not_homes_codes.csv,
                      one line per code with its dictionary): the lot's homes in that window count 0.
    R2 same building  a permit-only record and a completion-only record, units equal within 1%, years within 2, lots
                      within 150 m: one-to-one, nearest pair first. The earlier record is kept; the later counts 0.
    R3 re-issued      permit records on the same lot (= the same parcel in the lot table) with the same unit count (20+)
                      1 to 4 years after the last kept one: the later permit counts 0 (as Philadelphia's phl_reissued).
    R4 over the file  2+ permit records in the lot-window whose total is over 1.5 x the property file's unit count: the
                      window is capped at that count. Runs only where the property file's vintage is later than the
                      window's end plus the place's completion lag; elsewhere R4 does not run and the log says so.

Rules run in that order; each sees what the earlier ones left. Where a place lacks the field a rule needs, the rule
does not run there and the log says why. Nothing here holds parcel ids, owners or addresses; the log has counts only.

The old behaviour (every hand-check row, AI-helper labels included) is kept behind
AI_HELPER_ROWS_NOT_FOR_COUNTED_RESULTS (or the environment variable of the same name set to 1). It is NOT for counted
results.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from missing_middleware.paths import RAW, REFERENCE

# --------------------------------------------------------------------------------------------------------------------
# Thresholds. These are CONVENTIONS fixed in the plan before the run (audit fix 5), not estimates; do not tune them.
# --------------------------------------------------------------------------------------------------------------------
CONVENTION_BIG_LOT_MIN_HOMES = 100        # lots in scope: 100+ new homes in a window
CONVENTION_R2_UNITS_REL_TOL = 0.01        # R2: unit counts equal within 1%
CONVENTION_R2_MAX_YEARS = 2               # R2: years within 2
CONVENTION_R2_MAX_DIST_M = 150.0          # R2: lots within 150 m
CONVENTION_R3_MIN_UNITS = 20              # R3: 20+ units
CONVENTION_R3_YEARS = (1, 4)              # R3: permitted again 1 to 4 years later
CONVENTION_R4_FACTOR = 1.5                # R4: over 1.5 x the property file's unit count

RULES = ("R1", "R2", "R3", "R4")
R1_CODES = REFERENCE / "tod_r1_not_homes_codes.csv"
HAND_CHECK = REFERENCE / "tod_hand_check_corrections.csv"
HAND_CHECK_EVIDENCE = REFERENCE / "tod_hand_check_evidence.csv"
SCRIPTED_RULE_PREFIXES = ("nyc_", "phl_")  # cases whose committed rows are all scripted rule rows

ENV_FLAG = "AI_HELPER_ROWS_NOT_FOR_COUNTED_RESULTS"
# NOT FOR COUNTED RESULTS: apply every row of reference/tod_hand_check_corrections.csv (AI-helper labels included)
AI_HELPER_ROWS_NOT_FOR_COUNTED_RESULTS = os.environ.get(ENV_FLAG) == "1"


def legacy_on(flag: bool | None = None) -> bool:
    on = AI_HELPER_ROWS_NOT_FOR_COUNTED_RESULTS if flag is None else bool(flag)
    if on:
        print("[NOT FOR COUNTED RESULTS] big-lot check: AI-helper hand-check rows applied "
              "(reference/tod_hand_check_corrections.csv, all rows)", file=sys.stderr, flush=True)
    return on


def place_of(case: str) -> str | None:
    """The property-file place whose R1 list applies to a case."""
    if case.startswith(("seattle_", "bellevue_")):
        return "king"
    if case.startswith("chicago_"):
        return "cook"
    return {"denver_2018": "denver", "charlotte_2019": "mecklenburg", "portland_2020": "multnomah",
            "slc_2010": "salt_lake"}.get(case)


def r1_values(place: str | None) -> set[str] | None:
    """The place's cited lot-use values; None when the place has no list (not in scope, or flagged)."""
    if place is None or not R1_CODES.exists():
        return None
    t = pd.read_csv(R1_CODES, dtype=str, keep_default_na=False)
    t = t[(t.place == place) & (t.status == "cited") & (t.lot_use_value != "")]
    return set(t.lot_use_value) or None


def r1_status(place: str | None) -> str:
    if place is None:
        return "no R1 list for this place (not in the plan's code-list set)"
    if not R1_CODES.exists():
        return "code list file missing"
    t = pd.read_csv(R1_CODES, dtype=str, keep_default_na=False)
    t = t[t.place == place]
    if t.empty:
        return "no R1 list for this place"
    if (t.status == "cited").any():
        return f"{int((t.status == 'cited').sum())} cited codes"
    return t.status.iloc[0]


# Property-file unit counts for R4. Vintage: the year BEFORE the raw file's access year (convention: a live current-roll
# layer is taken to reflect at least the previous year's roll). Completion lag: the place's largest lag in
# run_tod_station_model.LAG_BY_COUNTY (default LAG_BY_SIZE), i.e. the 50+ home group.
R4_SOURCES = {
    "denver_2018": {"file": RAW / "tod_radius_programs" / "denver" / "manifest.json", "key": "parcels_citywide.csv",
                    "loader": "denver_lots", "field": "units_now (TOT_UNITS, cleaned as the builder does)"},
    "portland_2020": {"file": RAW / "tod_radius_programs" / "portland" / "manifest.json", "key": "taxlots.csv",
                      "loader": "portland_lots", "field": "units_now (taxlot UNITS)"},
}


def r4_vintage(case: str) -> int | None:
    import json
    s = R4_SOURCES.get(case)
    if s is None or not s["file"].exists():
        return None
    acc = json.loads(s["file"].read_text())[s["key"]]["accessed"]
    return int(acc[:4]) - 1


def property_units(case: str, lots_xy: pd.DataFrame) -> tuple[pd.Series | None, str]:
    """Property-file unit count per lot (index = lot table index), re-derived from the raw parcel file with the
    builder's own loader (scripts/station_cases/cluster_west.py, read only) and aligned on the builder's row order;
    every lot's point must match to 1 cm, else R4 does not run."""
    s = R4_SOURCES.get(case)
    if s is None:
        return None, "no property-file unit count for this place (homes come from the property file itself, or the file has none)"
    if lots_xy is None or not {"x", "y"} <= set(lots_xy.columns):
        return None, "lot points not available"
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
        from station_cases import cluster_west as CW
        L = CW.denver_lots({}) if s["loader"] == "denver_lots" else CW.portland_lots()
        poly = CW.coverage_poly(case)
        L = L[poly.within_buffer(L.x.values, L.y.values, 2000.0)].reset_index(drop=True)
    except (OSError, ImportError, KeyError) as e:
        return None, f"property file not readable ({type(e).__name__})"
    idx = lots_xy.index
    if not idx.isin(L.index).all():
        return None, "lot table rows do not align with the property file"
    d = np.hypot(L.x.values[idx] - lots_xy.x.values, L.y.values[idx] - lots_xy.y.values)
    if not (d < 0.01).all():
        return None, "lot table points do not match the property file"
    u = pd.to_numeric(L.units_now, errors="coerce").values[idx]
    return pd.Series(u, index=idx, dtype=float), "ok"


_TRAITS: dict = {}     # (case, src, lot file mtime, need_units) -> traits; R4's property file takes ~15 s to read


def case_traits(case: str, src: Path, need_units: bool = True) -> dict:
    """What R1, R2 and R4 read for a case's lot table in src: R1 flag per lot, lot points, property units (cached per
    lot file)."""
    f = src / f"lots_{case}.parquet"
    if not f.exists():
        return {"place": place_of(case)}
    key = (case, str(src), f.stat().st_mtime_ns, need_units)
    if key not in _TRAITS:
        _TRAITS[key] = _case_traits(case, src, need_units)
    return _TRAITS[key]


def _case_traits(case: str, src: Path, need_units: bool) -> dict:
    f = src / f"lots_{case}.parquet"
    out: dict = {"place": place_of(case)}
    import pyarrow.parquet as pq
    cols = set(pq.read_schema(f).names)
    want = [c for c in ("use", "x", "y") if c in cols]
    L = pd.read_parquet(f, columns=want) if want else None
    vals = r1_values(out["place"])
    if L is not None and "use" in L and vals is not None:
        out["r1_not_homes"] = L.use.astype(str).str.strip().isin(vals)
    if L is not None and {"x", "y"} <= set(L.columns):
        out["xy"] = L[["x", "y"]]
    if need_units and case in R4_SOURCES:
        out["units"], out["units_status"] = property_units(case, out.get("xy"))
        out["vintage"] = r4_vintage(case)
    return out


def _window_of(yr: pd.Series, cfg: dict) -> pd.Series:
    w = pd.Series(None, index=yr.index, dtype=object)
    for k in ("before", "after"):
        a, b = cfg[k]
        w[yr.between(a, b)] = k
    return w


def check(case: str, E: pd.DataFrame, yr: pd.Series, cfg: dict, traits: dict, lag: int = 0) -> tuple[pd.DataFrame, list[dict]]:
    """Apply R1-R4 to the case's events (E, already filtered as the station model filters them; yr = the year used for
    windows). Returns (rows, log): rows = one per lot and window whose total changed (lot_index, window, class,
    homes_recorded, homes_corrected, rule), in the shape of the hand-check rows; log = one dict per rule and window."""
    orig = E.index.to_numpy()                 # the events file's own row labels (for traits["r2_capture"])
    E = E.reset_index(drop=True)
    E["_yr"] = np.asarray(yr, dtype=float)
    E["_w"] = _window_of(E["_yr"], cfg).values
    E["_h"] = E.homes.astype(float).values
    raw = E[E._w.notna()].groupby(["lot_index", "_w"]).homes.sum()
    big = set(raw[raw >= CONVENTION_BIG_LOT_MIN_HOMES].index)
    E["_scope"] = [(l, w) in big for l, w in zip(E.lot_index, E._w)]
    changed = {}                 # (lot, window) -> rules that changed it
    log = []

    def note(rule, ran, reason, mask_before, h_before):
        for w in ("before", "after"):
            m = (E._w == w).values
            diff = h_before[m] - E._h.values[m]
            lots = set(E.lot_index.values[m][diff > 0])
            for lot in lots:
                changed.setdefault((lot, w), []).append(rule)
            log.append({"case": case, "rule": rule, "window": w, "ran": ran, "reason": reason,
                        "lots_in_scope": sum(1 for k in big if k[1] == w),
                        "lots_changed": len(lots), "homes_removed": float(diff.sum())})

    pid = E.permit_year.notna() if "permit_year" in E else pd.Series(False, index=E.index)
    cid = E.completed_year.notna() if "completed_year" in E else pd.Series(False, index=E.index)
    both = E["match"].eq("both") if "match" in E else pd.Series(False, index=E.index)
    permit_rec = (pid & (~cid | both)).values          # records from a permit file
    permit_only = (pid & ~cid).values
    compl_only = (cid & ~pid).values

    # R1 not homes
    h0 = E._h.values.copy()
    flag = traits.get("r1_not_homes")
    if flag is None:
        note("R1", False, r1_status(traits.get("place")) if "place" in traits else "no lot use field", None, h0)
    else:
        nh = E.lot_index.map(flag).fillna(False).astype(bool).values & E._scope.values
        E.loc[nh, "_h"] = 0.0
        note("R1", True, r1_status(traits.get("place")), nh, h0)

    # R2 same building, two records (permit-only vs completion-only)
    h0 = E._h.values.copy()
    xy = traits.get("xy")
    if not (permit_only.any() and compl_only.any()):
        note("R2", False, "no permit-only and completion-only records side by side (one record type counted)", None, h0)
    elif "r2_zeroed" in E:
        # rehosted fallback copy (missing_middleware/tod/rehosted_fallback.py): the events R2 zeroed on the counted
        # table, stored at build time because the copy carries no lot points; applied at R2's place in the rule order
        E.loc[E["r2_zeroed"].fillna(False).astype(bool).values, "_h"] = 0.0
        note("R2", True, "ok", None, h0)
    elif xy is None:
        note("R2", False, "lot points not available", None, h0)
    else:
        from scipy.spatial import cKDTree
        pi_ = np.where(permit_only & (E._h > 0).values)[0]
        ci_ = np.where(compl_only & (E._h > 0).values)[0]
        lot, h, py, cy, sc = E.lot_index.values, E._h.values, E.permit_year.values, E.completed_year.values, E._scope.values
        pxy = xy.loc[lot[pi_]].values
        cxy = xy.loc[lot[ci_]].values
        pairs = cKDTree(pxy).query_ball_point(cxy, CONVENTION_R2_MAX_DIST_M) if len(pi_) and len(ci_) else []
        cand = []
        for j, ii in enumerate(pairs):
            c = ci_[j]
            for i in ii:
                p = pi_[i]
                if abs(h[p] - h[c]) > CONVENTION_R2_UNITS_REL_TOL * max(h[p], h[c]):
                    continue
                if abs(cy[c] - py[p]) > CONVENTION_R2_MAX_YEARS:
                    continue
                later = c if cy[c] >= py[p] else p          # tie: the permit counts as the earlier record
                if not sc[later]:
                    continue
                cand.append((float(np.hypot(*(pxy[i] - cxy[j]))), abs(cy[c] - py[p]), p, c, later))
        used = set()
        cap = traits.get("r2_capture")
        for d, _, p, c, later in sorted(cand):
            if p in used or c in used:
                continue
            used |= {p, c}
            E.at[later, "_h"] = 0.0
            if cap is not None:
                cap.append(orig[later])
        note("R2", True, "ok", None, h0)

    # R3 re-issued permit, same lot (parcel)
    h0 = E._h.values.copy()
    if not permit_rec.any():
        note("R3", False, "no permit records", None, h0)
    else:
        J = E[permit_rec & (E._h >= CONVENTION_R3_MIN_UNITS).values].sort_values(["lot_index", "permit_year"], kind="stable")
        for _, g in J.groupby(["lot_index", "_h"]):
            y0 = None
            for i, y in zip(g.index, g.permit_year):
                if y0 is not None and CONVENTION_R3_YEARS[0] <= y - y0 <= CONVENTION_R3_YEARS[1]:
                    if E.at[i, "_scope"]:
                        E.at[i, "_h"] = 0.0
                else:
                    y0 = y
        note("R3", True, "ok", None, h0)

    # R4 more units than the building
    h0 = E._h.values.copy()
    units, vint = traits.get("units"), traits.get("vintage")
    if units is None:
        reason = traits.get("units_status", "no property-file unit count for this place")
        note("R4", False, reason, None, h0)
    else:
        for w in ("before", "after"):
            end = cfg[w][1]
            m = (E._w == w).values
            if vint is None or not vint > end + lag:
                diff = np.zeros(m.sum())
                log.append({"case": case, "rule": "R4", "window": w, "ran": False,
                            "reason": f"property file vintage {vint} not later than window end {end} + lag {lag}",
                            "lots_in_scope": sum(1 for k in big if k[1] == w), "lots_changed": 0, "homes_removed": 0.0})
                continue
            S = E[m & E._scope.values]
            lots = set()
            for lot, g in S.groupby("lot_index"):
                u = units.get(lot, np.nan)
                if not (u == u) or u <= 0:
                    continue
                if (permit_rec[E.index.get_indexer(g.index)] & (g._h > 0).values).sum() < 2:
                    continue
                tot = g._h.sum()
                if tot > CONVENTION_R4_FACTOR * u:
                    E.loc[g.index, "_h"] = g._h * (u / tot)
                    lots.add(lot)
                    changed.setdefault((lot, w), []).append("R4")
            diff = h0[m] - E._h.values[m]
            log.append({"case": case, "rule": "R4", "window": w, "ran": True,
                        "reason": f"ok (vintage {vint} > {end} + lag {lag})",
                        "lots_in_scope": sum(1 for k in big if k[1] == w), "lots_changed": len(lots),
                        "homes_removed": float(diff.sum())})

    new = E[E._w.notna()].groupby(["lot_index", "_w"])._h.sum()
    rows = []
    for (lot, w), rules in sorted(changed.items(), key=lambda t: (str(t[0][0]), t[0][1])):
        rec, cor = float(raw.get((lot, w), 0.0)), round(float(new.get((lot, w), 0.0)), 6)   # R4 scaling: no float dust
        if rec != cor:
            rows.append({"case": case, "lot_index": lot, "window": w, "class": "duplicate" if cor == 0 else "wrong count",
                         "homes_recorded": rec, "homes_corrected": cor, "rule": "+".join(dict.fromkeys(rules))})
    H = pd.DataFrame(rows, columns=["case", "lot_index", "window", "class", "homes_recorded", "homes_corrected", "rule"])
    return H, log


def scripted_rule_rows(case: str, path: Path | None = None, evidence: Path | None = None) -> pd.DataFrame:
    """New York and Philadelphia scripted rule rows from the committed file. Only rows whose evidence_kind starts with
    "rule " are applied (audit 2026-12-11): the 43 Philadelphia before-window rows marked "permit records" were set by
    an AI helper, not a rule, so they are left out of counted results (pre-registered before any effect). Stops with an
    error when either file is missing, so a rebuild cannot silently drop the rule rows."""
    path = HAND_CHECK if path is None else path
    evidence = HAND_CHECK_EVIDENCE if evidence is None else evidence
    for f in (path, evidence):
        if not f.exists():
            raise FileNotFoundError(f"{f} is missing; the New York and Philadelphia rule rows are required "
                                    "(see docs/REBUILD.md)")
    H = pd.read_csv(path)
    if not case.startswith(SCRIPTED_RULE_PREFIXES):
        return H.iloc[0:0]
    k = ["case", "lot_index", "window", "class"]
    E = pd.read_csv(evidence)[k + ["evidence_kind"]]
    H = H[(H["case"] == case) & H["class"].isin(["wrong count", "duplicate"])].merge(E, on=k, how="left")
    H = H[H["evidence_kind"].fillna("").str.startswith("rule ")]
    return H.drop(columns="evidence_kind")


def summary(logs: list[dict]) -> pd.DataFrame:
    return pd.DataFrame(logs, columns=["case", "rule", "window", "ran", "reason", "lots_in_scope", "lots_changed",
                                       "homes_removed"])
