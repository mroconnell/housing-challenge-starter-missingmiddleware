"""TOD study-set counted run of 2026-12-11 (docs/tod/STUDY_SET_RUN_2026-12-11.md). Research outputs only: nothing the
tool reads is written.

Sets (every figure also in tool units: extra homes near stops, Wisconsin, Years 1-5 = effect per 100 lot acres a year
x 4,874.1 / 100 x 5 x 1.2269, the central's factor read from reference/tod_optiond_line.csv):
    set1  PRIMARY: the 11 original places (Seattle Mount Baker and Othello two slots, as locked); counted path: R1-R4,
          no AI-helper rows, New York / Philadelphia rule rows only; Austin from the city land-use swap
          (run_tod_station_model.AUSTIN_SRC); Charlotte from its live counted tables.
    set2  set1 without Charlotte (CC BY-NC-SA).
    set3  POST HOC: set1 plus Seattle Roosevelt 2012 and San Francisco Balboa Park 2009 / Glen Park 2012. Seattle (3
          cases) and San Francisco (2 cases) are ONE place each: one place effect = mean of its cases, one unit in
          leave-one-out and one slot in the fake draws. San Francisco primary build: shared-station rule OFF (Santa
          Rosa kept in both cases; owner 2026-12-11 20:58 UTC, before the run): candidates/variants/*__santarosa_in.

Fake stops: run_tod_fake_stops.fake_sets (shared city draw primary; --independent-draws former method, post hoc),
10,000 sets, seed 20261207. Fake slots follow each set's places.

    uv run --all-extras python scripts/run_tod_study_set_2026_12_11.py prep        # cases + effects (pickled)
    uv run --all-extras python scripts/run_tod_study_set_2026_12_11.py fakes JOB   # one fake job (see JOBS)
    uv run --all-extras python scripts/run_tod_study_set_2026_12_11.py report      # CSVs in reference/

Post hoc copies (owner 2026-12-14, "rehost the post hoc"): Seattle Roosevelt (candidates/) and both San Francisco
cases (candidates/variants/*__santarosa_in) read their rehosted copy (missing_middleware.tod.rehosted_fallback, under
the source's own licence) when their counted tables are missing or unreadable, or with --use-fallback. Each use prints
a [FALLBACK] line and writes a dated 'saved copy' row to reference/fetch_status.csv. A copy has no stop ids, so it gives
the case's central (effect per 100 acres a year, same formula on the group totals) but no fake draw: the set 3 fake
jobs refuse to run on copies and the report keeps the last counted fake-stops range, with its file date.

    uv run --all-extras python scripts/run_tod_study_set_2026_12_11.py prep --use-fallback

Pickles and symlink folders go to data/processed/tod_station_area/run_2026-12-11/ (new folder; nothing under data/
is overwritten). No parcel ids, owners or addresses are written to reference/.
"""
from __future__ import annotations

import argparse
import pickle
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from missing_middleware.paths import REFERENCE  # noqa: E402

import run_tod_fake_stops as F  # noqa: E402
import run_tod_station_model as M  # noqa: E402
from missing_middleware.tod import big_lot_check as BL  # noqa: E402
from missing_middleware.tod import rehosted_fallback as RF  # noqa: E402

RUN = M.OUT / "run_2026-12-11"
WORK = RUN / "work"
PFX = "tod_run_2026-12-11_"
BAND = "0-1/4"
LOCK_MEAN, LOCK_HOMES = 33.5373, 10_028
SF = ("sf_balboa_park_2009", "sf_glen_park_2012")
ROOS = "seattle_roosevelt_2012"
SEA2 = F.SEATTLE
CLT = "charlotte_2019"
AUS = "austin_2009"
VAR = M.CANDIDATES / "variants"
NC_LABEL = "Charlotte data CC BY-NC-SA 4.0 (non-commercial, share-alike)"
POST_HOC = (ROOS,) + SF
USE_FALLBACK = False        # --use-fallback: the post hoc cases read their rehosted copies
COPIED: dict = {}           # case -> reason its rehosted copy was read (one [FALLBACK] line and fetch-status row each)


def factor() -> float:
    od = pd.read_csv(REFERENCE / "tod_optiond_line.csv").set_index("line").loc["optiond_average"]
    return float(od.wi_acres_quarter) / 100 * 5 * float(od.statewide_scale)


FAC = factor()


# --------------------------------------------------------------------------------------------- source folders
def link_dir(name: str, files: dict) -> Path:
    """A folder of symlinks with the standard lots_/events_<case> names (new files only; existing links checked)."""
    d = RUN / name
    d.mkdir(parents=True, exist_ok=True)
    for dst, target in files.items():
        p = d / dst
        if p.is_symlink() or p.exists():
            assert p.resolve() == Path(target).resolve(), (p, target)
            continue
        assert Path(target).exists(), target
        p.symlink_to(Path(target).resolve())
    return d


def sf_dir(tag: str) -> Path:
    """San Francisco build: tag '__santarosa_in' (PRIMARY, shared-station rule off), '' (rule on: the candidates
    folder's main files), '__no_churchst__santarosa_in', '__nearest_only__santarosa_in'."""
    files = {}
    for c in SF:
        for k in ("lots", "events"):
            files[f"{k}_{c}.parquet"] = (M.CANDIDATES if tag == "" else VAR) / f"{k}_{c}{tag}.parquet"
    return link_dir("sf" + (tag or "__shared_station_rule_on"), files)


def austin_fullcity_dir() -> Path:
    v = M.AUSTIN_SWAP / "variants"
    return link_dir("austin_fullcity", {f"{k}_{AUS}.parquet": v / f"{k}_{AUS}__fullcity.parquet" for k in ("lots", "events")})


# --------------------------------------------------------------------------------------------- stops and cases
_T: pd.DataFrame | None = None


def stop_table() -> pd.DataFrame:
    """reference/tod_stop_table.csv (lat/lon) plus San Francisco stations (cluster_sf: stop_id = position in
    run_tod_sf_candidates_check.sf_stations(), the same list for both cases; x/y in EPSG 5070 metres)."""
    global _T
    if _T is None:
        T = pd.read_csv(REFERENCE / "tod_stop_table.csv", usecols=["case", "role", "stop_id", "stop_key", "lat", "lon"],
                        low_memory=False)
        rows = []
        try:
            from station_cases import cluster_sf as S
            st = S.K.sf_stations()
        except Exception as e:  # noqa: BLE001 - only the San Francisco counted cases need these stations
            print(f"San Francisco stations not available ({type(e).__name__}); SF cases need their rehosted copies",
                  flush=True)
            st = pd.DataFrame(columns=["x", "y"])
        for c in SF:
            for i, r in st.iterrows():
                rows.append({"case": c, "stop_id": i, "stop_key": f"San Francisco|{r.x:.0f}|{r.y:.0f}", "x": r.x, "y": r.y})
        _T = pd.concat([T, pd.DataFrame(rows)], ignore_index=True)
    return _T


