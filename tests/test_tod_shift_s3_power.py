"""S3 power check helpers (scripts/run_tod_shift_s3_power.py). Offline, toy data."""
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import run_tod_shift_s2_power as S2  # noqa: E402
import run_tod_shift_s3_power as S  # noqa: E402


class TestS3(unittest.TestCase):
    def setUp(self):
        yrs = list(range(2000, 2004))
        self.pl = pd.DataFrame({"geoid": ["c", "r1", "r2", "x"], "cbsa": ["1", "1", "1", "2"], "state": ["17"] * 4,
                                "hu10": [1000, 500, 500, 2000], "office_hu10": [1000, 500, 500, 2000]})
        u = {"c": [10, 10, 30, 30], "r1": [5, 5, 5, 5], "r2": [5, 5, 10, 10], "x": [1, 1, 1, 1]}
        self.panel = pd.DataFrame([{"geoid": g, "year": y, "units": v} for g, vs in u.items() for y, v in zip(yrs, vs)])

    def test_city_minus_rest(self):
        # city: 10 -> 30 per 1,000 homes = +20; rest (1,000 homes): 10 -> 15 per 1,000 = +5; difference 15
        self.assertAlmostEqual(S.city_minus_rest(self.panel, self.pl, "c", (2000, 2001), (2002, 2003)), 15.0)
        self.assertTrue(np.isnan(S.city_minus_rest(self.panel, self.pl, "x", (2000, 2001), (2002, 2003))))  # no rest

    def test_pooled_mde(self):
        self.assertAlmostEqual(S.pooled_mde([1.0, 1.0, 1.0, 1.0]), S.Z * 2 / 4)
        self.assertAlmostEqual(S.pooled_mde([2.0, np.nan]), S.Z * 2.0)

    def test_principal_cities(self):
        pl = self.pl.assign(hu10=[60_000, 50_000, 10, 70_000])
        self.assertEqual(S.principal_cities(pl, {"x"}, 2010), ["c"])
        self.assertEqual(S.principal_cities(pl.assign(state="25"), set(), 2025), [])   # statewide law by then

    def test_fake_set_sd(self):
        a = pd.Series({"p": 1.0, "q": -1.0})
        self.assertEqual(S.fake_set_sd([a.loc[["p"]], a.loc[["q"]]], sets=50), 0.0)   # forced draws, same mean
        sd = S.fake_set_sd([a, a], sets=2000)        # no city twice: every set is {p, q}, mean 0
        self.assertEqual(sd, 0.0)
        with self.assertRaises(ValueError):
            S.fake_set_sd([a.loc[["p"]], a.loc[["p"]]], sets=1)

    def test_s2_window_change(self):
        d = pd.Series([0.0] * 5 + [2.0] * 6, index=range(2010, 2021))    # 2010-14 at 0, 2015-20 at 2
        self.assertEqual(S2.window_change(d, 2015), 2.0)                 # after 2016-20 minus before 2010-14
        hu = pd.Series({"a": 1000, "b": 1000})
        W = pd.DataFrame({y: [1.0, np.nan if y == 2003 else 3.0] for y in S2.YEARS}, index=["a", "b"])
        r, n = S2.group_rate(W, hu, ["a", "b"])
        self.assertEqual(n, 1)                                            # b has a gap
        self.assertEqual(r.iloc[0], 1.0)


if __name__ == "__main__":
    unittest.main()
