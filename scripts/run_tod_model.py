"""Run the TOD model for the tool: the statewide lines placed over Wisconsin's station areas (method and results in
docs/tod/MODEL.md and docs/tod/MODEL_AND_ASSUMPTIONS_TOD.md).

    uv run python scripts/run_tod_model.py            # rebuilds the lot layer (a few minutes)
    uv run python scripts/run_tod_model.py --cached   # reuses data/processed/tod_model/lots.parquet

In:  reference/tod_near_stop_homes_by_muni.csv, housing_baseline_by_area.csv, housing_baseline_sensitivity_published.csv,
     adu_model_district_crosswalk.csv, tod_case_estimates.csv, tod_case_rates_by_year.csv, tod_first_year_check.csv,
     tod_optiond_line.csv (central row from tod_run_2026-12-11_headline.csv, set 1), tod_statewide_land_scale.csv (placement), tod_causal_lines.csv, tod_definition_summary.csv, tod_scale_check.csv, tod_stops.csv
     raw (git-ignored): the station-area parcel outlines (V12, Milwaukee MPROP, Madison parcels) and 2020 census blocks,
     read through scripts/build_tod_station_areas.py's loaders; only lot land area, place and distance band are used.
Out: Main sizing, citywide net effect (AQ-050; docs/tod/MODEL.md section 11):
     reference/tod_model_statewide.csv              state x scenario x year
     reference/tod_model_by_area.csv                municipality x scenario
     reference/tod_model_by_county.csv, tod_model_by_assembly_district.csv, tod_model_by_senate_district.csv
     reference/tod_model_sensitivities.csv          five-year state totals of the what-ifs
     reference/tod_model_checks.csv                 the scale check of the lines

Team-coded zoning tables (owner, 2026-12-14: "TOD can drop them"): this script does not open
reference/tod_zoning_rules_milwaukee.csv or reference/tod_zoning_rules_madison.csv. The outputs that rested on them
are no longer written: the per-acre sizing (method A) and method B, the Milwaukee take-up, the Madison test's blind
prediction, the old-law placement what-if, the Madison share check and the 0.719 suburb scaling. The files they
wrote (reference/tod_model_per_acre_*.csv, tod_model_params.csv, tod_model_feasibility.csv,
tod_madison_test_predictions.csv) stay committed as frozen records of the earlier method; no tool screen reads them.

Privacy: no Madison building permit is read by this script. Parcel outlines are used only in memory; no committed
output holds a parcel id or a lot-level row.
"""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from missing_middleware.paths import REFERENCE  # noqa: E402
from missing_middleware.tod import capacity as C  # noqa: E402
from missing_middleware.tod import model as M  # noqa: E402
from missing_middleware.tod import study_run as SR  # noqa: E402

_spec = importlib.util.spec_from_file_location("build_tod_station_areas", ROOT / "scripts" / "build_tod_station_areas.py")
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)

PROC = ROOT / "data" / "processed" / "tod_model"
LOTS = PROC / "lots.parquet"
M2_PER_ACRE = B.M2_PER_ACRE
LOT_COLS = ["city", "county", "band", "use_class", "acres", "homes"]


# ----------------------------------------------------------------------------- lot layer (land area and band only)

def build_lot_layer() -> None:
    """Station-area lots (every band) of Milwaukee, Madison and every other place near a qualifying stop: place,
    distance band, use class, land area and homes. No zoning rule is read: the bands come from the stops alone and the
    land area from the parcel outlines. Saved without parcel ids (git-ignored)."""
    PROC.mkdir(parents=True, exist_ok=True)
    stops = B.stop_points()
    parts = []
    for label, load, city, county in (("Milwaukee", B.load_milwaukee, "Milwaukee city", "Milwaukee County"),
                                      ("Madison", lambda: B.load_madison(set()), "Madison city", "Dane County"),
                                      ("other places", B.load_fallback_places, None, None)):
        print(f"{label} lots ...", flush=True)
        p = load().copy()
        p["acres"] = p["area_m2"] / M2_PER_ACRE
        p["band"] = B.assign_bands(p, stops)
        p = p[p.band.notna()].copy()
        if city is not None:
            p["city"], p["county"] = city, county
        parts.append(pd.DataFrame(p[LOT_COLS]))
    pd.concat(parts, ignore_index=True).to_parquet(LOTS, index=False)
    print("wrote", LOTS)


def area_ids() -> pd.DataFrame:
    return pd.read_csv(REFERENCE / "tod_near_stop_homes_by_muni.csv", dtype={"area_id": str})


