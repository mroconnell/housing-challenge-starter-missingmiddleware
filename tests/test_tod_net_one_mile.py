"""The "net within 1 mile" comparison scenario (scripts/run_tod_net_one_mile.py). Offline."""
import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import run_tod_net_one_mile as N  # noqa: E402


class TestNetOneMile(unittest.TestCase):
    def test_toy(self):
        E = pd.DataFrame({"0-1/4": [10.0, 30.0], "1/4-1/2": [-4.0, 0.0], "1/2-1": [0.0, -2.0]}, index=["a", "b"])
        k = pd.Series({"0-1/4": 100.0, "1/4-1/2": 50.0, "1/2-1": 10.0})
        out = N.lines(E, k, draws=200).set_index("line")
        self.assertEqual(out.loc["quarter mile (the central line)", "extra_homes_years_1_5"], 2000)
        self.assertEqual(out.loc["net within 1 mile", "extra_homes_years_1_5"], 2000 - 100 - 10)

    def test_quarter_matches_central_line(self):
        E, k = N.effects(), N.ring_factors()
        self.assertEqual(len(E), 11)
        self.assertAlmostEqual(E["0-1/4"].mean() * k["0-1/4"], 10028, delta=1)   # the tool's central line


if __name__ == "__main__":
    unittest.main()