def load_case(case: str, src: Path, place: str, reform_xy: dict) -> F.Case:
    """run_tod_fake_stops.load for one case from src (same columns, filters and window totals), with place given.
    reform_xy: place -> list of real reform stop points used for the spillover screen."""
    T = stop_table()
    D = pd.read_parquet(src / f"lots_{case}.parquet", columns=["group", "band", "stop_id", "homes_existing",
                                                                 "homes_before_win", "homes_after_win", "in_reform_area",
                                                                 "implausible", "acres_land"])
    if (src / f"events_{case}.parquet").exists():
        D = M.event_windows(case, D, "permit_est", src)
    D = D[~D.implausible.fillna(False) & (D.band == BAND)]
    yb, ya = M.windows(case)
    g = D.groupby("stop_id").agg(group=("group", "first"), a=("homes_after_win", "sum"), b=("homes_before_win", "sum"),
                                 ac=("acres_land", "sum"), e=("homes_existing", "sum"))
    g["d"] = g.a / ya - g.b / yb
    t = T[T.case == case].set_index("stop_id")
    missing = set(g.index) - set(t.index)
    assert not missing, f"{case}: lot-table stop ids not in the stop table: {sorted(missing)[:10]}"
    near = set()
    pts = reform_xy.get(place, [])
    comp_ids = set(g.index[g.group == "comparison"])
    for sid in comp_ids:
        r = t.loc[sid]
        if case in SF:
            dm = min((np.hypot(r.x - x, r.y - y) for kind, x, y in pts if kind == "xy"), default=np.inf)
        else:
            ll = [(a, b) for kind, a, b in pts if kind == "ll"]
            dm = F.haversine(r.lat, r.lon, np.array([a for a, _ in ll]), np.array([b for _, b in ll])).min() if ll else np.inf
        if dm <= F.SPILL_M:
            near.add(sid)
    return F.Case(case, place, g[g.group == "reform"], g[g.group == "comparison"], near, t.stop_key.to_dict())


def fallback_reason(case: str) -> str | None:
    """Why a post hoc case reads its rehosted copy (None = read the counted tables): --use-fallback, or its counted
    tables (rehosted_fallback.counted_files: candidates/ for Roosevelt, candidates/variants/*__santarosa_in for San
    Francisco) missing or unreadable. Only the post hoc cases; the originals keep run_tod_station_model's own switch."""
    if case not in POST_HOC:
        return None
    if USE_FALLBACK:
        return "--use-fallback passed"
    lf, ef = RF.counted_files(case)
    if not (lf.exists() and ef.exists()):
        return "counted tables from the live fetch and build are missing"
    try:
        pd.read_parquet(lf, columns=["band"])
        pd.read_parquet(ef, columns=["lot_index"])
    except Exception as e:  # noqa: BLE001 - any unreadable counted file sends the case to its copy
        return f"counted tables unreadable ({type(e).__name__})"
    return None


def copy_case(case: str, place: str, reason: str) -> F.Case:
    """A post hoc case from its rehosted copy: the same window totals and big-lot check as load_case (the copy carries
    the check's inputs), the same filters, then one row per group instead of one per stop (the copy has no stop ids).
    The effect formula only sums the groups, so the case's effect is the counted one; the fake draws cannot run on it."""
    L, E, T = RF.load(case)
    if case not in COPIED:
        RF.log_used(case, reason, used_by="scripts/run_tod_study_set_2026_12_11.py")
        COPIED[case] = reason
    D = M.event_windows(case, L, "permit_est", E=E, traits=T)
    D = D[~D.implausible.fillna(False) & (D.band == BAND)]
    yb, ya = M.windows(case)
    g = D.groupby("group").agg(a=("homes_after_win", "sum"), b=("homes_before_win", "sum"), ac=("acres_land", "sum"),
                               e=("homes_existing", "sum"))
    g["d"] = g.a / ya - g.b / yb
    g.insert(0, "group", g.index)
    g.index = [f"copy:{x}" for x in g.index]
    c = F.Case(case, place, g[g.group == "reform"], g[g.group == "comparison"], set(), {})
    c.from_copy = reason
    return c


def copied_cases(cases: dict) -> dict:
    """case -> reason, for the cases of a set read from a rehosted copy."""
    return {k: getattr(c, "from_copy") for k, c in cases.items() if getattr(c, "from_copy", None)}


def post_hoc_lots(case: str, counted: Path) -> Path:
    """The lot table of a post hoc case: its copy when the case falls back, else the counted file."""
    return RF.files(case)[0] if fallback_reason(case) else counted


def sf_source() -> Path:
    """The SF primary build folder; the SF copies' folder when a counted SF file is missing (those cases fall back)."""
    if any(fallback_reason(c) for c in SF) and not all(f.exists() for c in SF for f in RF.counted_files(c)):
        return RF.folder(SF[0])
    return sf_dir("__santarosa_in")


def reform_points(case_src: dict, place_of: dict) -> dict:
    """place -> real reform stop points of every case in the place (stop table roles; SF: stations holding reform
    lots in the case's lot table, any band)."""
    T = stop_table()
    out: dict = {}
    for case, src in case_src.items():
        p = place_of[case]
        if case in SF:
            L = pd.read_parquet(src / f"lots_{case}.parquet", columns=["group", "stop_id"])
            ids = set(L.stop_id[L.group == "reform"])
            t = T[(T.case == case) & T.stop_id.isin(ids)]
            out.setdefault(p, []).extend(("xy", x, y) for x, y in zip(t.x, t.y))
        else:
            t = T[(T.case == case) & (T.role == "reform")]
            out.setdefault(p, []).extend(("ll", a, b) for a, b in zip(t.lat, t.lon))
    return out


def orig_cases(src: Path = M.OUT) -> list[str]:
    return sorted(f.stem.removeprefix("lots_") for f in src.glob("lots_*.parquet")
                  if M.city_of(f.stem.removeprefix("lots_")) in F.TRAIN)