def net_base(muni: pd.DataFrame, baseline: pd.DataFrame, share_col: str) -> pd.DataFrame:
    """One row per municipality piece with current law near stops (the shared baseline x its share of homes near
    stops under share_col's definition). The law's additions are filled in by M.size_additions."""
    bl = M.baseline_near_stops(baseline, muni, share_col)
    out = muni[["area_id", "name", "county"]].merge(bl, on="area_id")
    out = out.rename(columns={"share_near": "share_near_stops",
                              **{f"baseline_near_five_year_{s}": f"baseline_near_{s}_2027_2031" for s in ("low", "central", "high")}})
    for k in M.YEARS:
        out[f"add_y{k}"] = 0.0
    return out


def write(df: pd.DataFrame, name: str) -> None:
    df.to_csv(REFERENCE / name, index=False, lineterminator="\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cached", action="store_true", help="reuse the lot layer in data/processed/tod_model")
    args = ap.parse_args()
    if not (args.cached and LOTS.exists()):
        build_lot_layer()
    cp = case_params()
    muni = area_ids()
    baseline = pd.read_csv(REFERENCE / "housing_baseline_by_area.csv", dtype={"area_id": str})
    L = pd.read_parquet(LOTS, columns=LOT_COLS)
    run_net_sizing(L, muni, cp, baseline)


# ----------------------------------------------------------------------------- case parameters

def eleven_place_build_up() -> tuple[list[float], tuple[float, ...]]:
    """The 11 district places' yearly effects by year since reform, place-equal weight (reference/tod_first_year_check.csv,
    scripts/run_tod_first_year_check.py; extra homes per 100 lot acres a year), and the lines' yearly shares.
    Since 2026-12-15 (owner, "yeah run that"; docs/tod/SMOOTH_RAMP_PLAN_2026-12-15.md) the shares are the smoothed
    ramp that won the leave-one-place-out test (reference/tod_smooth_ramp_check.csv, scripts/run_tod_smooth_ramp_check.py),
    chosen after the measured ramp was seen; the win depends on 3 of 10 places. Timing only: the five-year totals do not use these shares."""
    t = pd.read_csv(REFERENCE / "tod_first_year_check.csv")
    t = t[t.section == "by year (place-equal weight)"].set_index("name")
    vals = [float(t.loc[f"year {k} after reform", "value"]) for k in M.YEARS]
    if set(t.places.astype(int)) != {11}:
        raise ValueError("the yearly build-up must come from the same 11 places as the range")
    return vals, smooth_ramp_timing(vals)


def smooth_ramp_timing(vals: list[float]) -> tuple[float, ...]:
    """The winner of the smoothed-ramp test, fitted on all 10 places (Seattle one place). If the measured shares
    win, the tool keeps the current 11-row shares (plan, audit fix 3)."""
    sc = pd.read_csv(REFERENCE / "tod_smooth_ramp_check.csv")
    w = sc[(sc.section == "score") & (sc.winner.astype(str) == "True")]
    if len(w) != 1:
        raise ValueError("the smoothed-ramp check must name exactly one winner")
    w = w.iloc[0]
    if w.candidate == "logistic":
        return M.timing_logistic(float(w.m), float(w.s))
    if w.candidate == "even":
        return M.timing_from_profile([1.0] * len(M.YEARS))
    if w.candidate == "straight_line":
        return M.timing_from_profile([float(k) for k in M.YEARS])
    return M.timing_from_yearly_effects(vals)


def case_params() -> dict:
    est = pd.read_csv(REFERENCE / "tod_case_estimates.csv").set_index("case")
    pooled = est.loc["nyc_pooled_2003_2013"]
    rates = pd.read_csv(REFERENCE / "tod_case_rates_by_year.csv")
    r = rates[rates.case == "nyc_pooled_2003_2013"].pivot_table(index="year", columns="area", values="rate")
    gap = r["treatment"] - r["comparison"]
    before = gap[gap.index < 0].mean()
    per_far = (gap - before) / pooled.dose_added_far
    gaps = [float(per_far[k]) for k in M.YEARS]
    ps, db, chi = (float(est.loc[c, "effect_per_dose"]) for c in
                   ("nyc_park_slope_fourth_ave_2003", "nyc_downtown_brooklyn_2004", "chicago_tod_2013_2015"))
    return {
        "r_typical": float(pooled.effect_per_dose), "r_typical_low": float(pooled.effect_per_dose_low),
        "r_typical_high": float(pooled.effect_per_dose_high), "r_little": chi,
        "r_little_low": float(est.loc["chicago_tod_2013_2015", "effect_per_dose_low"]),
        "r_little_high": float(est.loc["chicago_tod_2013_2015", "effect_per_dose_high"]),
        "r_strong": (ps + db) / 2, "r_park_slope": ps, "r_downtown_brooklyn": db,
        "r_reference_line": M.case_reference_line({"nyc_pooled": float(pooled.effect_per_dose), "chicago": chi}),
        "gaps_per_far": gaps, "gap_year0_per_far": float(per_far[0]),
        "ramp": M.ramp_from_gaps(gaps), "ramp_year5_alt": M.ramp_year5_alternative(gaps),
        "build_up_11": eleven_place_build_up()[0], "timing_11": eleven_place_build_up()[1],
    }



