"""Run the statewide ADU scenario with the parameters in reference/adu_model_params.json.

Adopted basis (AQ-042, revised by AQ-043 on 2026-10-26): pooled revision option (ii) "cap + A2",
configuration A (California in the between-state common level), per-area levels from
reference/pooled_revision_wi_y_by_area.csv (written by scripts/run_pooled_revision.py), Madison floor
0.2345. Madison followed the observed Madison-like path (params `area_paths`) until AQ-066 (2026-11-01); it now
follows the statewide model like every other place, and the path is a sensitivity (params `area_paths_retired`). AQ-043: the lower is the mean of Rhode Island's and Oregon's levels (every
area's central level x the factor in params `paths.lower.level_from`, 0.6361 since AQ-061); Milwaukee's current-law
rate is its measured 2022-2025 rate (scripts/build_wi_baseline.py); the reference line is the median of all 8
statewide-law states including California, 2031 carried forward. AQ-061 (2026-10-28): the pooled fit divides counts
by reporting shares and codes Washington from local compliance; the allocation top-codes each area's value gap;
measured Wisconsin cities join the current-law group rates.

Inputs: data/processed/model_baseline/engine_areas.parquet, engine_baseline_growth.parquet and their
*_milwaukee_ramp variants (Gate 3 rates; from scripts/build_wi_baseline.py); reference/pooled_revision_wi_y_by_area.csv,
pooled_revision_wi.csv, pooled_revision_stage2_levels.csv, pooled_revision_adoption_line.csv and
pooled_revision_reference_points.csv (scripts/run_pooled_revision.py; AQ-061);
reference/eligible_basis_wi.csv (scripts/run_eligible_basis.py). The multiplicative and California-only cases refit
the adopted pooled model (scripts/run_pooled_revision.py functions; about 3 seconds).
Outputs: data/processed/model_run/results_long.parquet, and summary tables in reference/adu_model_*.csv
(statewide, by year, by county, by context group, by rights basis, by x basis, sensitivities, reference lines and
reference line by year, and the places whose value gap is top-coded: adu_model_value_capped_places.csv).
Run: uv run python scripts/run_adu_model.py
"""
from __future__ import annotations

import json

import pandas as pd

from missing_middleware.model import engine as e
from missing_middleware.model.params import area_levels_spec, area_paths, madison_floor
from missing_middleware.paths import PROCESSED, REFERENCE, ROOT, processed_dir

# Share of today's ADUs already inside the Census permit counts behind the all-housing baseline. Our California HCD vs
# Census BPS check (docs/gate2/CA_COMPARISON_DATA.md, B1) does not identify it statewide: 0 to about 0.5. The owner
# chose 0.42 as a stated, arbitrary assumption (2026-12-15: "a great place to arbitrarily pick a number and state the
# rationale"); 0.42 is the B1 estimate with its zero-ADU baseline from places of 10,000+ one-unit homes.
BPS_ADU_SHARE = 0.42
BPS_ADU_SHARE_RANGE = (0.0, 0.5)

PARAMS = REFERENCE / "adu_model_params.json"
PATH_COLS = {"lower": "engine_lower", "central": "engine_central", "upper": "engine_upper_tau90"}


def load_scenario(path=PARAMS, which="paths", **overrides) -> e.Scenario:
    spec = json.loads(path.read_text())
    floor = madison_floor(path=path)        # one floor for every path (madison_floor in the params file)
    paths = {}
    for name, p in spec[which].items():
        p = {**p, **overrides.get(name, {})}
        paths[name] = e.PathParams(level=p["level"], floor_rate=p.get("floor_rate", floor), spillover=p["spillover"],
                                   ramp=tuple(p["ramp"]))
    return e.Scenario(spec["scenario_id"], paths, {k: v["basis"] for k, v in spec[which].items()})


def lower_rule(path=PARAMS) -> dict:
    """The lower path's level rule (AQ-043): {"relative_to", "states", "factor", ...} from the params file."""
    return json.loads(path.read_text())["paths"]["lower"]["level_from"]


def bottom_states_factor(option: str, config: str, states=None) -> float:
    """Mean of the named states' stage-2 levels (typical place, law in force 4+ years) / the common level, for
    one option x configuration of the pooled revision. Adopted (cap_a2 x A, AQ-065): (0.7545 + 0.6450) / 2 / 1.1236."""
    states = states or lower_rule()["states"]
    st2 = pd.read_csv(REFERENCE / "pooled_revision_stage2_levels.csv")
    st2 = st2[st2.option.eq(option) & st2.config.eq(config) & st2.cluster.isin(states)]
    if len(st2) != len(states):
        raise SystemExit(f"stage-2 levels missing for {states} in {option} x {config}")
    rev = pd.read_csv(REFERENCE / "pooled_revision_wi.csv")
    common = float(rev[rev.option.eq(option) & rev.config.eq(config)]["common_level_k4"].iloc[0])
    return float(st2["level_with_law_k4"].mean()) / common