def case_sources(austin: Path | None, sf: Path | None = None, roosevelt: bool = False) -> dict:
    """case -> folder. Originals from the counted folder; Austin from `austin` (None = counted folder, the old build)."""
    out = {c: M.OUT for c in orig_cases()}
    if austin is not None:
        out[AUS] = Path(austin)
    if roosevelt:
        out[ROOS] = M.CANDIDATES
    if sf is not None:
        for c in SF:
            out[c] = sf
    return out


def set_place(case: str, merged: bool) -> str:
    """Place of a case. merged=False: run_tod_fake_stops places (city_of; Seattle cases separate). merged=True (set 3):
    Seattle and San Francisco each one place."""
    if merged and case.startswith("seattle_"):
        return "Seattle"
    if case in SF:
        return "San Francisco"
    return M.city_of(case)


def load_cases(case_src: dict, merged: bool) -> dict:
    place_of = {c: set_place(c, merged) for c in case_src}
    copies = {c: r for c in case_src if (r := fallback_reason(c))}
    # spillover scope: set1 as run_tod_fake_stops.load (place = city_of: each Seattle case its own reform stops);
    # merged (set 3): all reform stops of the merged place. A San Francisco copy has no stop ids, so its reform points
    # are left out (they set only the SF comparison stops' spillover screen, which no copy has); Roosevelt's come from
    # the committed stop table, so they stay.
    rp = reform_points({c: s for c, s in case_src.items() if not (c in copies and c in SF)}, place_of)
    return {c: copy_case(c, place_of[c], copies[c]) if c in copies else load_case(c, s, place_of[c], rp)
            for c, s in case_src.items()}


# --------------------------------------------------------------------------------------------- big-lot check switches
_ORIG = {"scripted_rule_rows": BL.scripted_rule_rows, "big_lot_rows": M.big_lot_rows}


def all_nyphl_rows(case, path=None, evidence=None):
    """New York / Philadelphia: every committed row (the 43 AI-helper Philadelphia rows included), as before d1d65f8."""
    H = pd.read_csv(BL.HAND_CHECK)
    if not case.startswith(BL.SCRIPTED_RULE_PREFIXES):
        return H.iloc[0:0]
    return H[(H["case"] == case) & H["class"].isin(["wrong count", "duplicate"])]


def no_check_rows(case, E, yr, cfg, src=M.OUT, traits=None, log=None):
    return pd.DataFrame(columns=["case", "lot_index", "window", "class", "homes_recorded", "homes_corrected", "rule"])


def check_mode(mode: str) -> None:
    """counted (R1-R4 + NY/PHL rule rows only) | legacy (every hand-check row, AI-helper labels included: the
    2026-12-07 lock) | r14_all_nyphl (R1-R4 + every NY/PHL row incl. the 43) | none (no big-lot check at all)."""
    BL.AI_HELPER_ROWS_NOT_FOR_COUNTED_RESULTS = mode == "legacy"
    BL.scripted_rule_rows = all_nyphl_rows if mode == "r14_all_nyphl" else _ORIG["scripted_rule_rows"]
    M.big_lot_rows = no_check_rows if mode == "none" else _ORIG["big_lot_rows"]


# --------------------------------------------------------------------------------------------- effects
def place_effects(cases: dict) -> pd.Series:
    return F.real_by_place(cases)


def set1_units(rp: pd.Series) -> dict:
    """Leave-one-out units for set 1: Seattle (both cases) one unit, every other place its own."""
    u = {p: [p] for p in rp.index if p not in SEA2}
    u["Seattle (Mount Baker + Othello)"] = [p for p in SEA2 if p in rp.index]
    return u


def loo(rp: pd.Series, units: dict) -> pd.DataFrame:
    rows = [{"unit_left_out": k, "slots_left": len(rp) - len(v), "central_per_100_acres": rp.drop(v).mean()} for k, v in units.items()]
    D = pd.DataFrame(rows)
    D["central_wi_homes"] = D.central_per_100_acres * FAC
    return D


def prep() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    out = {}
    t0 = time.perf_counter()
    sfp = sf_source()
    # --- counted path
    check_mode("counted")
    src1 = case_sources(M.AUSTIN_SWAP)
    c1 = load_cases(src1, merged=False)
    # sanity: equal to run_tod_station_model.case_effects on the counted path with --austin-lots-dir
    M.AUSTIN_SRC = M.AUSTIN_SWAP
    st = M.case_effects("permit_est")
    st = st[(st.band == BAND) & st.city.isin(F.TRAIN)].set_index("case").effect_per_100_acres
    mine = pd.Series({k: c.real for k, c in c1.items()}).dropna()
    assert set(mine.index) == set(st.index), set(mine.index) ^ set(st.index)
    assert np.allclose(mine.sort_index().values, st.sort_index().values, atol=1e-9)
    # and equal to run_tod_fake_stops.load (stops, spillover screen, keys)
    ref = F.load()
    assert set(ref) == set(c1), set(ref) ^ set(c1)
    for k, r in ref.items():
        m = c1[k]
        assert r.place == m.place and r.near_reform == m.near_reform and r.keys == m.keys, k
        pd.testing.assert_frame_equal(r.reform, m.reform)
        pd.testing.assert_frame_equal(r.comp, m.comp)
    M.AUSTIN_SRC = None
    out["set1"] = c1
    out["set2"] = {k: v for k, v in c1.items() if k != CLT}
    src3 = case_sources(M.AUSTIN_SWAP, sfp, roosevelt=True)
    out["set3"] = load_cases(src3, merged=True)
    out["copies"] = copied_cases(out["set3"])
    # set 3 cross-check: originals' reals equal set 1's
    for k, c in c1.items():
        a, b = c.real, out["set3"][k].real
        assert (np.isnan(a) and np.isnan(b)) or abs(a - b) < 1e-9, k
    print(f"counted cases loaded {time.perf_counter() - t0:.0f}s", flush=True)
    # --- Charlotte: live counted tables vs the licensed fallback copy, identical?
    ce_live = M.case_effects("permit_est", M.OUT, only=CLT, use_fallback=False)
    ce_fb = M.case_effects("permit_est", M.OUT, only=CLT, use_fallback=True)
    cols = ["band", "effect_per_100_acres", "effect_raw", "reform_homes", "comparison_homes", "reform_new", "comparison_new"]
    a, b = ce_live[cols].reset_index(drop=True), ce_fb[cols].reset_index(drop=True)
    out["charlotte_fallback_check"] = {"identical": bool(np.allclose(a.drop(columns="band").values, b.drop(columns="band").values,
                                                                        rtol=0, atol=1e-9)),
                                       "max_abs_diff": float(np.abs(a.drop(columns="band").values - b.drop(columns="band").values).max()),
                                       "live": a, "fallback": b}
    print("charlotte fallback identical:", out["charlotte_fallback_check"]["identical"], flush=True)
    # --- change steps since the lock (set 1 central)
    steps = {}
    check_mode("legacy")
    steps["s0_lock_recomputed"] = place_effects(load_cases(case_sources(None), False))
    check_mode("r14_all_nyphl")
    steps["s1_r14_replace_ai_rows"] = place_effects(load_cases(case_sources(None), False))
    check_mode("counted")
    steps["s2_drop_43_phl_rows"] = place_effects(load_cases(case_sources(None), False))
    steps["s3_austin_swap"] = place_effects(c1)
    # Austin swap alone on the lock's check (order check)
    check_mode("legacy")
    steps["x_lock_plus_austin_swap_only"] = place_effects(load_cases(case_sources(M.AUSTIN_SWAP), False))
    out["steps"] = steps
    # --- no-check version (every correction off: R1-R4, NY/PHL rule rows and AI-helper rows)
    check_mode("none")
    out["nocheck_set1"] = load_cases(case_sources(M.AUSTIN_SWAP), False)
    out["nocheck_set1_oldaustin"] = place_effects(load_cases(case_sources(None), False))
    check_mode("counted")
    pickle.dump(out, open(WORK / "prep.pkl", "wb"))
    print(f"prep done {time.perf_counter() - t0:.0f}s")