# ----------------------------------------------------------------------------- main sizing: citywide net effect (AQ-050)
#
# Values checked against the originals in docs/tod/research/NET_EFFECT_SOURCES.md and corrected as in
# GATE3_MODEL_SPEC.md section 9 (2026-10-26/27). Main reading: each effect / its study's coverage share,
# so it applies per upzoned home; the as-published reading is a sensitivity.

LA_PP_SIX_YEARS = 0.0004          # Kestelman (JCHS 2025): +0.04 pp of stock growth over six years, 2017-2023
LA_COVERAGE = 0.61                # share of Los Angeles homes within 1/2 mile of a major transit stop (derived, Table 1.1)
STACY_SHARE = 0.008               # Stacy et al. 2023, Urban Studies, Table 4 col. 1: 0.008 (s.e. 0.003), years 3+ after a loosening reform
STACY_SE = 0.003
STACY_COVERAGE = 1.0              # coverage not measured; used as published
AUCKLAND_PERMITS = 21_808         # Greenaway-McGrevy and Phillips 2023, JUE: extra permits 2016-2021, spillover-adjusted
AUCKLAND_STOCK_2016 = 530_300     # Auckland dwellings, end of 2016 (Stats NZ, as cited in the paper)
AUCKLAND_SHARE = AUCKLAND_PERMITS / AUCKLAND_STOCK_2016   # 4.11%
AUCKLAND_COVERAGE = 0.752         # share of Auckland's residential land upzoned
AUCKLAND_PROFILE = {2016: -2.63, 2017: 2.34, 2018: 6.79, 2019: 8.95, 2020: 12.09, 2021: 18.00}  # extra permits per statistical area
AUCKLAND_SAS = 479
MILWAUKEE_METRO = {"Milwaukee County", "Waukesha County", "Ozaukee County", "Washington County"}
MADISON_METRO = {"Dane County", "Columbia County", "Green County", "Iowa County"}
METRO_NAMES = {"Milwaukee": "Milwaukee-Waukesha, WI", "Madison": "Madison, WI"}


def metro_of(county: str) -> str:
    return "Milwaukee" if county in MILWAUKEE_METRO else ("Madison" if county in MADISON_METRO else "other")


def auckland_profile_rescaled() -> dict:
    """The paper's year 0 is 2015, so 2016-2021 are its years 1-6. 2016 (year 1) is negative, -2.63, and
    the law never subtracts, so the five model years take the shape of 2017-2021 (paper years 2-6). The
    profile is rescaled so it sums to the stated total, 21,808 permits (4.11%), which nets 2016's -2.63:
    each year x 21,808 / (48.17 x 479 statistical areas). Returns extra permits per year, 2017-2021."""
    kept = {y: v for y, v in AUCKLAND_PROFILE.items() if y >= 2017}
    k = AUCKLAND_PERMITS / (sum(kept.values()) * AUCKLAND_SAS)
    return {y: v * k * AUCKLAND_SAS for y, v in kept.items()}