def _level_rows(option: str, config: str) -> pd.DataFrame:
    y = pd.read_csv(ROOT / area_levels_spec(PARAMS)["file"])
    y = y[y["option"].eq(option) & y["config"].eq(config)]
    if y.empty:
        raise SystemExit(f"no per-area levels for {option} x {config}")
    return y


def load_area_levels(option: str | None = None, config: str | None = None, lower: str = "bottom_states") -> pd.DataFrame:
    """Per-area plateau levels by path; default = the adopted option x configuration in the params file.

    lower="bottom_states" (adopted, AQ-043): y_lower = y_central x bottom_states_factor(option, config), i.e. the mean
    of Rhode Island's and Oregon's levels relative to the common level, with the same within-state differences.
    lower="percentile10": the Gate 3 lower, the 10th percentile of the between-state spread (y_plateau_lower_80).
    """
    spec = area_levels_spec(PARAMS)
    option, config = option or spec["option"], config or spec["config"]
    y = _level_rows(option, config).rename(columns={"y_plateau_lower_80": "y_lower", "y_plateau_central": "y_central",
                                                    "y_plateau_upper_80": "y_upper"})
    if lower == "bottom_states":
        y["y_lower"] = y["y_central"] * bottom_states_factor(option, config)
    elif lower != "percentile10":
        raise ValueError(lower)
    return y[["area_id", "y_lower", "y_central", "y_upper"]]


def pooled_ramp(option: str, config: str, factor: float, ref_areas: pd.DataFrame) -> list[float]:
    """The pooled model's engine-form ramp for a level scaled by `factor`: homes-weighted
    (ybar_t - xbar) / (ybar_year5 - xbar) over the per-area year levels y_k1..y_k5 (pooled_regression.implied_ramp).
    ref_areas supplies homes and current-law rates; since AQ-061 the adopted ramps are computed on the adopted rates."""
    y = _level_rows(option, config)
    a = ref_areas[["area_id", "homes", "x_rate"]].merge(y, on="area_id", validate="1:1")
    if len(a) != len(ref_areas):
        raise SystemExit("per-area year levels do not cover every area")
    H, x = a["homes"].to_numpy(float), a["x_rate"].to_numpy(float)
    yb = [(H * a[f"y_k{k}_central"].to_numpy(float) * factor).sum() / H.sum() for k in range(1, 6)]
    xb = (H * x).sum() / H.sum()
    return [round(min(max((v - xb) / (yb[-1] - xb), 0.0), 1.0), 4) for v in yb]


def revision_ramps(rev: pd.DataFrame, option: str, config: str) -> dict:
    r = rev[rev["option"].eq(option) & rev["config"].eq(config)].iloc[0]
    return {p: {"ramp": [float(v) for v in r[f"ramp_{c.removeprefix('engine_')}"].split("|")]} for p, c in PATH_COLS.items()}


def path_totals(out) -> dict:
    t = e.five_year_totals(out).set_index("path")
    return {p: float(t.loc[p, "additional_units"]) for p in e.PATHS}


def refit_model_sensitivities(areas_by_case: dict) -> dict:
    """Multiplicative-law and California-only-regression cases, recomputed on the given current-law rates.

    Both come from the pooled revision's fitted model (scripts/run_pooled_revision.py: multiplicative() and
    ca_only_regression()); they depend on each place's current-law rate, so they are recomputed here whenever the
    baseline changes. areas_by_case: {name: (engine areas, baseline growth)}. Returns {name: {"multiplicative",
    "ca_only"}}. The fit is the adopted option x configuration (about 3 seconds)."""
    import sys

    import numpy as np  # noqa: F401
    sys.path.insert(0, str(ROOT / "scripts"))
    import run_pooled_regression as rp
    import run_pooled_revision as rv
    from missing_middleware.comparison import pooled_regression as pr

    spec = area_levels_spec(PARAMS)
    d = rp.load()
    panels = rv.ca_panels(d["panel"])
    pan = panels[spec["option"]]
    f = pr.fit_two_stage(rv.build(d, pan), rv.tspec(spec["config"]))
    ca_ds = pd.read_parquet(PROCESSED / "ca_regression/ca_dataset.parquet")
    wiy = pd.read_csv(REFERENCE / "wi_y_by_area.csv")
    out = {}
    for name, (a, g) in areas_by_case.items():
        wi = d["wi"].drop(columns=["x_rate"]).merge(a[["area_id", "x_rate"]], on="area_id", validate="1:1")
        if not wi["area_id"].equals(d["wi"]["area_id"]):
            raise SystemExit("area order changed while recomputing the model sensitivities")
        G = rv.growth_matrix(wi, g)
        out[name] = {"multiplicative": rv.multiplicative(f, wi, d["baseline"]),
                     "ca_only": rv.ca_only_regression(pan, ca_ds, wiy, wi, G, madison_floor())[0]}
    return out