def sensitivities() -> None:
    """Sensitivities on the counted path -> WORK/sens.pkl."""
    check_mode("counted")
    sens = {}
    # Austin full city: its extra comparison stop is not in the stop table, so the effect comes from case_effects
    E = M.case_effects("permit_est", austin_fullcity_dir(), only=AUS)
    sens["austin_fullcity_effect"] = float(E[E.band == BAND].effect_per_100_acres.iloc[0])
    for tag, name in (("", "sf_shared_station_rule_on"), ("__no_churchst__santarosa_in", "sf_church_st_dropped"),
                      ("__nearest_only__santarosa_in", "sf_nearest_station_only")):
        try:
            d = sf_dir(tag)
        except AssertionError as e:
            sens[name] = f"blocked: {e}"
            continue
        sens[name] = {c: float(M.case_effects("permit_est", d, only=c).query("band == @BAND").effect_per_100_acres.iloc[0])
                      for c in SF}
    ssr = RUN / "shared_station_rule"
    if ssr.exists() and len(list(ssr.glob("lots_*.parquet"))) >= 108:
        sens["originals_shared_station_rule"] = shared_rule_originals(ssr)
    else:
        sens["originals_shared_station_rule"] = "blocked: rebuilt tables missing"
    pickle.dump(sens, open(WORK / "sens.pkl", "wb"))
    print("sensitivities done")


def shared_rule_originals(ssr: Path) -> dict:
    """Shared-station rule on the original places (TOD_SHARED_STATION_RULE=1 builds of New York, Philadelphia and
    Seattle Mount Baker / Othello in run_2026-12-11/shared_station_rule). The New York / Philadelphia rule rows are keyed
    by the counted tables' lot_index; they are carried to the rebuilt tables by lot point (x, y, to 1 cm). Lots the rule
    dropped lose their rows."""
    remap: dict = {}

    def rows(case, path=None, evidence=None):
        H = _ORIG["scripted_rule_rows"](case)
        if H.empty:
            return H
        if case not in remap:
            a = pd.read_parquet(M.OUT / f"lots_{case}.parquet", columns=["x", "y"])
            b = pd.read_parquet(ssr / f"lots_{case}.parquet", columns=["x", "y"]).reset_index()
            b["k"] = list(zip(b.x.round(2), b.y.round(2)))
            kb = b.drop_duplicates("k", keep=False).set_index("k")["index"]
            ka = pd.Series(list(zip(a.x.round(2), a.y.round(2))), index=a.index)
            remap[case] = ka.map(kb)
        m = remap[case]
        H = H.copy()
        H["lot_index"] = H.lot_index.map(m)
        lost = int(H.lot_index.isna().sum())
        remap.setdefault("_lost", Counter())[case] = lost
        return H.dropna(subset=["lot_index"]).astype({"lot_index": int})

    BL.scripted_rule_rows = rows
    try:
        src = case_sources(M.AUSTIN_SWAP)
        for c in list(src):
            if c.startswith(("nyc_", "phl_")) or c in SEA2:
                src[c] = ssr
        cases = load_cases_effects_only(src)
    finally:
        check_mode("counted")
    by_case = pd.Series(cases)
    return {"by_case": by_case, "rows_lost": dict(remap.get("_lost", {}))}


def load_cases_effects_only(case_src: dict) -> dict:
    """case -> 1/4-mile effect via run_tod_station_model.case_effects, one case at a time (no stop table needed)."""
    out = {}
    for c, s in case_src.items():
        try:
            E = M.case_effects("permit_est", s, only=c)
        except AttributeError:       # no band has both groups (e.g. every reform station left out): no effect
            out[c] = np.nan
            continue
        E = E[E.band == BAND]
        out[c] = float(E.effect_per_100_acres.iloc[0]) if len(E) else np.nan
    return out


# --------------------------------------------------------------------------------------------- fakes
JOBS = {
    # name: (cases key, how, spill, method)
    "set1_shared_main": ("set1", "main", False, "shared"),
    "set1_shared_land": ("set1", "land", False, "shared"),
    "set1_shared_spill": ("set1", "main", True, "shared"),
    "set1_independent_main": ("set1", "main", False, "independent"),
    "set1_oldseattlejoint_main": ("set1", "main", False, "seattle_joint"),
    "set2_shared_main": ("set2", "main", False, "shared"),
    "set2_independent_main": ("set2", "main", False, "independent"),
    "set3_shared_main": ("set3", "main", False, "shared"),
    "set3_independent_main": ("set3", "main", False, "independent"),
    "nocheck_shared_main": ("nocheck_set1", "main", False, "shared"),
}


