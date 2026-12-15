"""Licensed fallback copy of the Charlotte 2019 station-area inputs (reference/rehosted/tod_charlotte/).

Checks that it loads (SHA-256 verified), carries no id, address, owner or coordinate column, has its licence files,
and matches the counted tables' row counts and homes totals (compared here only; nothing is printed). The scripted
big-lot check (R1-R4) gives the same corrections and log on the copy as on the counted tables, and every use of the copy
writes a dated fetch-status row. The comparison with the counted tables is skipped where data/processed/ is absent
(fresh clone). No effect is computed.
"""
from __future__ import annotations

import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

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
        cls.L, cls.E, cls.T = CF.load(verify=True)

    def test_loads(self):
        self.assertEqual(list(self.L.columns), CF.LOT_COLS)
        self.assertEqual(list(pd.read_parquet(CF.LOTS).columns), CF.LOT_COLS + CF.CHECK_COLS)
        self.assertEqual(list(self.L.index), list(range(len(self.L))))
        self.assertTrue(self.E.lot_index.isin(self.L.index).all())
        self.assertTrue(self.T["fallback"])

    def test_no_ai_helper_rows(self):
        """The AI-helper hand-check rows are not in the copy (owner ruling 2026-12-11)."""
        self.assertEqual(sorted(p.name for p in CF.DIR.iterdir()),
                         ["LICENSE", "README.md", "events_charlotte_2019.parquet", "events_charlotte_2019.parquet.meta.json",
                          "lots_charlotte_2019.parquet", "lots_charlotte_2019.parquet.meta.json"])

    def test_no_identifying_columns(self):
        for f, cols in (("lots", list(pd.read_parquet(CF.LOTS).columns) + [self.L.index.name]),
                        ("events", list(pd.read_parquet(CF.EVENTS).columns))):
            bad = [c for c in cols if c and BANNED.search(str(c))]
            self.assertEqual(bad, [], f"{f}: identifying column names {bad}")

    def test_licence_files(self):
        lic = (CF.DIR / "LICENSE").read_text()
        self.assertIn("https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode", lic)
        readme = (CF.DIR / "README.md").read_text()
        for s in ("City of Charlotte", "Mecklenburg County GIS", "Apache-2.0", "CC BY-NC-SA 4.0", "2026-10-26",
                  "Clean checkout"):
            self.assertIn(s, readme)

    def test_use_writes_dated_fetch_status(self):
        from missing_middleware import fetch_status as FS
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"MM_FETCH_STATUS": str(Path(d) / "fs.csv")}):
            CF.log_used("test")
            CF.log_live_failed("scripts/run_tod_lot_model.py", OSError("x"), "stops", status="left out")
            CF.log_used("test again")                     # replaces its own row, does not add one
            T = FS.read()
        self.assertEqual(list(T.columns), FS.COLUMNS)
        self.assertEqual(len(T), 2)
        used = T[T.status == "saved copy"].iloc[0]
        self.assertEqual((used.place, used.copy_date, used.reason), ("Charlotte", CF.COPY_DATE, "test again"))
        self.assertRegex(used.event_date_utc, r"^\d{4}-\d{2}-\d{2}$")
        self.assertEqual(T[T.status == "left out"].used_by.iloc[0], "scripts/run_tod_lot_model.py")

    def test_ai_helper_rows_refused_on_copy(self):
        import run_tod_station_model as M
        with self.assertRaises(ValueError):
            M.event_windows(CF.CASE, self.L, "permit_est", E=self.E, traits=self.T,
                            ai_helper_rows_not_for_counted_results=True)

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
        """The station model's per-lot window totals (permit_est, scripted big-lot check) are the same from either copy,
        and so is the check's per-rule log."""
        import run_tod_station_model as M
        L0 = pd.read_parquet(CF.COUNTED / f"lots_{CF.CASE}.parquet", columns=CF.LOT_COLS)
        la, lb = [], []
        a = M.event_windows(CF.CASE, self.L, "permit_est", E=self.E, traits=self.T, log=la)
        b = M.event_windows(CF.CASE, L0, "permit_est", log=lb)
        for c in ("homes_before_win", "homes_after_win"):
            self.assertAlmostEqual(a[c].sum(), b[c].sum(), places=6, msg=c)
            self.assertEqual(sorted(a[c]), sorted(b[c]), msg=c)
        self.assertEqual(la, lb)
        self.assertTrue(any(r["ran"] for r in la))          # R3 runs on Charlotte's permits

    @unittest.skipUnless(CF.counted_available(), "counted Charlotte tables not on disk")
    def test_r1_flag_matches_counted(self):
        """The copy's r1_not_homes count equals the flag the check derives from the counted lot table."""
        from missing_middleware.tod import big_lot_check as BL
        tr = BL.case_traits(CF.CASE, CF.COUNTED, need_units=False)
        want = int(tr["r1_not_homes"].sum()) if "r1_not_homes" in tr else 0
        self.assertEqual(int(pd.read_parquet(CF.LOTS).r1_not_homes.sum()), want)


if __name__ == "__main__":
    unittest.main()