def ramp_without_california() -> dict:
    """The central ramp's Years 1-3 from the adopted 7-state fit, with and without California's rows: exp of the
    year-since-law terms k1-k3 (version N has no baseline, so the engine ramp equals these). City series are left
    out, as in the main fit. Returns {"main": [...], "no_ca": [...]}."""
    import sys

    import numpy as np
    sys.path.insert(0, str(ROOT / "scripts"))
    import run_pooled_regression as rp
    import run_pooled_revision as rv
    from missing_middleware.comparison import pooled_regression as pr

    spec = area_levels_spec(PARAMS)
    d = rp.load()
    p = rv.build(d, rv.ca_panels(d["panel"])[spec["option"]], cities=False)
    p = pr.subset(p, ~p.rows["series"].isin(tuple(pr.CITY_CODING)).to_numpy())
    out = {}
    for name, keep in (("main", np.ones(len(p.rows), bool)), ("no_ca", p.rows["cluster"].ne("CA").to_numpy())):
        f = pr.fit_two_stage(pr.subset(p, keep), rv.tspec(spec["config"]))
        b = dict(zip(f.within_names, f.beta))
        out[name] = [round(float(np.exp(b[k])), 4) for k in ("k1", "k2", "k3")]
    return out


MIN_REF_STATES = 4    # AQ-065: a year's median needs at least 4 states (the cross-scenario rule, AQ-054); was 2


