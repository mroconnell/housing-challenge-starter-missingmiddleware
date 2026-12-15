"""The study-set run's switch to the post hoc rehosted copies (scripts/run_tod_study_set_2026_12_11.py: Seattle
Roosevelt and San Francisco Balboa Park / Glen Park; owner 2026-12-14, "rehost the post hoc").

The switch: only the post hoc cases switch; --use-fallback or missing counted tables send a case to its copy; each use
writes a dated 'saved copy' row; the set 3 fake jobs refuse to draw on copies and keep the last counted draw. Where the
counted tables are on disk, each post hoc case's effect from its copy equals the counted one. No effect is printed.
"""
from __future__ import annotations

import os
import pickle
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import run_tod_study_set_2026_12_11 as R  # noqa: E402
from missing_middleware.tod import rehosted_fallback as RF  # noqa: E402

COPIES_BUILT = all(RF.files(c)[0].exists() for c in R.POST_HOC)


class Switch(unittest.TestCase):
    def setUp(self):
        self._fb, self._copied = R.USE_FALLBACK, dict(R.COPIED)

    def tearDown(self):
        R.USE_FALLBACK = self._fb
        R.COPIED.clear()
        R.COPIED.update(self._copied)

    def test_post_hoc_cases_have_copies(self):
        self.assertEqual(set(R.POST_HOC), {"seattle_roosevelt_2012", "sf_balboa_park_2009", "sf_glen_park_2012"})
        for c in R.POST_HOC:
            self.assertIn(c, RF.CASES)

    def test_flag_switches_post_hoc_only(self):
        R.USE_FALLBACK = True
        for c in R.POST_HOC:
            self.assertEqual(R.fallback_reason(c), "--use-fallback passed")
        for c in ("denver_2018", "seattle_othello_2012", "charlotte_2019"):
            self.assertIsNone(R.fallback_reason(c))

    def test_missing_counted_tables_switch(self):
        R.USE_FALLBACK = False
        gone = (Path("/nonexistent/lots.parquet"), Path("/nonexistent/events.parquet"))
        with mock.patch.object(RF, "counted_files", return_value=gone):
            for c in R.POST_HOC:
                self.assertEqual(R.fallback_reason(c), "counted tables from the live fetch and build are missing")

    @unittest.skipUnless(COPIES_BUILT, "post hoc copies not built")
    def test_copy_case_logs_dated_row(self):
        from missing_middleware import fetch_status as FS
        R.COPIED.clear()
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"MM_FETCH_STATUS": str(Path(d) / "fs.csv")}):
            c = R.copy_case(R.ROOS, "Seattle", "test")
            T = FS.read()
        self.assertEqual(c.from_copy, "test")
        self.assertEqual(set(c.reform.index) | set(c.comp.index), {"copy:reform", "copy:comparison"})
        self.assertEqual(T.status.iloc[0], "saved copy")
        self.assertEqual(T.copy_date.iloc[0], RF.COPY_DATE)
        self.assertIn("run_tod_study_set_2026_12_11", T.used_by.iloc[0])

    @unittest.skipUnless(COPIES_BUILT, "post hoc copies not built")
    def test_fake_job_refuses_copies(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"MM_FETCH_STATUS": str(Path(d) / "fs.csv")}):
            c = R.copy_case(R.ROOS, "Seattle", "test")
            work = Path(d)
            with open(work / "prep.pkl", "wb") as f:
                pickle.dump({"set3": {R.ROOS: c}}, f)
            with mock.patch.object(R, "WORK", work), mock.patch.object(R.F, "fake_sets") as fs:
                R.run_job("set3_shared_main")
            fs.assert_not_called()
            self.assertFalse((work / "set3_shared_main.pkl").exists())


@unittest.skipUnless(COPIES_BUILT and all(RF.counted_available(c) for c in R.POST_HOC), "counted tables not on disk")
class MatchesCounted(unittest.TestCase):
    def test_case_effect_equal(self):
        R.check_mode("counted")
        T = R.stop_table()
        src = {R.ROOS: R.M.CANDIDATES, **{c: R.sf_dir("__santarosa_in") for c in R.SF}}
        place = {c: R.set_place(c, True) for c in src}
        rp = R.reform_points(src, place)
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"MM_FETCH_STATUS": str(Path(d) / "fs.csv")}):
            for c, s in src.items():
                a = R.load_case(c, s, place[c], rp).real
                b = R.copy_case(c, place[c], "test").real
                self.assertAlmostEqual(a, b, places=9, msg=c)
        self.assertTrue(len(T))


if __name__ == "__main__":
    unittest.main()