def net_effects(cp: dict, reading: str = "per_upzoned_home") -> dict:
    """{scenario: (NetEffect, label)}. reading: per_upzoned_home (main, AQ-050) or as_published."""
    t11 = cp["timing_11"]
    cov = (lambda c: c) if reading == "per_upzoned_home" else (lambda c: 1.0)
    la = LA_PP_SIX_YEARS * 5 / 6 / cov(LA_COVERAGE)
    st = STACY_SHARE / cov(STACY_COVERAGE)
    ak = AUCKLAND_SHARE / cov(AUCKLAND_COVERAGE)
    lo, mid, hi = causal_line("causal_lower_edge"), optiond_line("optiond_average"), causal_line("upper_average_scaled_15")
    stock = mid["stock"]
    # Option D, the transit district mandate (AQ-071): every Wisconsin city with qualifying rail, streetcar or commuter
    # rail stations zones a by-right apartment district on over 15% of the lot acres within 1/4 mile of them (owner's
    # wording 2026-12-15; the model keeps the studied districts as they were and the 15% scaling below). Lines since AQ-072 (owner 2026-11-03
    # 00:17, "sure", to "lock in 3,958 / 10,028 / 13,451"; docs/tod/CAUSAL_FRAMEWORK_PLAN.md): lower = the edge test's
    # direct-effect floor, central = the D-11 plain average (unchanged). Upper since AQ-075 (owner 2026-11-03 11:52, "yes
    # to all three"): the D-11 average scaled to a 15% district (12,521, the option D upper before AQ-072); the 2x2
    # near-new-lines reading (13,451) and the trend-adjusted 2x2 (5,624; its before-reform check failed) are what-ifs. All
    # are statewide extra homes over 2027-2031 within 1/4 mile, timed by the smoothed build-up (logistic, owner 2026-12-15;
    # the 11 places' measured build-up from 2026-11-11, the New York pooled ramp before); no zero floors. The
    # option D lower (824) is a what-if. Same in both readings (none is a published share).
    eff = {
        "little": (M.NetEffect(lo["central"] / stock, t11,
                               f"Edge test (T3) direct-effect floor, 5 balance-passing places: {lo['central']:,.1f} extra homes over 2027-2031 "
                               f"(90% {lo['low']:,.1f} to {lo['high']:,.1f}), reference/tod_causal_lines.csv; smoothed build-up"),
                   "Lower: the rezoned parcels' own gain only"),
        "typical": (M.NetEffect(mid["central"] / stock, t11,
                                f"Average of the 11 district places' measured effect within 1/4 mile: {mid['central']:,.1f} "
                                f"extra homes over 2027-2031 (range {mid['low']:,.1f} to {mid['high']:,.1f}), "
                                f"reference/tod_run_2026-12-11_headline.csv (set 1); smoothed build-up"),
                    "Central: the average district place, across about 12% of lots within 1/4 mile of transit"),
        "strong": (M.NetEffect(hi["central"] / stock, t11,
                               f"Average district place scaled to a 15% district by the pooled ratio: {hi['central']:,.1f} extra homes over "
                               f"2027-2031 (leave one place out {hi['low']:,.1f} to {hi['high']:,.1f}), reference/tod_run_2026-12-11_place_effects.csv and "
                               f"_lot_vs_acre_share.csv (set 1, pooled ratio); smoothed build-up"),
                   "Upper: the average district place, scaled to 15% of lots within 1/4 mile of transit"),
    }
    # Reference line: the median of the three studies' net-effect values (each study counted once).
    med = float(np.median([la, st, ak]))
    eff["reference_line"] = (M.NetEffect(med, t11, "median of the three studies' net-effect values"), "Reference line (median of the three studies)")
    return eff


def stacy_effect(cp: dict) -> M.NetEffect:
    """Stacy et al. 2023 as the former typical line (AQ-055), kept as a labelled comparison."""
    return M.NetEffect(STACY_SHARE / STACY_COVERAGE, cp["timing_11"],
                       "Stacy et al. 2023: 0.008 per loosening reform, years 3+ after; smoothed build-up")


def optiond_line(line: str) -> dict:
    """An option D line (scripts/build_tod_optiond_line.py; AQ-071) and the main-case stock."""
    # The central row (optiond_average) comes from the counted study-set run, set 1 (missing_middleware/tod/study_run.py).
    t = SR.optiond_table().loc[line]
    stock = float(pd.read_csv(REFERENCE / "tod_definition_summary.csv").set_index("definition").loc["main", "homes"])
    return {"central": float(t.extra_homes_2027_2031), "low": float(t.range_low), "high": float(t.range_high), "stock": stock}


def causal_range_text(line: str) -> str:
    """The line's range and, when different, its leave-one-place-out range, as text (reference/tod_causal_lines.csv)."""
    t = SR.causal_table().loc[line]
    kind = "leave one place out" if str(t.range_kind).startswith("leave one place out") else (
        "paired bootstrap 90%" if "paired" in str(t.range_kind) else "90% interval")
    out = f"{kind} {t.range_low:,.0f} to {t.range_high:,.0f}"
    if pd.notna(t.loo_low) and (t.loo_low, t.loo_high) != (t.range_low, t.range_high):
        out += f"; leave one place out {t.loo_low:,.0f} to {t.loo_high:,.0f}"
    return out


def causal_line(line: str) -> dict:
    """A causal-framework line (scripts/build_tod_causal_lines.py; AQ-072) and the main-case stock."""
    t = SR.causal_table().loc[line]
    stock = float(pd.read_csv(REFERENCE / "tod_definition_summary.csv").set_index("definition").loc["main", "homes"])
    return {"central": float(t.extra_homes_2027_2031), "low": float(t.range_low), "high": float(t.range_high), "stock": stock}


def auckland_effect(reading: str = "per_upzoned_home") -> M.NetEffect:
    """Auckland (the strong line before 2026-11-02), kept as a labelled what-if, timed by its own profile."""
    auck = auckland_profile_rescaled()
    t = M.timing_from_profile([auck[y] for y in range(2017, 2022)])
    cov = AUCKLAND_COVERAGE if reading == "per_upzoned_home" else 1.0
    return M.NetEffect(AUCKLAND_SHARE / cov, t, "Auckland: 21,808 / 530,300 = 4.11% / 0.752 coverage; Auckland 2017-2021 profile rescaled")