def fake_sets_seattle_joint(cases: dict, how: str, spill: bool, sets: int = F.SETS, seed: int = F.SEED) -> pd.DataFrame:
    """Shared city draw for every place except Seattle, whose two cases use the former 10-station joint draw
    (run_tod_fake_stops.seattle_joint). For the one-time comparison of the Seattle draw only."""
    rng = np.random.default_rng(seed)
    F.STATS.clear()
    real = pd.Series({k: c.real for k, c in cases.items()})
    by_place: dict = {}
    for k, c in cases.items():
        if np.isfinite(real[k]):
            by_place.setdefault(c.place, []).append(k)
    usable = [p for p in by_place if p != AUS]
    rest = [p for p in usable if p not in SEA2]
    rows = []
    for _ in range(sets):
        row = F.shared_place_values(rng, cases, by_place, rest, how, spill)
        row[SEA2[0]], row[SEA2[1]] = F.seattle_joint(rng, cases, how, spill)
        donor = usable[rng.integers(len(usable))]
        if donor in SEA2:
            a, b = F.seattle_joint(rng, cases, how, spill)
            row[AUS] = a if donor == SEA2[0] else b
        else:
            dc = F.city_group(by_place[donor][0], donor)
            mates = [p for p in rest if any(F.city_group(k, p) == dc for k in by_place[p])]
            row[AUS] = F.shared_place_values(rng, cases, by_place, mates, how, spill)[donor]
        row["austin_donor"] = donor
        rows.append(row)
    Fr = pd.DataFrame(rows)
    ten = list(usable)
    assert not Fr[ten + [AUS]].isna().any().any(), "empty slot"
    Fr["avg_11"] = Fr[ten + [AUS]].mean(axis=1)
    Fr["avg_10"] = Fr[ten].mean(axis=1)
    return Fr


def run_job(name: str) -> None:
    key, how, spill, method = JOBS[name]
    P = pickle.load(open(WORK / "prep.pkl", "rb"))
    cases = P[key]
    cp = copied_cases(cases)
    if cp:
        f = WORK / f"{name}.pkl"
        kept = (f"the last counted draw ({f.name}, {time.strftime('%Y-%m-%d', time.localtime(f.stat().st_mtime))}) is kept"
                if f.exists() else "no counted draw on disk")
        print(f"[FALLBACK] {name}: {', '.join(sorted(cp))} read from rehosted copies, which carry no stop ids; no fake "
              f"draw run; {kept}", flush=True)
        return
    t0 = time.perf_counter()
    if method == "seattle_joint":
        Fr = fake_sets_seattle_joint(cases, how, spill)
    else:
        Fr = F.fake_sets(cases, how, spill, independent=(method == "independent"))
    stats = dict(F.STATS)
    pickle.dump({"F": Fr, "stats": stats, "secs": time.perf_counter() - t0}, open(WORK / f"{name}.pkl", "wb"))
    print(f"{name} done {time.perf_counter() - t0:.0f}s; stats {stats}")


# --------------------------------------------------------------------------------------------- report
def wi(x):
    return x * FAC


SET_LABEL = {"set1": "Set 1 PRIMARY: 11 original places",
             "set2": "Set 2: 11 original places without Charlotte (10)",
             "set3": "Set 3 POST HOC: 11 originals + Seattle Roosevelt + SF Balboa Park and Glen Park (Seattle one place, SF one place)",
             "nocheck_set1": "Set 1 with no big-lot check (R1-R4 off, no NY/PHL rule rows, no AI-helper rows)"}
METHOD = {"shared": F.METHOD_LABEL["shared"], "independent": F.METHOD_LABEL["independent"],
          "seattle_joint": "shared city draw, but Seattle by the former 10-station joint draw (one-time comparison)"}


def real_versions(key: str, cases: dict) -> dict:
    rp = place_effects(cases)
    out = {"avg_11": rp.mean(), "avg_10": rp.drop(AUS).mean()}
    if all(p in rp.index for p in SEA2):
        out["avg_seattle_merged"] = pd.concat([rp.drop(list(SEA2)), pd.Series({"seattle": rp[list(SEA2)].mean()})]).mean()
    return out


def place_label(p: str) -> str:
    return {"New York": "New York (23 rezonings)", "Philadelphia": "Philadelphia (83 rezonings)"}.get(p, p)


def fake_note(key: str, P: dict, job: str) -> str:
    """With rehosted copies in a set: the fake-stops range is the last counted one (its file date)."""
    cp = copied_cases(P[key]) if key in P else {}
    if not cp:
        return ""
    f = WORK / f"{job}.pkl"
    when = time.strftime("%Y-%m-%d", time.localtime(f.stat().st_mtime)) if f.exists() else "none on disk"
    return (f"central uses rehosted copies of {', '.join(sorted(cp))}; fake-stops range is the last counted one "
            f"(file date {when}), as copies carry no stop ids")


