"""S1 shift test helpers (scripts/run_tod_shift_s1.py): arithmetic only, no data files."""
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import run_tod_shift_s1 as S  # noqa: E402


class TestS1(unittest.TestCase):
    def lots(self):
        return pd.DataFrame({"stop_id": [0, 0, 1, 2], "homes_after_win": [10, 0, 5, 0], "homes_before_win": [6, 0, 0, 0],
                             "acres_land": [1.0, 1.0, 2.0, 0.0]})

    def test_stop_rates_drops_stops_without_land(self):
        g = S.stop_rates(self.lots(), yb=6, ya=5)
        self.assertEqual(list(g.index), [0, 1])
        self.assertAlmostEqual(g.loc[0, "d"], 10 / 5 - 6 / 6)
        self.assertAlmostEqual(g.loc[0, "ac"], 2.0)

    def test_pooled_is_sum_over_sum(self):
        g = S.stop_rates(self.lots(), yb=6, ya=5)
        self.assertAlmostEqual(S.pooled(g), 100 * (1.0 + 1.0) / 4.0)

    def test_boot_centres_on_difference(self):
        a = pd.DataFrame({"d": [1.0] * 5, "ac": [1.0] * 5})
        b = pd.DataFrame({"d": [0.5] * 7, "ac": [1.0] * 7})
        r = S.boot(a, b, seed=1, draws=50)
        self.assertTrue(np.allclose(r, 50.0))

    def test_reading_rule(self):
        self.assertEqual(S.reading(1, 2), "shift shown")
        self.assertEqual(S.reading(-2, -1), "opposite of a shift shown")
        self.assertTrue(S.reading(-1, 2).startswith("can't tell"))

    def test_screened_stops_are_suburban(self):
        self.assertTrue(set(S.SCREENED_OUT) <= set(S.SUBURBAN_STOPS))
        self.assertTrue(set(S.MAIN_OUT) < set(S.SCREENED_OUT))
        self.assertEqual([v for v, _ in S.VERSIONS][0], "main")
        self.assertEqual(len(S.SUBURBAN_STOPS), 11)


if __name__ == "__main__":
    unittest.main()