def quarter_mile_acres(L: pd.DataFrame, muni: pd.DataFrame) -> pd.Series:
    """Option D placement weights (AQ-071): each municipality's lot acres within 1/4 mile of qualifying rail, streetcar
    and commuter rail stations (rail and rapid stops before 2026-12-14; every lot, eligible or not). The district is spread at random over that land (owner 2026-11-02: no site picking), so
    each place's share of the statewide homes is its share of these acres.

    Since 2026-12-14 (owner Ryan, decision 2 of docs/tod/STATEWIDE_LAND_SCALE_PLAN_2026-12-14.md) the acres come from
    reference/tod_statewide_land_scale.csv, the same lot method as the statewide land scale; before, from the lot
    layer's band rapid_quarter (the station-areas method). L is no longer read here."""
    t = pd.read_csv(REFERENCE / "tod_statewide_land_scale.csv")
    a = t[t.place != "Wisconsin (all places)"].rename(columns={"place": "city"})[["city", "county", "acres"]]
    k = a.merge(muni[["area_id", "name", "county"]], left_on=["city", "county"], right_on=["name", "county"], how="left")
    lost = float(k.loc[k.area_id.isna(), "acres"].sum())
    if lost > 0.01 * float(k.acres.sum()):
        raise ValueError(f"1/4-mile rail and rapid lot acres with no municipality id: {lost:.1f}")
    return k.dropna(subset=["area_id"]).groupby("area_id").acres.sum()



def la_toc_effect(cp: dict) -> M.NetEffect:
    """Los Angeles TOC (the little line before 2026-11-01), kept as a labelled what-if."""
    return M.NetEffect(LA_PP_SIX_YEARS * 5 / 6 / LA_COVERAGE, cp["timing_11"],
                       "Los Angeles TOC: 0.04 pp over 6 years x 5/6 / 0.61 coverage; smoothed build-up")



def metro_scale_params() -> dict:
    sc = pd.read_csv(REFERENCE / "tod_scale_check.csv")
    b = sc[sc.kind == "benchmark"].set_index("statistic").value
    out = {"observed_max": float(b["observed_max_peer_metro_year"]), "p95": float(b["p95_peer_metro_years"])}
    for key, name in METRO_NAMES.items():
        h = sc[(sc.kind == "metro_history") & (sc.metro == name)].set_index("statistic")
        hu = sc[(sc.kind == "scenario") & (sc.metro == name)].housing_units.dropna().iloc[0]
        out[key] = {"own_max": float(h.loc["own_max", "value"]), "recent_mean": float(h.loc["recent_mean_2021_2025", "value"]),
                    "housing_units_2025": float(hu)}
    return out


def scale_rows(add: pd.DataFrame, sizing: str, scenario: str, sp: dict) -> list[dict]:
    from missing_middleware.tod import scale_check as S

    rows = []
    met = add.county.map(metro_of)
    for key in METRO_NAMES:
        m = sp[key]
        for k in M.YEARS:
            a = float(add.loc[(met == key).to_numpy(), f"add_y{k}"].sum())
            r = S.scenario_check(a, m["housing_units_2025"], m["recent_mean"], sp["observed_max"], sp["p95"], m["own_max"])
            rows.append({"check": "scale", "sizing": sizing, "scenario": scenario, "metro": METRO_NAMES[key], "year": M.CALENDAR[k],
                         "addition_homes": round(a, 1), **{x: (round(v, 4) if isinstance(v, float) else v) for x, v in r.items()},
                         "observed_max": round(sp["observed_max"], 4), "p95": round(sp["p95"], 4), "own_max": round(m["own_max"], 4)})
    return rows




