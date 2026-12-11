"""Licensed fallback copy of the Charlotte 2019 station-area inputs (reference/rehosted/tod_charlotte/).

Checks that it loads (SHA-256 verified), carries no id, address, owner or coordinate column, has its licence files,
and matches the counted tables' row counts and homes totals (compared here only; nothing is printed). The comparison
with the counted tables is skipped where data/processed/ is absent (fresh clone). No effect is computed.
"""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from missing_middleware.tod import charlotte_fallback as CF  # noqa: E402

BANNED = re.compile(r"(^|_)(id|pin|parno|parcel|parcelnum|parcelid|key|addr|address|street|owner|name|x|y|lat|lon|"
                    r"lng|latitude|longitude|geom|geometry|coord|wkt|geoid|dist|dist_m|permitnum)($|_)", re.I)
HOMES = ["homes_existing", "homes_before_win", "homes_after_win"]


class CharlotteFallback(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.L, cls.E, cls.H = CF.load(verify=True)

    def test_loads(self):
        self.assertEqual(list(self.L.columns), CF.LOT_COLS)
        self.assertEqual(list(self.L.index), list(range(len(self.L))))
        self.assertTrue(self.E.lot_index.isin(self.L.index).all())
        self.assertTrue(self.H.lot_index.isin(self.L.index).all())

    def test_no_identifying_columns(self):
        for f, cols in (("lots", list(self.L.columns) + [self.L.index.name]),
                        ("events", list(pd.read_parquet(CF.EVENTS).columns)),
                        ("hand check", list(pd.read_csv(CF.HAND_CHECK).columns))):
            bad = [c for c in cols if c and BANNED.search(str(c))]
            self.assertEqual(bad, [], f"{f}: identifying column names {bad}")

    def test_licence_files(self):
        lic = (CF.DIR / "LICENSE").read_text()
        self.assertIn("https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode", lic)
        readme = (CF.DIR / "README.md").read_text()
        for s in ("City of Charlotte", "Mecklenburg County GIS", "Apache-2.0", "CC BY-NC-SA 4.0", "2026-10-26"):
            self.assertIn(s, readme)

    @unittest.skipUnless(CF.counted_available(), "counted Charlotte tables not on disk")
    def test_matches_counted_tables(self):
        src = CF.COUNTED
        L0 = pd.read_parquet(src / f"lots_{CF.CASE}.parquet", columns=CF.LOT_COLS)
        E0 = pd.read_parquet(src / f"events_{CF.CASE}.parquet")
        self.assertEqual(len(self.L), len(L0))
        self.assertEqual(len(self.E), len(E0))
        for c in HOMES + ["acres_land"]:
            self.assertAlmostEqual(self.L[c].sum(), L0[c].sum(), places=6, msg=c)
        self.assertAlmostEqual(self.E.homes.sum(), E0.homes.sum(), places=6)
        for k in ("group", "band", "in_reform_area"):        # sums inside each cell, compared silently
            a = self.L.groupby(k)[HOMES].sum().sort_index()
            b = L0.groupby(L0[k].astype(str) if k != "in_reform_area" else L0[k])[HOMES].sum().sort_index()
            pd.testing.assert_frame_equal(a, b, check_names=False, check_index_type=False)

    @unittest.skipUnless(CF.counted_available(), "counted Charlotte tables not on disk")
    def test_event_windows_match_counted(self):
        """The station model's per-lot window totals (permit_est, hand check) are the same from either copy."""
        import run_tod_station_model as M
        L0 = pd.read_parquet(CF.COUNTED / f"lots_{CF.CASE}.parquet", columns=CF.LOT_COLS)
        a = M.event_windows(CF.CASE, self.L, "permit_est", E=self.E, H=self.H)
        b = M.event_windows(CF.CASE, L0, "permit_est")
        for c in ("homes_before_win", "homes_after_win"):
            self.assertAlmostEqual(a[c].sum(), b[c].sum(), places=6, msg=c)
            self.assertEqual(sorted(a[c]), sorted(b[c]), msg=c)


if __name__ == "__main__":
    unittest.main()