def reference_lines(by_year: pd.DataFrame, homes: float) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Statewide adoption reference lines, applied to Wisconsin: with-law total = homes x rate / 1,000, addition =
    that minus the year's current-law baseline (central engine baseline).

    Adopted (AQ-043): the median observed statewide rate across all 8 statewide-law states, California included,
    by year since the law (reference/pooled_revision_reference_points.csv: California cap+A2 with 2020 = year 1;
    the other seven x0.951 for vacant-lot ADUs, divided by their reporting share, Washington from local compliance;
    AQ-061). A year with fewer than 4 states carries the last median forward (flagged carried_forward; AQ-065, was 2).
    Alternative rows: the Gate 3 seven-state line (California out), with and without the vacant-lot factor
    (reference/pooled_revision_adoption_line.csv), recomputed on the current baseline."""
    base = by_year[by_year.path.eq("central")].sort_values("year")["baseline_units"].to_numpy(float)
    pts = pd.read_csv(REFERENCE / "pooled_revision_reference_points.csv")
    pts["k"] = pts["k"].astype(int)
    rows, last = [], None
    for k in e.YEARS:
        g = pts[pts.k.eq(k)].sort_values("rate")
        if g.cluster.nunique() >= MIN_REF_STATES:
            last = (k, float(g.rate.median()))
            basis, cf = "observed median", False
        else:
            basis, cf = (f"carried forward from year {last[0]} ({2026 + last[0]}): only "
                         f"{', '.join(g.cluster) or 'no state'} has a year {k}"), True
        rate = last[1]
        tot = homes * rate / 1000
        rows.append({"line": "8_state_median", "year_since_law": k, "forecast_year": 2026 + k,
                     "n_states": int(g.cluster.nunique()),
                     "states": ", ".join(f"{c} {r:.4f}" for c, r in zip(g.cluster, g.rate)),
                     "median_rate": round(rate, 4), "basis": basis, "carried_forward": cf,
                     "with_law_total": tot, "baseline": base[k - 1], "additional": tot - base[k - 1]})
    al = pd.read_csv(REFERENCE / "pooled_revision_adoption_line.csv")
    for variant, name in (("vacant_lot_x0.951", "7_state_median"), ("as_reported", "7_state_median_as_reported")):
        v = al[al.variant.eq(variant)].sort_values("year")
        n7 = pts[pts.cluster.ne("CA")].groupby("k").cluster.nunique()
        for k, rate in zip(v.year.astype(int), v.median_rate.astype(float)):
            tot = homes * rate / 1000
            n = int(n7.get(k, 0))
            rows.append({"line": name, "year_since_law": k, "forecast_year": 2026 + k, "n_states": n, "states": "",
                         "median_rate": rate, "basis": "observed median" if n else "carried forward from year 4",
                         "carried_forward": n == 0, "with_law_total": tot, "baseline": base[k - 1],
                         "additional": tot - base[k - 1]})
    ly = pd.DataFrame(rows)
    labels = {
        "8_state_median": ("statewide adoption: median observed path of all 7 statewide-law states incl. California (Vermont out, owner 2026-12-10; the id keeps its old name) "
                           "(California cap+A2, 2020 = year 1; others x0.951 for vacant-lot ADUs); 2031 carried forward "
                           "from 2030", True),
        "7_state_median": ("statewide adoption, 6 states without California (Gate 3 line; vacant-lot rule x0.951; id keeps its old name)", False),
        "7_state_median_as_reported": ("statewide adoption, 6 states without California, as reported (no vacant-lot "
                                       "rule)", False),
    }
    summ = []
    for name, (lab, adopted) in labels.items():
        g = ly[ly.line.eq(name)].sort_values("year_since_law")
        obs = g[~g.carried_forward]
        summ.append({"line": lab, "line_id": name, "adopted": adopted,
                     "rate_years_1_5": "|".join(f"{v:.4f}" for v in g.median_rate),
                     "additional_5yr": round(g.additional.sum(), 1),
                     "additional_by_year": "|".join(f"{v:.1f}" for v in g.additional),
                     "n_states_by_year": "|".join(str(v) for v in g.n_states),
                     "carried_forward_years": "|".join(str(v) for v in g.loc[g.carried_forward, "forecast_year"]),
                     "additional_observed_years": round(obs.additional.sum(), 1),
                     "observed_years": f"{obs.forecast_year.min()}-{obs.forecast_year.max()}"})
    return pd.DataFrame(summ), ly.round(4)


def main():
    areas = pd.read_parquet(PROCESSED / "model_baseline/engine_areas.parquet")
    growth = pd.read_parquet(PROCESSED / "model_baseline/engine_baseline_growth.parquet")
    # Since AQ-061 the pooled revision runs on the adopted current-law rates (scripts/run_pooled_revision.py reads
    # engine_areas.parquet), so the stored ramps and the engine reproduction check use them too (until then both used
    # the Gate 3 rates, engine_areas_milwaukee_ramp.parquet, which remain a baseline sensitivity case only).
    geo = pd.read_parquet(PROCESSED / "foundation/areas.parquet")[["area_id", "name", "parent_county_id", "context_group"]]
    spec = area_levels_spec(PARAMS)
    opt0, cfg0 = spec["option"], spec["config"]
    rev = pd.read_csv(REFERENCE / "pooled_revision_wi.csv")
    ref = rev[rev["option"].eq(opt0) & rev["config"].eq(cfg0)].iloc[0]
    params = json.loads(PARAMS.read_text())
    scen = load_scenario()
    levels = load_area_levels()
    apaths = area_paths(PARAMS)
    missing = set(apaths["area_id"]) - set(areas["area_id"])
    if missing:
        raise SystemExit(f"area_paths name unknown areas: {sorted(missing)}")

    # check: the stored lower factor and every stored ramp follow from the files
    fac_low = bottom_states_factor(opt0, cfg0)
    if abs(fac_low - lower_rule()["factor"]) > 1e-4:
        raise SystemExit(f"lower factor {fac_low:.5f} != params {lower_rule()['factor']}")
    for pth, fac in (("lower", fac_low), ("central", 1.0), ("upper", float(ref["factor80"]))):
        want = pooled_ramp(opt0, cfg0, fac, areas)
        got = params["paths"][pth]["ramp"]
        if max(abs(a - b) for a, b in zip(want, got)) > 6e-4:
            raise SystemExit(f"{pth} ramp {got} does not follow from the per-area year levels {want}")

    out = e.run(areas, scen, growth, levels, apaths)
    problems = e.check_invariants(out)
    if problems:
        raise SystemExit(f"invariant failures: {problems}")

    # check: on the adopted current-law rates, with the Gate 3 lower and without the Madison path, the engine
    # reproduces the revision runner's totals
    scen_g3 = load_scenario(**revision_ramps(rev, opt0, cfg0))
    lv_g3 = load_area_levels(lower="percentile10")
    pooled_g3 = path_totals(e.run(areas, scen_g3, growth, lv_g3))
    for p, c in PATH_COLS.items():
        if abs(pooled_g3[p] - ref[c]) > 2.0:     # ramps are stored to 4 decimals
            raise SystemExit(f"engine {p} {pooled_g3[p]:.1f} does not reproduce pooled_revision_wi.csv {ref[c]:.1f}")

    od = processed_dir("model_run")
    out.to_parquet(od / "results_long.parquet", index=False)
    out = out.merge(geo, on="area_id", how="left")
    state = e.five_year_totals(out)
    state.to_csv(REFERENCE / "adu_model_statewide.csv", index=False)
    by_year = out.groupby(["path", "year"])[["baseline_units", "additional_units"]].sum().reset_index()
    by_year.to_csv(REFERENCE / "adu_model_statewide_by_year.csv", index=False)
    for key, fn in (("parent_county_id", "by_county"), ("context_group", "by_context"), ("rights_basis", "by_rights_basis"),
                    ("x_basis", "by_x_basis")):
        e.five_year_totals(out, [key]).to_csv(REFERENCE / f"adu_model_{fn}.csv", index=False)

    # ---------------- named sensitivities ----------------
    # moves: which number the case changes. "statewide addition" = the permits the law adds statewide;
    # "baseline only" = only the current-law rate changes (the addition then moves the other way by about as much);
    # "local distribution only" = where permits land, with the statewide addition nearly unchanged (value top-code case).
    main_t = path_totals(out)
    base5 = float(state["baseline_units"].iloc[0])
    sens = []

    def add(change, moves, description, kind, madison, t, source, baseline=base5):
        def v(p):
            return round(t[p], 1) if t.get(p) is not None else None
        sens.append({"change": change, "moves": moves, "description": description, "kind": kind, "madison": madison,
                     "lower_additional_5yr": v("lower"), "central_additional_5yr": v("central"),
                     "upper_additional_5yr": v("upper"),
                     "difference_lower": round(t["lower"] - main_t["lower"], 1) if t.get("lower") is not None else None,
                     "difference_central": round(t["central"] - main_t["central"], 1),
                     "difference_upper": round(t["upper"] - main_t["upper"], 1) if t.get("upper") is not None else None,
                     "baseline_5yr": round(baseline, 1), "source": source})

    def run_t(a=areas, g=growth, sc=scen, lv=levels, ap=apaths):
        o = e.run(a, sc, g, lv, ap)
        return path_totals(o), float(e.five_year_totals(o)["baseline_units"].iloc[0])

    add("adopted: pooled revision (ii) cap+A2, configuration A, the 7 law states only, no Wisconsin permit data or coded "
        "rules (owner, 2026-12-14), no vacant-lot share (owner, 2026-12-15); lower = mean of Rhode Island and Oregon", "none (adopted)",
        "The three scenarios as adopted.", "engine", "statewide model", main_t, "this run")
    t10, _ = run_t(sc=load_scenario(lower={"ramp": revision_ramps(rev, opt0, cfg0)["lower"]["ramp"]}),
                   lv=load_area_levels(lower="percentile10"))
    f80 = float(ref["factor80"])
    add(f"Lower as a statistical 10th percentile of the between-state spread (the Gate 3 lower: central levels / {f80:.3f})",
        "statewide addition",
        "The lower scenario is set at the 10th percentile of how much the seven statewide-law states' levels differ "
        f"(every place's central level divided by {f80:.3f}), as at Gate 3, instead of the average of the two slowest "
        "states, Rhode Island and Oregon. That level is below every statewide-law state's. Only the lower changes.",
        "engine", "statewide model", {"lower": t10["lower"], "central": main_t["central"], "upper": main_t["upper"]},
        "reference/pooled_revision_wi_y_by_area.csv (y_plateau_lower_80) and pooled_revision_wi.csv (ramp_lower)")
    retired = json.loads(PARAMS.read_text())["area_paths_retired"]["madison_like_path"]
    ml_path = pd.DataFrame([{"override": "madison_like_path", "area_id": a, "year": t, "rate": float(r)}
                            for a in retired["area_ids"] for t, r in enumerate(retired["rates"], start=1)])
    tm, _ = run_t(ap=ml_path)
    add("Madison on the path of similar cities in Washington and Oregon (before AQ-066)", "statewide addition",
        "Madison follows the path that similar cities in Washington and Oregon took after their statewide laws, instead "
        "of the statewide estimate every other place follows (the treatment from 2026-10-25 to 2026-11-01). This changes "
        "Madison's addition only, and through it the statewide total.",
        "engine", "Madison-like path", tm, "engine with the retired area path (params area_paths_retired)")
    for lab, opt, cfg, what in (
            ("California out of the common level (configuration B)", "cap_a2", "B_ca_out_of_common_level",
             "The seven states' typical level is set without California. The central falls, and Strong adoption falls "
             "most, because California is the state that stretches the range upward. This alternative predicted the "
             "held-out states less well."),
            ("LA-calibrated multifamily correction (option iii, configuration A)", "cap_la_calibrated",
             "A_ca_in_common_level",
             "California's counts include ADUs on apartment and other multifamily properties, which the benchmark law "
             "does not allow. This removes more of them, using Los Angeles County parcel records.")):
        rr = revision_ramps(rev, opt, cfg)
        rr["lower"] = {"ramp": pooled_ramp(opt, cfg, bottom_states_factor(opt, cfg), areas)}
        t, _ = run_t(sc=load_scenario(**rr), lv=load_area_levels(opt, cfg))
        add(lab, "statewide addition", what + " The lower is the same Rhode Island and Oregon average, taken from this fit.",
            "engine", "statewide model", t, f"reference/pooled_revision_wi_y_by_area.csv ({opt} x {cfg})")
    # AQ-062 Vermont options removed 2026-12-10: Vermont is out of the adopted fit (owner), so both are the central.
    # AQ-061 measurement and coding choices, each switched back alone (and all together), refitted
    for opt, lab, what in (
            ("cap_a2|no_coverage", "no reporting-share correction (counts divided by every home in the state)",
             "Maine, Massachusetts, Rhode Island 2025 and Utah report permits only for the towns that answered, but the "
             "rate divides them by every single-family home in the state. Here the counts are not scaled up for the "
             "towns that did not report (the Gate 4 treatment). Non-reporting towns are probably smaller and quieter, "
             "so the true figure is likely between this case and the adopted one."),
            ("cap_a2|coverage_me_ma_ri_only", "reporting-share correction for Maine, Massachusetts and Rhode Island only "
             "(Utah not corrected)",
             "Utah's share of homes in reporting places (about 80%) is computed here from the report lists; the other "
             "three use published town or population shares. This case leaves Utah uncorrected."),
            ("cap_a2|wa_from_enactment", "Washington's law years counted from enactment (July 2023), not local compliance",
             "Washington's cities had to adopt compliant rules only from mid-2025. This case counts its law years from "
             "the 2023 enactment instead, as at Gate 4, so two years under old local rules count as law years."),
            ("cap_a2|gate4_coding", "all three AQ-061 comparison-state changes undone (no coverage correction, Washington "
             "from enactment; Massachusetts a full year)",
             "The comparison-state counts and coding as at Gate 4, on today's current-law rates."),
            ("cap_a2|homes_2020_24_every_year", "every comparison year read against 2020-2024 homes (not year-matched)",
             "Each comparison rate divides permits by single-family homes. The adopted fit matches homes to the year, "
             "from ACS 2020-2024 homes moved back or forward by one-unit building permits (AQ-064). Here every year "
             "uses 2020-2024 homes, as before AQ-064, so early years read a little low and 2025-2026 a little high."),
            ("cap_a2|before_aq065_coding", "law years coded as before AQ-065 (Vermont by year built, Oregon from 2019, "
             "Seattle 2024 as a law year)",
             "The adopted fit counts a law year only where the state law changed a place's rules, and counts Vermont's "
             "ADUs by permit year (AQ-065). This case restores the earlier coding; the no-reform trend stays."),
            ("cap_a2|with_cities", "states and cities: the 5 city series back in the fit (adopted until 2026-12-14)",
             "Seattle, Portland, Austin, Denver and Minneapolis rejoin the 7 law states as fitting points. The Washington "
             "and Oregon series leave Seattle and Portland out, so nothing is counted twice. The main fit uses the 7 "
             "states only (owner, 2026-12-14)."),
            ("cap_a2|with_vacant_lot", "vacant-lot share removed (state counts reduced by 4.9%; main until 2026-12-15)",
             "The state counts include ADUs built together with a new house on an empty lot. The main fit keeps them "
             "all (owner, 2026-12-15). This case removes 4.9% of each statewide count, the median share in 18 cities "
             "split by demolition records (Portland, Denver, Minneapolis and 15 California cities)."),
            ("cap_a2|coverage_me_homes_estimate", "Maine's reporting share as a homes share (0.62, not 0.73)",
             "Maine's published share (0.73) counts people in the 182 reporting towns; no town list is published. "
             "Reporting towns are mostly the larger ones, and the largest towns holding 73% of Maine's people hold "
             "62% of its single-family homes. This case divides Maine's 2025 count by 0.62.")):
        rr = revision_ramps(rev, opt, cfg0)
        rr["lower"] = {"ramp": pooled_ramp(opt, cfg0, bottom_states_factor(opt, cfg0), areas)}
        t, _ = run_t(sc=load_scenario(**rr), lv=load_area_levels(opt, cfg0))
        add(lab, "statewide addition", what + " The lower is the Rhode Island and Oregon average from this fit.",
            "engine", "statewide model", t, f"reference/pooled_revision_wi_y_by_area.csv ({opt} x {cfg0})")
    t, _ = run_t(lv=load_area_levels("cap_a2|no_value_cap", cfg0))
    add("no top-code on the value gap (small high-value villages keep their extrapolated levels)",
        "local distribution only",
        "Eight areas (7 villages and towns, 2,852 homes) have home values further above Wisconsin's average than any "
        "California place is above California's. The adopted allocation top-codes their gap at California's largest "
        "(+1.01 in log terms). Without it they keep levels up to 7.6 per 1,000 homes per year. The statewide total "
        "barely moves; permits move between places.", "engine", "statewide model", t,
        f"reference/pooled_revision_wi_y_by_area.csv (cap_a2|no_value_cap x {cfg0})")
    t, _ = run_t(sc=load_scenario(central={"ramp": [1, 1, 1, 1, 1]}))
    r_c = params["paths"]["central"]["ramp"]
    add("no ramp (full rate from 2027)", "statewide addition",
        f"In the adopted model the law reaches about {r_c[0]:.0%}, {r_c[1]:.0%} and {r_c[2]:.0%} of its full effect in "
        "2027, 2028 and 2029 (central), as it did in other states. Here it is at full strength from the first year.",
        "engine", "statewide model", {"central": t["central"]}, "engine, central ramp set to 1")
    # Ramp learned without California (owner, 2026-12-17): the year-since-law terms refitted on the 6 other states.
    # In version N (no baseline) the engine ramp is exp(year term), so the main fit must give back the stored ramp.
    rk = ramp_without_california()
    if max(abs(a - b) for a, b in zip(rk["main"], r_c[:3])) > 6e-4:
        raise SystemExit(f"main fit's year terms {rk['main']} do not give the stored central ramp {r_c[:3]}")
    rn = rk["no_ca"]
    # This ramp falls a little from Year 1 to Year 3, which the engine's ramp rule (non-decreasing) does not allow, so
    # the case is arithmetic: with no baseline each year's addition is the full-strength year times that year's ramp.
    cy = by_year[by_year.path.eq("central")].sort_values("year")["additional_units"].to_numpy(float)
    full = cy[3]
    if abs(full * sum(r_c) - main_t["central"]) > 2.0 or abs(cy[4] - full) > 1e-6:
        raise SystemExit("central by year is not the full-strength year times the stored ramp")
    t = {"central": full * (sum(rn) + 2.0)}
    add("ramp learned without California (Oregon, Utah and the other states only)", "statewide addition",
        f"The slow start is learned from the 6 states other than California. It reaches {rn[0]:.0%}, {rn[1]:.0%} and "
        f"{rn[2]:.0%} of the full effect in 2027, 2028 and 2029, against {r_c[0]:.0%}, {r_c[1]:.0%} and {r_c[2]:.0%} "
        "in the main. Only Oregon (Years 1-3) and Utah (Years 2-4) have more than one year after their law, and no "
        "state outside California has both an early year and Year 4 or later, so this ramp is weakly pinned down.",
        "arithmetic", "statewide model", t,
        "full-strength central year x (ramp without California + 2); year-since-law terms refitted without "
        "California's rows (run_adu_model.ramp_without_california)")
    rural_ids = set(geo.loc[geo.context_group.isin(["rural", "small_community"]), "area_id"])
    lv2 = levels.copy()
    floor = madison_floor()
    lv2.loc[lv2.area_id.isin(rural_ids), "y_central"] = floor
    t, _ = run_t(lv=lv2)
    # (case dropped 2026-12-14: it needs Wisconsin permit data or today's rates, which the main no longer uses)
    eb = pd.read_csv(REFERENCE / "eligible_basis_wi.csv")
    r = eb[eb["run"].eq("denominator without one-unit attached homes")].iloc[0]
    # (case dropped 2026-12-14: it needs Wisconsin permit data or today's rates, which the main no longer uses)
    refit = refit_model_sensitivities({"adopted": (areas, growth)})
    for k, col in (("multiplicative", "sens_multiplicative"), ("ca_only", "sens_ca_only_regression")):
        if abs(refit["adopted"][k] - float(ref[col])) > 0.5:
            raise SystemExit(f"{k}: refit {refit['adopted'][k]:.1f} != pooled_revision_wi.csv {ref[col]:.1f}")
    # (case dropped 2026-12-14: it needs Wisconsin permit data or today's rates, which the main no longer uses)
    add("California-only market regression (refitted on cap+A2 counts)", "statewide addition",
        "Wisconsin places are predicted from a model fitted on California cities alone, where cities like Madison "
        "responded weakly. A downside case.", "model", "regression like every place",
        {"central": refit["adopted"]["ca_only"]},
        "scripts/run_pooled_revision.py ca_only_regression(), on the adopted current-law rates")

    # Today's ADUs (owner, 2026-12-14): the main uses no Wisconsin permit data and no coded rules (x = 0). This case
    # subtracts today's ADUs again, with the rates from permits and coded rules (engine_areas_today.parquet), as the
    # tool did until 2026-12-14. The baseline-only cases that varied today's rates left with them.
    today = pd.read_parquet(PROCESSED / "model_baseline/engine_areas_today.parquet")
    t, b = run_t(a=today)
    add("minus today's ADUs: Wisconsin permit data and coded rules (the tool's main until 2026-12-14)", "statewide addition",
        "Subtracts the ADUs Wisconsin would permit anyway, using permits from 11 Wisconsin cities and villages and the "
        "coded rules of 37 places, both removed from the main numbers. The result counts extra ADUs over today instead "
        "of all ADUs the law produces.", "engine", "statewide model", t,
        "engine on data/processed/model_baseline/engine_areas_today.parquet", baseline=b)
    # Overlap with the all-housing baseline (owner, 2026-12-15): the Census permit counts behind that baseline already
    # hold part of today's ADUs. Share: BPS_ADU_SHARE, a chosen assumption (range 0 to 0.5 stated). The overlap scales
    # the engine's floored minus-today difference (main - minus-today, per path), not the raw baseline (audit).
    sh, (s_lo, s_hi) = BPS_ADU_SHARE, BPS_ADU_SHARE_RANGE
    gap = {p: main_t[p] - t[p] for p in ("lower", "central", "upper")}
    add(f"minus ADUs already in Census permit counts ({sh:.0%} of today's, a chosen assumption)", "statewide addition",
        f"The all-housing baseline comes from Census permit counts, which already hold some of the ADUs Wisconsin "
        f"permits today. How many is not known: in California, 2018-2025, between none and about half of ADUs appear "
        f"in those counts, varying by city, and Wisconsin permit offices' practice is unknown. We assume {sh:.0%}, a "
        f"judgment call within that range. This case removes {sh:.0%} of today's ADUs ({gap['central']:,.0f} over "
        f"Years 1-5 net, from Wisconsin permit data) so the ADU line can be added to the baseline without counting them "
        f"twice. From {s_lo:.0%} to {s_hi:.0%}: {main_t['central'] - s_hi * gap['central']:,.0f} to "
        f"{main_t['central'] - s_lo * gap['central']:,.0f}. Source: our comparison of California HCD Table A2 ADU "
        f"permits with Census Building Permits Survey counts for the same places (docs/gate2/CA_COMPARISON_DATA.md, "
        f"section B1; scripts/build_ca_comparison_data.py).", "arithmetic",
        "statewide model", {p: main_t[p] - sh * gap[p] for p in gap},
        "main minus 0.42 x (main - minus-today case); share: owner's assumption 2026-12-15 within the 0 to 0.5 of "
        "docs/gate2/CA_COMPARISON_DATA.md B1", baseline=b)
    sdf = pd.DataFrame(sens)
    sdf.to_csv(REFERENCE / "adu_model_sensitivities.csv", index=False)

    # ---------------- flag: places whose value gap is top-coded (AQ-061) ----------------
    yl = _level_rows(opt0, cfg0)
    capped = yl[yl["value_capped"].astype(bool)][["area_id", "value_gap_log", "value_gap_cap_log",
                                                     "y_plateau_central_uncapped", "y_plateau_central"]]
    o_nc = e.run(areas, scen, growth, load_area_levels("cap_a2|no_value_cap", cfg0), apaths)
    a_nc = o_nc[o_nc.path.eq("central")].groupby("area_id")["additional_units"].sum().rename("central_additional_5yr_uncapped")
    a_c = out[out.path.eq("central")].groupby("area_id")["additional_units"].sum().rename("central_additional_5yr")
    capped = (capped.merge(geo, on="area_id").merge(areas[["area_id", "homes"]], on="area_id")
              .join(a_nc, on="area_id").join(a_c, on="area_id"))
    capped.insert(0, "flag", "value gap above California's maximum: top-coded for allocation")
    capped.round(4).to_csv(REFERENCE / "adu_model_value_capped_places.csv", index=False)

    # ---------------- reference lines ----------------
    homes = float(areas["homes"].sum())
    lines, line_by_year = reference_lines(by_year, homes)
    lines.to_csv(REFERENCE / "adu_model_reference_lines.csv", index=False)
    line_by_year.to_csv(REFERENCE / "adu_model_reference_line_by_year.csv", index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_colwidth", 60)
    print(state.round(1).to_string(index=False))
    print(by_year.round(1).to_string(index=False))
    print(lines.drop(columns=["line"]).to_string(index=False))
    print(sdf[["change", "moves", "lower_additional_5yr", "central_additional_5yr", "upper_additional_5yr",
               "difference_central", "baseline_5yr"]].to_string(index=False))


if __name__ == "__main__":
    main()
