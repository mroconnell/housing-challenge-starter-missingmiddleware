"""ADU model comparison: version N, without Wisconsin local permit data (docs/adu/NO_WI_PERMIT_DATA_PLAN.md).

Runs the adopted engine four ways (adopted; x = 0 only; no Madison floor only; both = version N) and reports
typical adoption (central path, Years 1-5) and the A3 90% range factors around it. With x = 0 the ramp keeps its
adopted rule, (ybar_t - xbar) / (ybar_5 - xbar), recomputed with xbar = 0. Lists every place with its own permit
records whose 2022-2025 rate is above its version N with-law rate.

Outputs: reference/adu_no_wi_permits_summary.csv, reference/adu_no_wi_permits_places.csv,
reference/adu_no_wi_permits_top_moves.csv.
"""
from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_adu_model as m  # noqa: E402
from missing_middleware.model import engine as e  # noqa: E402
from missing_middleware.model.params import area_levels_spec, area_paths  # noqa: E402
from missing_middleware.paths import PROCESSED, REFERENCE  # noqa: E402

_a3 = pd.read_csv(REFERENCE / "adu_causal_a3_range.csv").set_index("version")
A3 = _a3.loc[_a3.index.str.fullmatch(r"t \d+ df x RMS")].iloc[0]   # degrees of freedom follow the test states (6 -> 5, Vermont out)
LO_F, HI_F = float(A3.low) / float(A3.central), float(A3.high) / float(A3.central)
BASELINE_ADOPTED = 786.0


def run(areas, growth, x_zero: bool, no_floor: bool):
    a = areas.copy()
    spec = area_levels_spec(m.PARAMS)
    opt, cfg = spec["option"], spec["config"]
    overrides = {}
    if x_zero:
        a[["x_rate", "x_low", "x_high"]] = 0.0
        rev = pd.read_csv(REFERENCE / "pooled_revision_wi.csv")
        ref = rev[rev["option"].eq(opt) & rev["config"].eq(cfg)].iloc[0]
        for pth, fac in (("lower", m.bottom_states_factor(opt, cfg)), ("central", 1.0), ("upper", float(ref["factor80"]))):
            overrides.setdefault(pth, {})["ramp"] = m.pooled_ramp(opt, cfg, fac, a)
    if no_floor:
        for pth in ("lower", "central", "upper"):
            overrides.setdefault(pth, {})["floor_rate"] = 0.0
    scen = m.load_scenario(**overrides)
    out = e.run(a, scen, growth, m.load_area_levels(), area_paths(m.PARAMS))
    bad = e.check_invariants(out)
    if bad:
        raise SystemExit(f"invariant failures: {bad}")
    return out, scen


def central_total(out) -> tuple[float, float]:
    t = e.five_year_totals(out).set_index("path")
    return float(t.loc["central", "additional_units"]), float(t.loc["central", "baseline_units"])


def main():
    print("counted run started", dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"))
    areas = pd.read_parquet(PROCESSED / "model_baseline/engine_areas.parquet")
    growth = pd.read_parquet(PROCESSED / "model_baseline/engine_baseline_growth.parquet")
    spec = area_levels_spec(m.PARAMS)
    want = m.pooled_ramp(spec["option"], spec["config"], 1.0, areas)
    got = m.load_scenario().paths["central"].ramp
    if max(abs(a - b) for a, b in zip(want, got)) > 5e-5:
        raise SystemExit(f"adopted central ramp {got} != pooled_ramp on adopted areas {want}")
    cases = {"adopted": (False, False), "x = 0 only": (True, False), "no floor only": (False, True),
             "version N (x = 0, no floor)": (True, True)}
    res, outs, ramps = {}, {}, {}
    for name, (xz, nf) in cases.items():
        out, scen = run(areas, growth, xz, nf)
        outs[name] = out
        res[name] = central_total(out)
        ramps[name] = "|".join(f"{v:.4f}" for v in scen.paths["central"].ramp)
    if abs(res["adopted"][0] - float(A3.central)) > 1.0:
        raise SystemExit(f"adopted central {res['adopted'][0]:.1f} != A3 central {float(A3.central):.1f}")
    rows = []
    for name in cases:
        t, b = res[name]
        rows.append({"case": name, "typical_5yr": round(t, 1), "range_low": round(t * LO_F, 1),
                     "range_high": round(t * HI_F, 1), "current_law_baseline_5yr": round(b, 1),
                     "central_ramp": ramps[name], "minus_786": round(t - BASELINE_ADOPTED, 1)})
    s = pd.DataFrame(rows)
    a0, xo, fo, n = (res[k][0] for k in cases)
    s["step_x_first"] = [0, xo - a0, None, n - xo]
    s["step_floor_first"] = [0, None, fo - a0, n - fo]
    s.to_csv(REFERENCE / "adu_no_wi_permits_summary.csv", index=False)
    print(s.to_string())
    print(f"x first: x {xo - a0:+.1f}, then floor {n - xo:+.1f}; floor first: floor {fo - a0:+.1f}, then x {n - fo:+.1f}")

    # places with their own records whose 2022-2025 rate is above their version N with-law rate (central, year 5)
    geo = pd.read_parquet(PROCESSED / "foundation/areas.parquet")[["area_id", "name"]]
    own = areas[areas.x_status.eq("observed") | areas.x_basis.str.contains("observed", na=False)]
    own = own[own.homes > 0]
    yN = outs["version N (x = 0, no floor)"]
    yN = yN[yN.path.eq("central")].groupby("area_id")["y_rate"].max().rename("y_version_n") if "y_rate" in yN \
        else None
    if yN is None:
        lv = m.load_area_levels().set_index("area_id")["y_central"].rename("y_version_n")
        yN = lv
    pl = own[["area_id", "homes", "x_rate", "x_basis"]].merge(yN, on="area_id").merge(geo, on="area_id", how="left")
    pl["permits_a_year_today"] = pl.x_rate * pl.homes / 1000
    pl["x_years"] = pl.x_basis.str.extract(r"(\d{4}-\d{4})", expand=False).fillna("group rate")
    pl["listed"] = pl.x_rate > pl.y_version_n
    pl.round(4).to_csv(REFERENCE / "adu_no_wi_permits_places.csv", index=False)
    print(pl.round(4).to_string())

    # the 10 areas whose central 5-year result moves most
    def by_area(out):
        o = out[out.path.eq("central")]
        return o.groupby("area_id")["additional_units"].sum()
    mv = pd.concat([by_area(outs["adopted"]).rename("adopted"), by_area(outs["version N (x = 0, no floor)"]).rename("version_n")], axis=1)
    mv["change"] = mv.version_n - mv.adopted
    mv = mv.reindex(mv.change.abs().sort_values(ascending=False).index).head(10).reset_index().merge(geo, on="area_id", how="left")
    mv.round(1).to_csv(REFERENCE / "adu_no_wi_permits_top_moves.csv", index=False)
    print(mv.round(1).to_string())


if __name__ == "__main__":
    main()