def report() -> None:
    P = pickle.load(open(WORK / "prep.pkl", "rb"))
    S = pickle.load(open(WORK / "sens.pkl", "rb")) if (WORK / "sens.pkl").exists() else {}
    nc = lambda p: NC_LABEL if "charlotte" in str(p).lower() else ""        # noqa: E731
    reals = {k: real_versions(k, P[k]) for k in ("set1", "set2", "set3", "nocheck_set1")}

    # ---- place effects and new cases
    rows = []
    for k in ("set1", "set3"):
        rp = place_effects(P[k])
        for p, v in rp.items():
            cs = [c for c, x in P[k].items() if x.place == p and np.isfinite(x.real)]
            rows.append({"set": k, "level": "place", "place": place_label(p), "cases": len(cs),
                         "effect_per_100_acres_year": v, "wi_homes_years_1_5_equiv": wi(v), "licence_note": nc(p)})
    for c in (ROOS,) + SF:
        v = P["set3"][c].real
        rows.append({"set": "set3", "level": "new case (post hoc)", "place": c, "cases": 1, "effect_per_100_acres_year": v,
                     "wi_homes_years_1_5_equiv": wi(v), "licence_note": ""})
    PE = pd.DataFrame(rows)
    PE["note"] = PE.place.map({ROOS: "effect already seen before coding; rail opened Oct 2021, after the window (trait: a judgment)",
                               SF[0]: "small district (104 reform-area lots): noisy", SF[1]: "small district (55 reform-area lots): noisy; 30 lots 'height cut, density cap removed'",
                               "San Francisco": "one place = mean of Balboa Park and Glen Park (shared-station rule off, Santa Rosa kept; owner, before the run)",
                               "Seattle": "one place = mean of Mount Baker, Othello and Roosevelt"}).fillna("")
    PE.to_csv(REFERENCE / f"{PFX}place_effects.csv", index=False)

    # ---- leave-one-out
    L = []
    rp1 = place_effects(P["set1"])
    for name, units in (("new: Seattle one unit", set1_units(rp1)), ("old: every slot separately", {p: [p] for p in rp1.index})):
        d = loo(rp1, units)
        d.insert(0, "version", name)
        d.insert(0, "set", "set1")
        L.append(d)
    rp3 = place_effects(P["set3"])
    d = loo(rp3, {p: [p] for p in rp3.index})
    d.insert(0, "version", "Seattle one place, San Francisco one place")
    d.insert(0, "set", "set3")
    L.append(d)
    rp2 = place_effects(P["set2"])
    d = loo(rp2, set1_units(rp2))
    d.insert(0, "version", "new: Seattle one unit")
    d.insert(0, "set", "set2")
    L.append(d)
    LO = pd.concat(L, ignore_index=True)
    LO["unit_left_out"] = LO.unit_left_out.map(place_label)
    LO["licence_note"] = LO.unit_left_out.map(nc)
    LO.to_csv(REFERENCE / f"{PFX}leave_one_out.csv", index=False)

    # ---- fakes
    FR, DC, BP = [], [], []
    for job, (key, how, spill, method) in JOBS.items():
        f = WORK / f"{job}.pkl"
        if not f.exists():
            FR.append({"job": job, "set": key, "method": method, "version": "BLOCKED: not run"})
            continue
        J = pickle.load(open(f, "rb"))
        Fr = J["F"]
        tag = {"main": "main", "land": "matched land"}[how] + (" + spillover" if spill else "")
        cols = [("avg_11", "all slots (Austin borrowed)")]
        if how == "main" and not spill:
            cols += [("avg_10", "without Austin")]
            if "avg_seattle_merged" in reals[key] and "avg_seattle_merged" in Fr and key != "set3":
                cols += [("avg_seattle_merged", "Seattle merged into one slot")]
        for col, lab in cols:
            real = reals[key][col]
            sm = F.summarise(Fr, col, real, lab, FAC)
            dr = F.detect_rank(Fr, col, real, lab, "shared" if method == "seattle_joint" else method, FAC)
            FR.append({"job": job, "set": key, "set_label": SET_LABEL[key], "method": method, "method_label": METHOD[method],
                       "draw_version": tag, "slots_version": lab, "fake_sets": sm["fake_sets"],
                       "real_per_100_acres_year": real, "real_wi_homes": wi(real),
                       "fake_median": sm["fake_median"], "fake_p5": sm["fake_p5"], "fake_p95": sm["fake_p95"],
                       "range_low_wi_homes": sm["range_low_wi"], "range_high_wi_homes": sm["range_high_wi"],
                       "point_wi_homes": sm["point_wi"],
                       "smallest_detectable_per_100_acres_year": dr["smallest_detectable_per_100_acres_year"],
                       "smallest_detectable_wi_homes": dr["smallest_detectable_wi_homes_years_1_5"],
                       "detectable_over_real": dr["detectable_over_real"],
                       "fake_sets_at_or_above_real": dr["fake_sets_at_or_above_real"],
                       "real_rank_from_top": dr["real_rank_from_top"], "rank_out_of": dr["rank_out_of"],
                       "reading": sm["reading"],
                       "licence_note": NC_LABEL if key in ("set1", "set3", "nocheck_set1") else "",
                       "post_hoc": "post hoc" if (key == "set3" or method != "shared") else "",
                       "fallback_note": fake_note(key, P, job)})
        for (case, kind), n in sorted(J["stats"].items()):
            DC.append({"job": job, "set": key, "method": method, "draw_version": tag, "case_or_city": case, "count": kind, "n": n})
        if how == "main" and not spill:
            rp = place_effects(P[key])
            for p in rp.index:
                x = Fr[p].dropna().values
                BP.append({"job": job, "set": key, "method": method, "place": place_label(p), "real_effect": rp[p],
                           "fake_median": np.median(x), "fake_p5": np.percentile(x, 5), "fake_p95": np.percentile(x, 95),
                           "fake_sets": len(x), "note": "borrowed from another place each set" if p == AUS else "",
                           "licence_note": nc(p)})
    pd.DataFrame(FR).to_csv(REFERENCE / f"{PFX}fake_stops.csv", index=False)
    pd.DataFrame(DC, columns=["job", "set", "method", "draw_version", "case_or_city", "count", "n"]).to_csv(
        REFERENCE / f"{PFX}fake_stops_draw_counts.csv", index=False)
    pd.DataFrame(BP).to_csv(REFERENCE / f"{PFX}fake_stops_by_place.csv", index=False)

    # ---- changes since the lock
    st = P["steps"]
    lab = {"s0_lock_recomputed": "Lock recomputed today (AI-helper rows, all 43 PHL rows, old Austin)",
           "s1_r14_replace_ai_rows": "R1-R4 replace the AI-helper rows (NY/PHL rows all kept)",
           "s2_drop_43_phl_rows": "43 Philadelphia AI-helper rows dropped",
           "s3_austin_swap": "Austin lots swapped to the city land-use layer = new central",
           "x_lock_plus_austin_swap_only": "(order check) lock + Austin swap only"}
    rows = [{"step": "locked 2026-12-07", "label": "Locked value (FAKE_STOPS_PLAN section 4)", "central_per_100_acres_year": LOCK_MEAN,
             "central_wi_homes": wi(LOCK_MEAN)}]
    prev = {"s0_lock_recomputed": None, "s1_r14_replace_ai_rows": "s0_lock_recomputed", "s2_drop_43_phl_rows": "s1_r14_replace_ai_rows",
            "s3_austin_swap": "s2_drop_43_phl_rows", "x_lock_plus_austin_swap_only": "s0_lock_recomputed"}
    for k, b in prev.items():
        v = st[k].mean()
        base = LOCK_MEAN if b is None else st[b].mean()
        ch = "" if b is None else ", ".join(f"{place_label(p)} {st[b][p]:.2f} to {st[k][p]:.2f}" for p in st[k].index
                                            if abs(st[k][p] - st[b][p]) > 1e-9)
        rows.append({"step": k, "label": lab[k], "central_per_100_acres_year": v, "central_wi_homes": wi(v),
                     "change_per_100_acres_year": v - base, "change_wi_homes": wi(v - base), "places_changed": ch})
    CH = pd.DataFrame(rows)
    CH.to_csv(REFERENCE / f"{PFX}changes_since_lock.csv", index=False)
    PS = pd.DataFrame({k: st[k] for k in ("s0_lock_recomputed", "s1_r14_replace_ai_rows", "s2_drop_43_phl_rows", "s3_austin_swap")})
    PS.index = PS.index.map(place_label)
    PS["licence_note"] = PS.index.map(nc)
    PS.rename_axis("place").to_csv(REFERENCE / f"{PFX}changes_since_lock_by_place.csv")

    # ---- no-check version
    ncv = place_effects(P["nocheck_set1"])
    NO = pd.DataFrame([{"version": "set 1, counted check (R1-R4 + NY/PHL rule rows)", "central_per_100_acres_year": rp1.mean()},
                       {"version": "set 1, no big-lot check at all", "central_per_100_acres_year": ncv.mean()},
                       {"version": "set 1, no big-lot check, old Austin (compare 10,717 of 2026-12-10)",
                        "central_per_100_acres_year": P["nocheck_set1_oldaustin"].mean()}])
    NO["central_wi_homes"] = wi(NO.central_per_100_acres_year)
    NO.to_csv(REFERENCE / f"{PFX}no_check.csv", index=False)
    NB = pd.DataFrame({"counted": rp1, "no_check": ncv})
    NB["difference"] = NB.no_check - NB.counted
    NB.index = NB.index.map(place_label)
    NB["licence_note"] = NB.index.map(nc)
    NB.rename_axis("place").to_csv(REFERENCE / f"{PFX}no_check_by_place.csv")

    # ---- sensitivities
    SR = [{"sensitivity": "primary set 1", "set": "set1", "central_per_100_acres_year": rp1.mean(), "note": ""},
          {"sensitivity": "primary set 3 (post hoc)", "set": "set3", "central_per_100_acres_year": rp3.mean(), "note": ""}]
    if "austin_fullcity_effect" in S:
        r = rp1.copy(); r[AUS] = S["austin_fullcity_effect"]
        r3 = rp3.copy(); r3[AUS] = S["austin_fullcity_effect"]
        SR += [{"sensitivity": "Austin full city", "set": "set1", "central_per_100_acres_year": r.mean(),
                "note": f"Austin effect {S['austin_fullcity_effect']:.2f} (primary {rp1[AUS]:.2f})"},
               {"sensitivity": "Austin full city", "set": "set3", "central_per_100_acres_year": r3.mean(), "note": ""}]
    for name, lab_ in (("sf_shared_station_rule_on", "SF: shared-station rule on (Santa Rosa out of both)"),
                       ("sf_church_st_dropped", "SF: Church St comparison stations dropped"),
                       ("sf_nearest_station_only", "SF: nearest-station reform rule only")):
        v = S.get(name, "blocked: not run")
        if isinstance(v, str):
            SR.append({"sensitivity": lab_, "set": "set3", "central_per_100_acres_year": np.nan, "note": v})
            continue
        r3 = rp3.copy(); r3["San Francisco"] = np.mean([v[c] for c in SF])
        SR.append({"sensitivity": lab_, "set": "set3", "central_per_100_acres_year": r3.mean(),
                   "note": f"Balboa {v[SF[0]]:.2f}, Glen Park {v[SF[1]]:.2f}, SF place {r3['San Francisco']:.2f} "
                           f"(primary {P['set3'][SF[0]].real:.2f}, {P['set3'][SF[1]].real:.2f}, {rp3['San Francisco']:.2f})"})
    v = S.get("originals_shared_station_rule", "blocked: not run")
    if isinstance(v, str):
        SR.append({"sensitivity": "originals: shared-station rule on", "set": "set1", "central_per_100_acres_year": np.nan, "note": v})
    else:
        bc = v["by_case"]
        r = rp1.copy()
        nyc = bc[[c for c in bc.index if c.startswith("nyc_")]]
        phl = bc[[c for c in bc.index if c.startswith("phl_")]]
        r["New York"], r["Philadelphia"] = nyc.dropna().mean(), phl.dropna().mean()
        for c in SEA2:
            r[c] = bc[c]
        note = (f"NY {r['New York']:.2f} ({nyc.notna().sum()} rezonings with an effect; primary {rp1['New York']:.2f}), "
                f"PHL {r['Philadelphia']:.2f} ({phl.notna().sum()}; primary {rp1['Philadelphia']:.2f}), "
                f"Mount Baker {r[SEA2[0]]:.2f} (primary {rp1[SEA2[0]]:.2f}), Othello {r[SEA2[1]]:.2f} (primary {rp1[SEA2[1]]:.2f}); "
                f"NY/PHL rule rows lost with dropped lots: {sum(v['rows_lost'].values())}")
        SR.append({"sensitivity": "originals: shared-station rule on", "set": "set1", "central_per_100_acres_year": r.mean(), "note": note})
        r3 = rp3.copy(); r3["New York"], r3["Philadelphia"] = r["New York"], r["Philadelphia"]
        r3["Seattle"] = np.mean([bc[SEA2[0]], bc[SEA2[1]], P["set3"][ROOS].real])
        SR.append({"sensitivity": "originals AND SF: shared-station rule on everywhere", "set": "set3",
                   "central_per_100_acres_year": (lambda x: x.mean())(r3.assign(**({}))) if isinstance(S.get("sf_shared_station_rule_on"), str)
                   else pd.concat([r3.drop("San Francisco"), pd.Series({"San Francisco": np.mean([S["sf_shared_station_rule_on"][c] for c in SF])})]).mean(),
                   "note": "Seattle = mean of Mount Baker and Othello (rule on) and Roosevelt"})
    # Roosevelt after-window scaling (audit, after the unit check of 2026-12-11 21:25 UTC): after-window homes on every
    # Roosevelt lot (reform and comparison, 1/4 mile) divided by k; no new fake draws
    import copy
    for k, why in ((1.208, "to the SDCI permit count (unit check ratio 1.21)"),
                   (1.32, "to the SDCI count without expired permits (ratio 1.32)")):
        c = copy.deepcopy(P["set3"][ROOS])
        yb, ya = M.windows(ROOS)
        for g in (c.reform, c.comp):
            g["a"] = g["a"] / k
            g["d"] = g.a / ya - g.b / yb
        r3 = rp3.copy()
        r3["Seattle"] = np.mean([P["set3"][SEA2[0]].real, P["set3"][SEA2[1]].real, c.real])
        SR.append({"sensitivity": f"Roosevelt after-window homes / {k} (scaling only)", "set": "set3",
                   "central_per_100_acres_year": r3.mean(),
                   "note": (f"{why}; Roosevelt {c.real:.2f} (primary {P['set3'][ROOS].real:.2f}); Seattle place {r3['Seattle']:.2f}; "
                            "no new fake draws. Passes the unit check near its edge (1.21). Roosevelt alone moves set 3 "
                            "from 9,026 to 12,922. Effect already seen before coding. Post hoc; never the headline")})
    SE = pd.DataFrame(SR)
    SE["central_wi_homes"] = wi(SE.central_per_100_acres_year)
    SE.to_csv(REFERENCE / f"{PFX}sensitivities.csv", index=False)

    # ---- Charlotte fallback check
    cf = P["charlotte_fallback_check"]
    pd.DataFrame([{"check": "Charlotte 2019: live counted tables vs licensed fallback copy (all bands, effect and home totals)",
                   "identical": cf["identical"], "max_abs_difference": cf["max_abs_diff"], "licence_note": NC_LABEL}]).to_csv(
        REFERENCE / f"{PFX}charlotte_fallback_check.csv", index=False)

    # ---- lot vs acre share
    import measure_tod_original_lot_vs_acre_share as LV
    old = pd.read_csv(REFERENCE / "tod_original_lot_vs_acre_share.csv")
    sfp = sf_source()
    new = [LV.shares(post_hoc_lots(ROOS, M.CANDIDATES / f"lots_{ROOS}.parquet")),
           LV.shares(post_hoc_lots(SF[0], sfp / f"lots_{SF[0]}.parquet")),
           LV.shares(post_hoc_lots(SF[1], sfp / f"lots_{SF[1]}.parquet")), LV.shares(M.AUSTIN_SWAP / f"lots_{AUS}.parquet")]
    N = pd.DataFrame(new)
    N["city"] = [ROOS, SF[0], SF[1], "austin_2009 (city land-use swap, primary)"]
    N = N.rename(columns={}).assign(rezonings=1)
    N = N[["city", "rezonings", "lot_share", "acre_share", "reform_lots", "reform_acres", "reform_lots_missing_acres"]]
    sfrow = pd.DataFrame([{"city": "San Francisco (one place: mean of the two cases)", "rezonings": 2,
                           "lot_share": N.lot_share.iloc[1:3].mean(), "acre_share": N.acre_share.iloc[1:3].mean(),
                           "reform_lots": N.reform_lots.iloc[1:3].sum(), "reform_acres": N.reform_acres.iloc[1:3].sum(),
                           "reform_lots_missing_acres": N.reform_lots_missing_acres.iloc[1:3].sum()}])
    N = pd.concat([N, sfrow], ignore_index=True)
    N["note"] = "reform minus comparison, 0-1/4 mile band; implausible-lot filter not applied; added in the 2026-12-11 run"
    N.loc[N.city.str.startswith(("sf_", "San Francisco")), "note"] += "; SF primary build (shared-station rule off, Santa Rosa kept)"
    N.loc[N.city.str.startswith("austin"), "note"] += "; Travis County part, as primary"
    old["set"] = np.where(old.city.isin([M.city_of(c) for c in orig_cases()] + ["austin_2009"]), "original", "not in the sets")
    N["set"] = "post hoc (set 3)"
    N.loc[N.city.str.startswith("austin"), "set"] = "original (Austin primary source)"
    out = pd.concat([old, N], ignore_index=True)
    out.loc[out.city == "austin_2009", "city"] = "austin_2009 (old appraisal-district build)"
    out["licence_note"] = out.city.map(nc)
    out.round(4).to_csv(REFERENCE / f"{PFX}lot_vs_acre_share.csv", index=False)

    # ---- headline
    H = []
    FRd = pd.DataFrame(FR)
    for key, job in (("set1", "set1_shared_main"), ("set2", "set2_shared_main"), ("set3", "set3_shared_main"),
                     ("nocheck_set1", "nocheck_shared_main")):
        r = FRd[(FRd.job == job) & (FRd.slots_version == "all slots (Austin borrowed)")]
        real = reals[key]["avg_11"]
        lo = {"set1": LO[(LO.set == "set1") & (LO.version.str.startswith("new"))], "set2": LO[LO.set == "set2"],
              "set3": LO[LO.set == "set3"]}.get(key)
        h = {"set": key, "set_label": SET_LABEL[key], "slots": len(place_effects(P[key])),
             "central_per_100_acres_year": real, "central_wi_homes": wi(real)}
        if len(r):
            r = r.iloc[0]
            h.update({"range_low_wi_homes": r.range_low_wi_homes, "range_high_wi_homes": r.range_high_wi_homes,
                      "smallest_detectable_per_100_acres_year": r.smallest_detectable_per_100_acres_year,
                      "smallest_detectable_wi_homes": r.smallest_detectable_wi_homes,
                      "fake_sets_at_or_above_real": r.fake_sets_at_or_above_real, "fake_sets": r.fake_sets,
                      "reading": r.reading})
        if lo is not None:
            h.update({"loo_low_wi_homes": lo.central_wi_homes.min(), "loo_high_wi_homes": lo.central_wi_homes.max()})
        h["licence_note"] = NC_LABEL if key != "set2" else ""
        h["post_hoc"] = "post hoc" if key == "set3" else ""
        h["fallback_note"] = fake_note(key, P, job)
        H.append(h)
    pd.DataFrame(H).to_csv(REFERENCE / f"{PFX}headline.csv", index=False)
    pd.set_option("display.width", 250)
    for n in ("headline", "changes_since_lock", "sensitivities", "no_check", "leave_one_out", "place_effects"):
        print(f"\n== {n}")
        print(pd.read_csv(REFERENCE / f"{PFX}{n}.csv").round(3).to_string(index=False))
    print(pd.DataFrame(FR).drop(columns=["set_label", "method_label", "licence_note"], errors="ignore").round(3).to_string(index=False))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["prep", "sens", "fakes", "report"])
    ap.add_argument("job", nargs="?")
    ap.add_argument("--use-fallback", action="store_true",
                    help="post hoc cases (Roosevelt, Balboa Park, Glen Park) read their rehosted copies")
    a = ap.parse_args()
    global USE_FALLBACK
    USE_FALLBACK = a.use_fallback
    if a.cmd == "prep":
        prep()
    elif a.cmd == "sens":
        sensitivities()
    elif a.cmd == "fakes":
        run_job(a.job)
    else:
        report()


if __name__ == "__main__":
    main()
