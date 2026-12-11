"""Shared city draw in scripts/run_tod_fake_stops.py (method fix 2026-12-11) on a tiny made-up city; no data files."""
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import run_tod_fake_stops as F  # noqa: E402


def stops(ids, d, ac, e=None):
    return pd.DataFrame({"d": d, "ac": ac, "e": e if e is not None else [10.0] * len(ids)}, index=ids)


def tiny_city():
    """Two New York rezonings sharing 6 comparison stations (keys s0..s5) under different per-case stop ids; case b
    also has 2 stations of its own. d = 2 ** station number, so each split gives a distinct effect."""
    ka = {i: f"s{i}" for i in range(6)}
    kb = {100 + i: f"s{i}" for i in range(6)} | {106: "b6", 107: "b7"}
    a = F.Case("nyc_a", "New York", stops([90, 91], [1.0, 1.0], [1.0, 1.0]),
               stops(list(ka), [2.0 ** i for i in range(6)], [1.0] * 6), set(), ka)
    b = F.Case("nyc_b", "New York", stops([92, 93], [1.0, 1.0], [1.0, 1.0]),
               stops(list(kb), [2.0 ** i for i in range(8)], [1.0] * 8), set(), kb)
    return a, b


def with_seattle(a, b):
    """The two cases plus two made-up Seattle cases (10 shared stations; the former method needs both)."""
    d = [float(i) for i in range(10)]
    sa = F.Case(F.SEATTLE[0], F.SEATTLE[0], stops([20, 21], [1.0, 1.0], [1.0, 1.0]), stops(list(range(10)), d, [1.0] * 10), set())
    sb = F.Case(F.SEATTLE[1], F.SEATTLE[1], stops([22, 23], [1.0, 1.0], [1.0, 1.0]), stops(list(range(10)), d, [1.0] * 10), set())
    return {a.name: a, b.name: b, sa.name: sa, sb.name: sb}


def fake_keys(c, value):
    """Recover which fake reform stations (k = 2) give this case's fake value (unique on the made-up data)."""
    from itertools import combinations
    hits = []
    for pick in combinations(c.comp.index, 2):
        m = c.comp.index.isin(pick)
        if np.isclose(F.split_effect(c.comp.d.values, c.comp.ac.values, c.comp.e.values, m), value):
            hits.append(frozenset(c.key(s) for s in pick))
    return hits


class TestSharedDraw(unittest.TestCase):
    def test_a_shared_stations_get_overlapping_fake_sets(self):
        a, b = tiny_city()
        rng = np.random.default_rng(F.SEED)
        overlap = overlap_old = 0
        for _ in range(200):
            v = F.city_fakes(rng, [a, b], "main", False, "New York")
            sa, sb = fake_keys(a, v["nyc_a"]), fake_keys(b, v["nyc_b"])
            self.assertEqual((len(sa), len(sb)), (1, 1))
            # shared draw: b's first 2 stations in the city order are a's, unless one of b's own stations comes first
            overlap += bool(sa[0] & sb[0])
            oa = fake_keys(a, F.fake_once(rng, a, "main", False))[0]
            ob = fake_keys(b, F.fake_once(rng, b, "main", False))[0]
            overlap_old += bool(oa & ob)
        self.assertGreater(overlap, 170)      # about 96% of sets (checked on 1,000)
        self.assertLess(overlap_old, 130)     # independent draws: about 48%

    def test_a_city_order_is_consistent_between_cases(self):
        """With identical pools, both cases take exactly the same fake stations in every set."""
        a, _ = tiny_city()
        b = F.Case("nyc_b", "New York", a.reform.copy(), a.comp.rename(index=lambda i: i + 100), set(),
                   {i + 100: f"s{i}" for i in range(6)})
        rng = np.random.default_rng(1)
        for _ in range(50):
            v = F.city_fakes(rng, [a, b], "main", False, "New York")
            self.assertAlmostEqual(v["nyc_a"], v["nyc_b"])

    def test_a_land_version_uses_the_same_order(self):
        a, _ = tiny_city()
        b = F.Case("nyc_b", "New York", a.reform.copy(), a.comp.rename(index=lambda i: i + 100), set(),
                   {i + 100: f"s{i}" for i in range(6)})
        rng = np.random.default_rng(2)
        for _ in range(50):
            v = F.city_fakes(rng, [a, b], "land", False, "New York")
            self.assertAlmostEqual(v["nyc_a"], v["nyc_b"])

    def test_b_flag_reproduces_independent_draws(self):
        cases = with_seattle(*tiny_city())
        old = F.fake_sets(cases, "main", False, sets=30, seed=7, independent=True)
        # the former method by hand: each rezoning drawn on its own, then the city mean; Seattle drawn jointly
        rng = np.random.default_rng(7)
        by_place = {"New York": ["nyc_a", "nyc_b"], F.SEATTLE[0]: [F.SEATTLE[0]], F.SEATTLE[1]: [F.SEATTLE[1]]}
        usable = list(by_place)
        for i in range(30):
            sa, sb = F.seattle_joint(rng, cases, "main", False)
            want = F.place_fake(rng, cases, by_place, "New York", "main", False)
            donor = usable[rng.integers(len(usable))]
            aus = F.place_fake(rng, cases, by_place, donor, "main", False)
            self.assertAlmostEqual(old["New York"].iloc[i], want)
            self.assertAlmostEqual(old[F.SEATTLE[0]].iloc[i], sa)
            self.assertAlmostEqual(old["austin_2009"].iloc[i], aus)
        new = F.fake_sets(cases, "main", False, sets=30, seed=7)
        self.assertFalse(np.allclose(new["New York"].values, old["New York"].values))

    def test_c_same_seed_same_draws(self):
        cases = with_seattle(*tiny_city())
        for independent in (False, True):
            for how in ("main", "land"):
                x = F.fake_sets(cases, how, False, sets=40, seed=F.SEED, independent=independent)
                y = F.fake_sets(cases, how, False, sets=40, seed=F.SEED, independent=independent)
                pd.testing.assert_frame_equal(x, y)
        z = F.fake_sets(cases, "main", False, sets=40, seed=F.SEED + 1)
        self.assertFalse(np.allclose(z["New York"].values, x["New York"].values))

    def test_city_groups(self):
        self.assertEqual(F.city_group("nyc_x", "New York"), "New York")
        self.assertEqual(F.city_group("seattle_othello_2012", "seattle_othello_2012"), "Seattle")
        self.assertEqual(F.city_group("seattle_roosevelt_2012", "seattle_roosevelt_2012"), "Seattle")
        self.assertEqual(F.city_group("sf_balboa_park", "sf_balboa_park"), "San Francisco")
        self.assertEqual(F.city_group("denver_2018", "denver_2018"), "denver_2018")

    def test_detect_rank_tool_units(self):
        Fk = pd.DataFrame({"avg_11": np.linspace(-10, 10, 101)})
        r = F.detect_rank(Fk, "avg_11", 9.95, "t", "shared")
        self.assertAlmostEqual(r["smallest_detectable_wi_homes_years_1_5"],
                               r["smallest_detectable_per_100_acres_year"] * 4874.1 / 100 * 5 * 1.2269)
        self.assertEqual(r["fake_sets_at_or_above_real"], 1)
        self.assertEqual(r["real_rank_from_top"], 2)


if __name__ == "__main__":
    unittest.main()
