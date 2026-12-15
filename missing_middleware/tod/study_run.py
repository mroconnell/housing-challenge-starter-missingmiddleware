"""The counted TOD study-set run the tool shows (owner, 2026-12-14: "the new TOD run is great ... so merge it all").

Set 1 only: the 11 original places (docs/tod/STUDY_SET_RUN_2026-12-11.md, audit cleared). The post hoc set 3 never
enters the tool. The scripted-only rerun of 2026-12-14 (reference/tod_run_2026-12-14_scripted_headline.csv) gave the
same numbers; tests/test_tod_study_run.py checks that they agree.

Nothing here re-estimates an effect: it reads the run's committed outputs.
- central: the 11-place average effect within 1/4 mile, extra homes per 100 lot acres a year, and its Wisconsin
  homes over Years 1-5 (effect x the Wisconsin factor; the run used 299.01 = 4,874.1 / 100 x 5 x 1.2269 -> 10,230)
- statewide land scale (owner Ryan, 2026-12-14; docs/tod/STATEWIDE_LAND_SCALE_PLAN_2026-12-14.md): the run's Wisconsin
  numbers (central, range, leave one out) are rescaled from the run's land scale (1.2269) to the current one, read from
  reference/tod_optiond_line.csv (statewide_scale, from reference/tod_statewide_land_scale.csv). Effects and counts are
  unchanged.
- range: the real result minus the 95th and the 5th percentile of 10,000 shared-draw fake stop sets (3,830 to 16,745)
- leave one place out: 7,545 to 12,232
- the upper line and the district-size what-ifs, by the same formula as before (scripts/build_tod_optiond_line.py): the
  places' pooled effect per share of land zoned (sum of effects / sum of lot shares) x the district share x the same
  Wisconsin factor; range = each of the 11 places left out in turn. Set 1's place effects and lot shares
  (reference/tod_run_2026-12-11_lot_vs_acre_share.csv; Austin from its primary source, the city land-use swap).
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd

from missing_middleware.paths import REFERENCE

HEADLINE_FILE = "tod_run_2026-12-11_headline.csv"
PLACE_FILE = "tod_run_2026-12-11_place_effects.csv"
SHARE_FILE = "tod_run_2026-12-11_lot_vs_acre_share.csv"
SCRIPTED_FILE = "tod_run_2026-12-14_scripted_headline.csv"
SET = "set1"
INPUTS = [f"reference/{HEADLINE_FILE}", f"reference/{PLACE_FILE}", f"reference/{SHARE_FILE}",
          "reference/tod_optiond_line.csv", "reference/tod_statewide_land_scale.csv"]
RUN_SCALE = 1.2269          # the land scale inside the run's Wisconsin numbers (its factor 4,874.1 / 100 x 5 x 1.2269)
RUN_ACRES = 4874.1
# place in the place-effects file -> city in the share file (Austin: its primary source; owner-locked before the run)
SHARE_CITY = {"New York (23 rezonings)": "New York", "Philadelphia (83 rezonings)": "Philadelphia",
              "austin_2009": "austin_2009 (city land-use swap, primary)"}
SCALED = {"optiond_average_scaled_15": 0.15, "optiond_scaled_10": 0.10, "optiond_scaled_25": 0.25}
RUN_LABEL = "study-set run of 2026-12-11, set 1 (11 original places)"


@lru_cache(maxsize=None)
def land_factor() -> float:
    """Wisconsin homes over Years 1-5 per unit of effect at the current land scale: A / 100 x 5 x s."""
    od = pd.read_csv(REFERENCE / "tod_optiond_line.csv").set_index("line").loc["optiond_average"]
    return float(od.wi_acres_quarter) / 100 * 5 * float(od.statewide_scale)


def land_ratio() -> float:
    """Current land factor / the run's (s_new / 1.2269 while A stays 4,874.1)."""
    return land_factor() / (RUN_ACRES / 100 * 5 * RUN_SCALE)


@lru_cache(maxsize=None)
def headline() -> dict:
    """Set 1's headline row at the current land scale: central, range, fake-sets count and leave-one-place-out ends."""
    h = dict(headline_as_run())
    k = land_ratio()
    for c in ("central", "range_low", "range_high", "loo_low", "loo_high"):
        h[c] = h[c] * k
    return h


@lru_cache(maxsize=None)
def headline_as_run() -> dict:
    """Set 1's headline row as the run wrote it (land scale 1.2269)."""
    h = pd.read_csv(REFERENCE / HEADLINE_FILE)
    row = h[h["set"] == SET]
    if len(row) != 1 or str(row["post_hoc"].iloc[0]) not in ("", "nan"):
        raise ValueError(f"{HEADLINE_FILE}: expected one counted (not post hoc) {SET} row")
    x = row.iloc[0]
    return {
        "places": int(x["slots"]),
        "effect_per_100_acres": float(x["central_per_100_acres_year"]),
        "central": float(x["central_wi_homes"]),
        "range_low": float(x["range_low_wi_homes"]), "range_high": float(x["range_high_wi_homes"]),
        "fake_sets": int(x["fake_sets"]), "fake_sets_at_or_above": int(x["fake_sets_at_or_above_real"]),
        "loo_low": float(x["loo_low_wi_homes"]), "loo_high": float(x["loo_high_wi_homes"]),
        "reading": str(x["reading"]),
    }