def run_net_sizing(L: pd.DataFrame, muni: pd.DataFrame, cp: dict, baseline: pd.DataFrame) -> None:
    ycols = [f"add_y{k}" for k in M.YEARS]
    effects = net_effects(cp)
    stock = float(muni.homes_near_main.sum())
    sp = metro_scale_params()

    def net_rows(base_area: pd.DataFrame, stock_homes: float, eff_map: dict, weights) -> pd.DataFrame:
        a = base_area.reset_index(drop=True)
        w = a.area_id.map(weights).fillna(0.0)
        parts = []
        for sid, (eff, label) in eff_map.items():
            x = M.size_additions(a, "net_effect", stock_homes, eff, w)
            x["scenario"], x["scenario_label"], x["parameter"] = sid, label, eff.five_year_share
            x["timing"] = ", ".join(f"{t:.4f}" for t in eff.timing)
            x["source"] = eff.source
            parts.append(x)
        out = pd.concat(parts, ignore_index=True)
        out["sizing"], out["method"] = "net_effect", "net_effect"
        out["add_2027_2031"] = out[ycols].sum(axis=1)
        out["stock_homes_station_areas"] = stock_homes
        return out

    # Placement (AQ-071, option D): each place's share of the statewide homes = its share of Wisconsin's lot acres
    # within 1/4 mile of qualifying stations (the district is spread at random over that land).
    place = net_base(muni, baseline, "share_near_main")
    qa = quarter_mile_acres(L, muni)
    net = net_rows(place, stock, effects, qa)
    # Ranges: each line's fits or averages with one training place left out (reference/tod_optiond_line.csv)
    rng_rows = {}
    for sid, o in (("little", causal_line("causal_lower_edge")), ("typical", optiond_line("optiond_average")),
                   ("strong", causal_line("upper_average_scaled_15"))):
        e = effects[sid][0]
        rng_rows[sid] = {tag: net_rows(place, stock, {sid: (M.NetEffect(o[tag] / o["stock"], e.timing, e.source), "")}, qa)
                         for tag in ("low", "high")}
    ren = {f"add_y{k}": f"add_{M.CALENDAR[k]}" for k in M.YEARS}
    cols_keep = ["sizing", "scenario", "scenario_label", "parameter", "timing", "source", "area_id", "name", "county",
                 "share_near_stops", "baseline_near_low_2027_2031",
                 "baseline_near_central_2027_2031", "baseline_near_high_2027_2031", *ycols, "add_2027_2031"]
    # Places listed: any lot land in the main-case station areas, any current-law homes near stops, or any addition
    main_land = L[L.band.isin(C.DEFINITION_BANDS["main"])].groupby(["city", "county"], as_index=False).acres.sum()
    main_land = main_land.merge(muni[["area_id", "name", "county"]], left_on=["city", "county"], right_on=["name", "county"])
    has_land = net.area_id.isin(set(main_land.loc[main_land.acres > 0, "area_id"]))
    keep_area = net.groupby("area_id").add_2027_2031.transform(lambda v: v.abs().sum()) > 0
    write(net[has_land | (net.baseline_near_central_2027_2031 > 0) | keep_area][cols_keep].rename(columns=ren).round(4),
          "tod_model_by_area.csv")
    vals = ["baseline_near_low_2027_2031", "baseline_near_central_2027_2031", "baseline_near_high_2027_2031", *ycols, "add_2027_2031"]
    keys = ["sizing", "scenario"]
    write(M.aggregate(net, ["county", *keys], vals).rename(columns=ren).round(4), "tod_model_by_county.csv")
    cw = pd.read_csv(REFERENCE / "adu_model_district_crosswalk.csv", dtype={"area_id": str})
    write(M.to_districts(net, cw, "assembly_district", keys, vals).rename(columns=ren).round(4), "tod_model_by_assembly_district.csv")
    write(M.to_districts(net, cw, "senate_district", keys, vals).rename(columns=ren).round(4), "tod_model_by_senate_district.csv")

    rows = []
    for sid, g in net.groupby("scenario", sort=False):
        base = g.drop_duplicates("area_id")
        bl = {s: float(base[f"baseline_near_{s}_2027_2031"].sum()) for s in ("low", "central", "high")}
        for k in [*M.YEARS, None]:
            col = [f"add_y{k}"] if k else ycols
            add = float(g[col].sum().sum())
            rng = {t: (float(rng_rows[sid][t][col].sum().sum()) if sid in rng_rows else np.nan) for t in ("low", "high")}
            div = 1.0 if k is None else 5.0
            rows.append({"sizing": "net_effect", "scenario": sid, "scenario_label": g.scenario_label.iloc[0],
                         "parameter": float(g.parameter.iloc[0]),
                         "parameter_unit": "extra homes over 2027-2031 as a share of 2020 homes in main-case station areas",
                         "year": M.CALENDAR[k] if k else "2027-2031", "stock_homes_station_areas": stock,
                         "baseline_near_stops_low": bl["low"] / div, "baseline_near_stops_central": bl["central"] / div,
                         "baseline_near_stops_high": bl["high"] / div, "addition": add,
                         "addition_range_low": rng["low"], "addition_range_high": rng["high"],
                         "addition_share_of_stock": add / stock, "with_law_central": bl["central"] / div + add,
                         "timing": g.timing.iloc[0], "source": g.source.iloc[0]})
    state = pd.DataFrame(rows)
    write(state.round(9), "tod_model_statewide.csv")

    # Sensitivities (five-year state totals)
    sens = []

    def add_s(group, sid, desc, df, sizing="net_effect"):
        for scen, g in df.groupby("scenario", sort=False):
            sens.append({"sizing": sizing, "group": group, "sensitivity": sid, "description": desc, "scenario": scen,
                         "parameter": float(g.parameter.iloc[0]),
                         "baseline_near_stops_2027_2031": float(g.drop_duplicates("area_id").baseline_near_central_2027_2031.sum()),
                         "addition_2027_2031": float(g[ycols].sum().sum()),
                         "milwaukee_metro_2027_2031": float(g.loc[g.county.map(metro_of) == "Milwaukee", ycols].sum().sum()),
                         "madison_metro_2027_2031": float(g.loc[g.county.map(metro_of) == "Madison", ycols].sum().sum()),
                         **{f"add_{M.CALENDAR[k]}": float(g[f"add_y{k}"].sum()) for k in M.YEARS}})

    add_s("main", "main", "Net-effect sizing (option D, AQ-071; lines AQ-072, upper AQ-075): statewide lines placed by each place's lot acres within 1/4 mile of rail and rapid stops", net)
    nyr = M.timing_from_ramp(cp["ramp"])
    add_s("law_addition", "ramp_new_york", "Timing: New York rezonings' build-up (the former ramp; timing only, totals unchanged)",
          net_rows(place, stock, {k: (M.NetEffect(e.five_year_share, nyr, e.source), lab) for k, (e, lab) in effects.items()}, qa))
    ny5 = M.timing_from_ramp(cp["ramp_year5_alt"])
    add_s("law_addition", "ramp_year5_alt", "New York ramp with year 5 = mean of years 3-5 (timing only; totals unchanged)",
          net_rows(place, stock, {k: (M.NetEffect(e.five_year_share, ny5, e.source), lab) for k, (e, lab) in effects.items()}, qa))
    add_s("law_addition", "typical_range", "Central (average of the 11 district places) at the low and high ends: each place left out in turn",
          pd.concat([rng_rows["typical"]["low"].assign(scenario="typical_low"), rng_rows["typical"]["high"].assign(scenario="typical_high")]))
    add_s("law_addition", "strong_range", "Upper (average scaled to a 15% district) at the low and high ends: each place left out in turn",
          pd.concat([rng_rows["strong"]["low"].assign(scenario="strong_low"), rng_rows["strong"]["high"].assign(scenario="strong_high")]))
    add_s("law_addition", "little_range", "Lower (edge-test floor) at the low and high ends: 90% interval",
          pd.concat([rng_rows["little"]["low"].assign(scenario="little_low"), rng_rows["little"]["high"].assign(scenario="little_high")]))
    ny = cp["timing_11"]  # what-if lines share the main lines' timing (the smoothed build-up)
    for share in (10, 25):
        o = optiond_line(f"optiond_scaled_{share}")
        add_s("law_addition", f"district_{share}", f"District {share}% of the 1/4-mile land instead of 15% (pooled ratio x {share / 100:.2f}; the option D upper method)",
              net_rows(place, stock, {"strong": (M.NetEffect(o["central"] / o["stock"], ny, f"district {share}%"), f"District {share}%")}, qa))
    o = optiond_line("optiond_little")
    desc = "Option D lower before AQ-072: the best lot model (lot + place traits)"
    add_s("law_addition", "optiond_lower", f"{desc} ({o['central']:,.0f})",
          net_rows(place, stock, {"little": (M.NetEffect(o["central"] / o["stock"], ny, desc), desc)}, qa))
    # AQ-075: the 2x2 readings, the upper line from AQ-072 until 2026-11-03 11:52, are what-ifs
    for sid, line, desc in (("upper_2x2", "causal_upper_2x2", "Upper from AQ-072 to AQ-075: 2x2 (T2b) upzoning with new transit lines"),
                            ("upper_2x2_trend_adjusted", "whatif_2x2_trend_adjusted",
                             "2x2 near new lines minus the fake-years (pre-trend) effect, T2b-PT; the before-reform check failed")):
        o = causal_line(line)
        add_s("law_addition", sid, f"{desc} ({o['central']:,.0f}; {causal_range_text(line)})",
              net_rows(place, stock, {"strong": (M.NetEffect(o["central"] / o["stock"], ny, desc), desc)}, qa))
    o = causal_line("beside_line_age_m3")
    add_s("law_addition", "line_age_matched", f"Beside the central: line-age matched (T2 M3), {o['central']:,.0f}",
          net_rows(place, stock, {"typical": (M.NetEffect(o["central"] / o["stock"], ny, "line-age matched"), "Line-age matched")}, qa))
    # B sensitivity of the rail main line (owner 2026-12-14 22:07; docs/tod/RAIL_MAIN_LINE_PLAN_2026-12-14.md section 5):
    # Route A and CONNECT 1 stops served by their own trips, at the rail rate; counts from scripts/report_tod_brt_tiers.py
    b = pd.read_csv(REFERENCE / "tod_sensitivity_brt_at_rail_rate.csv").iloc[0]
    desc = (f"Bus rapid transit added at the rail rate ({b.central:,.0f}; {b.range_low:,.0f} to {b.range_high:,.0f}): "
            f"{b.label}; {b.post_hoc}; {b.reason}")
    add_s("law_addition", "brt_served_at_rail_rate", desc,
          net_rows(place, stock, {"typical": (M.NetEffect(b.central / o["stock"], ny, "BRT at the rail rate"), "BRT at the rail rate")}, qa))
    # Earlier lines kept as comparisons. The former central (average reform city at 71% coverage), the former little
    # (station-area lot model) and the drift rule are dropped (owner 2026-12-14): each used the team-coded zoning tables.
    add_s("law_addition", "former_strong_auckland", "Former strong line: Auckland (4.11% / 0.752 coverage), its own yearly profile",
          net_rows(place, stock, {"strong": (auckland_effect(), "Auckland (former strong)")}, qa))
    add_s("law_addition", "la_toc_little", "Earlier little line: Los Angeles TOC (0.04 pp over 6 years / 0.61 coverage), for comparison",
          net_rows(place, stock, {"little": (la_toc_effect(cp), "Los Angeles TOC (earlier little)")}, qa))
    add_s("law_addition", "stacy_typical", "Earlier typical line: Stacy et al. 2023 (+0.8% per loosening reform), for comparison",
          net_rows(place, stock, {"typical": (stacy_effect(cp), "Stacy et al. 2023 (earlier typical)")}, qa))
    # Where homes land (the statewide lines do not change; only the split between places, or current law near stops)
    mm = muni.set_index("area_id").name
    coded_qa = qa[qa.index.map(mm).isin(["Milwaukee city", "Madison city"])]
    add_s("where_homes_land", "no_suburbs", "Only the cities of Milwaukee and Madison get homes (their 1/4-mile rail and rapid land)",
          net_rows(place, stock, effects, coded_qa))
    for d, share_col, label in [
            ("rapid_only", "share_near_rapid_half", "Rail and rapid stops only: current law near stops changes; the law's addition does not"),
            ("high", "share_near_high", "High case: current law near stops changes; the law's addition does not"),
            ("b_half", "share_near_b_half", "All 15-minute stops within 1/2 mile: current law near stops changes; the law's addition does not")]:
        add_s("where_homes_land", d, label, net_rows(net_base(muni, baseline, share_col), stock, effects, qa))
    for tag, col in (("baseline_low", "baseline_near_low_2027_2031"), ("baseline_high", "baseline_near_high_2027_2031")):
        g = net.drop_duplicates("area_id")
        for r0 in [r for r in sens if r["sensitivity"] == "main"]:
            sens.append({**r0, "group": "baseline_only", "sensitivity": tag, "description": f"{tag.replace('_', ' ')} (all-housing baseline v4)",
                         "baseline_near_stops_2027_2031": float(g[col].sum())})
    # Census as published for Milwaukee city: the baseline units the Census file misses, all in Milwaukee city, x its
    # near-stop share
    pub = pd.read_csv(REFERENCE / "housing_baseline_sensitivity_published.csv")
    sw = baseline.groupby("structure_type")[["five_year_low", "five_year_central", "five_year_high"]].sum()
    diff = sw["five_year_central"].sum() - pub[pub.structure_type.isin(sw.index)].central.sum()
    mke_share = float(muni.set_index("area_id").loc["muni:5507953000"].share_near_main)
    census = float(net.drop_duplicates("area_id").baseline_near_central_2027_2031.sum()) - diff * mke_share
    for r0 in [r for r in sens if r["sensitivity"] == "main"]:
        sens.append({**r0, "group": "baseline_only", "sensitivity": "census_as_published",
                     "description": "Census as published for Milwaukee city", "baseline_near_stops_2027_2031": census})
    out = pd.DataFrame(sens)
    write(out.round(4), "tod_model_sensitivities.csv")

    # Checks: the scale check of the net-effect lines
    checks = []
    for sid, g in net.groupby("scenario", sort=False):
        checks += scale_rows(g, "net_effect", sid, sp)
    write(pd.DataFrame(checks), "tod_model_checks.csv")

    pd.set_option("display.width", 250)
    print(state[["scenario", "year", "addition", "addition_range_low", "addition_range_high", "addition_share_of_stock"]].round(4).to_string(index=False))
    print(out[["sensitivity", "scenario", "baseline_near_stops_2027_2031", "addition_2027_2031", "milwaukee_metro_2027_2031", "madison_metro_2027_2031"]].round(0).to_string(index=False))
    sc = pd.DataFrame(checks)
    print(sc.groupby(["sizing", "scenario", "metro"]).agg(peak=("total_per_1000", "max"), extra=("extra_per_1000", "max"),
                                                           over_max=("exceeds_observed_max", "sum"), over_p95=("exceeds_p95", "sum"),
                                                           over_own=("exceeds_own_max", "sum")).round(2).to_string())


if __name__ == "__main__":
    main()
