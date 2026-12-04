"""TOD comparison scenario "net within 1 mile of stops" (docs/tod/SHIFT_TEST_PLAN.md section 3; Ryan's "go" 2026-12-04).
Arithmetic on committed files only; no new counts.

The central line counts extra homes within 1/4 mile only. If the reform pulled building away from land 1/4 to 1 mile
out, those rings lose homes. This line adds the measured effect in the two outer rings, the same way as the central line:
  homes = sum over rings of (the 11 district places' mean effect, extra homes per 100 lot acres a year)
          x Wisconsin lot acres in the ring (Milwaukee and Madison, reference/tod_station_area_wisconsin_versions.csv)
          x 5 years x the statewide scale for the ring (reference/tod_station_areas.csv: all Wisconsin / the two cities).
Statewide scale: 1/4 mile = rapid_quarter (1.2269, as the central line); 1/4-1/2 = rapid_half (1.3406); 1/2-1: no
statewide figure exists, rapid_half is used (labelled).
Labels (audit 2026-12-04): (a) the 1/2-1 mile ring borrows the 1/4-1/2 mile statewide scale; (b) the range leaves out
the central line's coverage factor, so it is not comparable with the tool's 3,922-16,335; (c) this range includes 0
while Test 1A's 1-mile result (per 1,000 city homes) did not, because here each ring is weighted by Wisconsin's ring
acres, and the outer rings hold about 3.4 times the 1/4-mile acres.
Range: the central line's place bootstrap (2,000 draws, seed 20261103, the 11 places resampled with replacement, one draw
for all three rings), 5th to 95th percentile. Not widened by the central line's coverage factor (1.1827).

    uv run python scripts/run_tod_net_one_mile.py  -> reference/tod_net_one_mile.csv
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from missing_middleware.paths import REFERENCE  # noqa: E402

PLACES = ["New York", "Philadelphia", "austin_2009", "charlotte_2019", "chicago_2015", "denver_2018", "portland_2020",
          "seattle_mount_baker_2014", "seattle_othello_2012", "slc_2010", "stpaul_2011"]
RINGS = ["0-1/4", "1/4-1/2", "1/2-1"]
SCALE_BAND = {"0-1/4": "rapid_quarter", "1/4-1/2": "rapid_half", "1/2-1": "rapid_half"}
TWO_CITIES = ["Milwaukee city", "Madison city"]
SEED, DRAWS, YEARS = 20261103, 2000, 5


def ring_factors() -> pd.Series:
    """Homes per (extra homes per 100 lot acres a year), by ring: acres / 100 x 5 years x statewide scale."""
    V = pd.read_csv(REFERENCE / "tod_station_area_wisconsin_versions.csv").set_index("band")
    sa = pd.read_csv(REFERENCE / "tod_station_areas.csv")
    out = {}
    for ring in RINGS:
        q = sa[sa.band == SCALE_BAND[ring]]
        scale = q.acres.sum() / q[q.city.isin(TWO_CITIES)].acres.sum()
        out[ring] = V.loc[ring, "wi_acres"] / 100 * YEARS * scale
    return pd.Series(out)


def effects() -> pd.DataFrame:
    C = pd.read_csv(REFERENCE / "tod_station_area_effects_by_city.csv")
    return C[C.city.isin(PLACES)].pivot(index="city", columns="band", values="effect_per_100_acres")[RINGS]


def lines(E: pd.DataFrame, k: pd.Series, seed: int = SEED, draws: int = DRAWS) -> pd.DataFrame:
    X, kv = E.to_numpy(float), k[RINGS].to_numpy(float)
    rng = np.random.default_rng(seed)
    D = np.array([X[rng.integers(0, len(X), len(X))].mean(0) * kv for _ in range(draws)])
    central = E.mean().to_numpy() * kv
    rows = []
    for name, c, d in (("quarter mile (the central line)", central[0], D[:, 0]),
                       ("ring 1/4-1/2 mile", central[1], D[:, 1]), ("ring 1/2-1 mile", central[2], D[:, 2]),
                       ("net within 1 mile", central.sum(), D.sum(1))):
        lo, hi = np.percentile(d, [5, 95])
        rows.append({"line": name, "extra_homes_years_1_5": round(float(c)), "low_90": round(float(lo)),
                     "high_90": round(float(hi)), "share_of_draws_below_0": round(float((d < 0).mean()), 3)})
    return pd.DataFrame(rows)


def main() -> None:
    E, k = effects(), ring_factors()
    out = lines(E, k)
    loo = {c: round(float((E.drop(index=c).mean() * k).sum())) for c in E.index}
    out.to_csv(REFERENCE / "tod_net_one_mile.csv", index=False)
    print(out.to_string(index=False))
    print("net within 1 mile, each place left out:", loo)


if __name__ == "__main__":
    main()