@lru_cache(maxsize=None)
def place_effects() -> dict:
    """Set 1's per-place effects within 1/4 mile (extra homes per 100 lot acres a year), keyed by the run's place name."""
    p = pd.read_csv(REFERENCE / PLACE_FILE)
    p = p[(p["set"] == SET) & (p["level"] == "place")]
    return {str(k): float(v) for k, v in zip(p["place"], p["effect_per_100_acres_year"])}


@lru_cache(maxsize=None)
def lot_shares() -> dict:
    """Set 1's share of the lots within 1/4 mile in each place's district (the lot share, as coverage_diff before)."""
    sh = pd.read_csv(REFERENCE / SHARE_FILE).set_index("city")["lot_share"]
    return {p: float(sh[SHARE_CITY.get(p, p)]) for p in place_effects()}


def factor() -> float:
    """Wisconsin homes over Years 1-5 per unit of effect (extra homes per 100 lot acres a year): about 299.0."""
    h = headline()
    return h["central"] / h["effect_per_100_acres"]


def run_factor() -> float:
    """The run's own factor (about 299.0), for checks against its committed files."""
    h = headline_as_run()
    return h["central"] / h["effect_per_100_acres"]


def _scaled(d: pd.DataFrame, share: float | None) -> float:
    if share is None:  # the straight-line check at 15%
        b, a = np.polyfit(d["share"], d["eff"], 1)
        return float((a + b * 0.15) * factor())
    return float(d["eff"].sum() / d["share"].sum() * share * factor())


def scaled_lines() -> dict:
    """{line: (homes, leave-one-place-out low, high, effect per 100 lot acres a year)} for the scaled lines."""
    e, sh = place_effects(), lot_shares()
    d = pd.DataFrame({"eff": pd.Series(e), "share": pd.Series(sh)})
    out = {}
    for line, share in (*SCALED.items(), ("optiond_linear_fit_15", None)):
        loo = [_scaled(d.drop(index=c), share) for c in d.index]
        out[line] = (_scaled(d, share), min(loo), max(loo), _scaled(d, share) / factor())
    return out


def causal_table() -> pd.DataFrame:
    """reference/tod_causal_lines.csv indexed by line, with the upper line (upper_average_scaled_15) from set 1."""
    cl = pd.read_csv(REFERENCE / "tod_causal_lines.csv").set_index("line")
    v, lo, hi, eff = scaled_lines()["optiond_average_scaled_15"]
    cl.loc["upper_average_scaled_15", ["effect_per_100_acres", "extra_homes_2027_2031", "range_low", "range_high", "loo_low", "loo_high"]] = [
        round(eff, 3), round(v, 1), round(lo, 1), round(hi, 1), round(lo, 1), round(hi, 1)]
    cl.loc["upper_average_scaled_15", "note"] = f"average scaled to a 15% district by the pooled ratio: {RUN_LABEL}"
    return cl


def optiond_table() -> pd.DataFrame:
    """reference/tod_optiond_line.csv indexed by line, with the central row (optiond_average) taken from the run.

    The central row and the scaled rows (15%, 10%, 25%, straight line at 15%) come from set 1. The former lower
    (optiond_little, a lot model) is an earlier result and stays as committed."""
    od = pd.read_csv(REFERENCE / "tod_optiond_line.csv").set_index("line")
    h = headline()
    od.loc["optiond_average", ["extra_homes_2027_2031", "range_low", "range_high", "mean_effect_per_100_acres"]] = [
        round(h["central"], 1), round(h["loo_low"], 1), round(h["loo_high"], 1), round(h["effect_per_100_acres"], 4)]
    od.loc["optiond_average", "places"] = h["places"]
    od.loc["optiond_average", "note"] = f"average rule (central): {RUN_LABEL}"
    od.loc["optiond_average", "mean_district_share"] = round(float(np.mean(list(lot_shares().values()))), 3)
    for line, (v, lo, hi, _) in scaled_lines().items():
        od.loc[line, ["extra_homes_2027_2031", "range_low", "range_high"]] = [round(v, 1), round(lo, 1), round(hi, 1)]
        od.loc[line, ["mean_effect_per_100_acres", "mean_district_share", "places"]] = od.loc["optiond_average", ["mean_effect_per_100_acres", "mean_district_share", "places"]].tolist()
    return od
