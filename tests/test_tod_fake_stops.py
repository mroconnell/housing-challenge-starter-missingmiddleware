"""TOD fake-stops test helpers (scripts/run_tod_fake_stops.py) on made-up stops; no data files."""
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


class TestFakeStops(unittest.TestCase):
    def case(self, name="x", place="p", near=()):
        return F.Case(name, place, stops([100, 101], [5.0, 5.0], [1.0, 1.0]),
                      stops(list(range(8)), [1.0] * 8, [1.0] * 8), set(near))

    def test_effect_formula(self):
        self.assertAlmostEqual(F.effect(stops([0], [2.0], [1.0]), stops([1], [1.0], [2.0])), 200 - 50)

    def test_effect_nan_without_homes(self):
        self.assertTrue(np.isnan(F.effect(stops([0], [2.0], [1.0], [0.0]), stops([1], [1.0], [2.0]))))

    def test_k_rule(self):
        self.assertEqual(F.k_main(194, 74), 37)
        self.assertEqual(F.k_main(2, 10), 2)
        self.assertEqual(F.k_main(10, 4), 2)
        self.assertEqual(F.k_main(5, 1), 1)

    def test_fake_never_uses_reform_stops_and_is_zero_on_flat_data(self):
        rng = np.random.default_rng(0)
        c = self.case()
        for how in ("main", "land"):
            self.assertAlmostEqual(F.fake_once(rng, c, how, False), 0.0)

    def test_spillover_drops_near_stops(self):
        rng = np.random.default_rng(0)
        c = self.case(near=range(7))           # only 1 comparison stop left: no split possible
        self.assertTrue(np.isnan(F.fake_once(rng, c, "main", True)))
        self.assertAlmostEqual(F.fake_once(rng, c, "main", False), 0.0)

    def test_land_pick_keeps_one_comparison_and_caps_half(self):
        rng = np.random.default_rng(1)
        comp = stops(list(range(4)), [0.0] * 4, [1.0] * 4)
        for share in (0.2, 0.9):
            S = F.pick_land(rng, comp, share)
            self.assertLess(len(S), 4)
            self.assertLessEqual(comp.ac.loc[S].sum(), 0.5 * comp.ac.sum() + 1.0)

    def test_seattle_groups_do_not_overlap(self):
        rng = np.random.default_rng(2)
        shared = list(range(10))
        d = list(np.arange(10.0))
        a = F.Case(F.SEATTLE[0], F.SEATTLE[0], stops([20, 21], [1, 1], [1, 1]), stops(shared, d, [1.0] * 10), set())
        b = F.Case(F.SEATTLE[1], F.SEATTLE[1], stops([22, 23], [1, 1], [1, 1]), stops(shared, d, [1.0] * 10), set())
        seen = set()
        for _ in range(50):
            va, vb = F.seattle_joint(rng, {a.name: a, b.name: b}, "main", False)
            self.assertTrue(np.isfinite(va) and np.isfinite(vb))
            seen.add(round(va, 6))
        self.assertGreater(len(seen), 5)

    def test_seattle_matches_stations_by_key_not_id(self):
        rng = np.random.default_rng(3)
        d = list(np.arange(10.0))
        ka = {i: f"k{i}" for i in range(10)}
        kb = {i + 50: f"k{i}" for i in range(10)}          # same stations, different ids
        a = F.Case(F.SEATTLE[0], F.SEATTLE[0], stops([20, 21], [1, 1], [1, 1]), stops(list(ka), d, [1.0] * 10), set(), ka)
        b = F.Case(F.SEATTLE[1], F.SEATTLE[1], stops([22, 23], [1, 1], [1, 1]), stops(list(kb), d, [1.0] * 10), set(), kb)
        va, vb = F.seattle_joint(rng, {a.name: a, b.name: b}, "main", False)
        self.assertTrue(np.isfinite(va) and np.isfinite(vb))
        b.keys = {i + 50: f"z{i}" for i in range(10)}      # no shared stations: must fail loudly
        with self.assertRaises(AssertionError):
            F.seattle_joint(rng, {a.name: a, b.name: b}, "main", False)

    def test_failed_draws_are_counted(self):
        F.STATS.clear()
        c = F.Case("x", "p", stops([100], [1.0], [1.0]), stops(list(range(4)), [1.0] * 4, [1.0] * 4, [0.0] * 4), set())
        self.assertTrue(np.isnan(F.fake_once(np.random.default_rng(0), c, "main", False)))
        self.assertEqual(F.STATS[("x", "failed")], 1)
        self.assertEqual(F.STATS[("x", "redraws")], F.MAX_TRIES)

    def test_summary_range_is_real_minus_fake_spread(self):
        Fk = pd.DataFrame({"avg_11": np.linspace(-10, 10, 101)})
        r = F.summarise(Fk, "avg_11", 33.5373, "t")
        self.assertAlmostEqual(r["range_low_wi"], (33.5373 - r["fake_p95"]) * F.WI_FACTOR)
        self.assertAlmostEqual(r["range_high_wi"], (33.5373 - r["fake_p5"]) * F.WI_FACTOR)
        self.assertEqual(r["reading"], "stands out from chance")
        self.assertEqual(r["rank_share_at_or_above_real"], 0.0)


if __name__ == "__main__":
    unittest.main()
