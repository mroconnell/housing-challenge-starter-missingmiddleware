"""Maine and Utah ADU values read from PDFs fetched from the official URLs (me_ut_fetch) equal the values typed
in the model. Uses files already fetched (no network in the test). Raw dirs, overridable by environment:
  ME_RAW_DIR (default data/raw/statewide_states/me), UT_RAW_DIR (default data/raw/statewide_states/ut).
Fetch with: uv run --all-extras python -m missing_middleware.comparison.me_ut_fetch
Skipped when the PDFs, their _downloads.json entries, or pdftotext are absent."""
import json
import os
import shutil
import unittest
from pathlib import Path

from missing_middleware.comparison import me_ut_fetch as f
from missing_middleware.comparison import pooled_regression as pr
from missing_middleware.comparison import statewide_states as ss

ME_DIR = Path(os.environ.get("ME_RAW_DIR", f.DEFAULT_ME_DIR))
UT_DIR = Path(os.environ.get("UT_RAW_DIR", f.DEFAULT_UT_DIR))


def _fetched(folder: Path, names) -> bool:
    man = folder / "_downloads.json"
    if not man.exists() or not all((folder / n).exists() for n in names):
        return False
    m = json.loads(man.read_text())
    recorded = set(m) if isinstance(m, dict) else {e.get("file") for e in m}
    return all(n in recorded for n in names)


NO_PDFTOTEXT = shutil.which("pdftotext") is None


@unittest.skipIf(NO_PDFTOTEXT, "pdftotext (poppler) not installed")
@unittest.skipUnless(_fetched(ME_DIR, [f.MAINE_FILE]), f"Maine PDF not fetched into {ME_DIR}")
class MaineFetchedTest(unittest.TestCase):
    def test_same_bytes_as_recorded(self):
        meta = json.loads((f.ROOT / "reference/source_checksums/me" / (f.MAINE_FILE + ".meta.json")).read_text())
        self.assertEqual(f.check_against_manifest(ME_DIR, f.MAINE_FILE), meta["sha256"])

    def test_count_matches_model(self):
        got = f.maine_count(ME_DIR)
        self.assertEqual(got["adus"], ss.SERIES["ME_statewide"]["counts"][2025])
        self.assertEqual(got["adus"], 516)
        self.assertEqual(got["municipalities"], 182)
        self.assertAlmostEqual(got["population_share"], pr.COVERAGE["ME_statewide"][2025], places=2)


@unittest.skipIf(NO_PDFTOTEXT, "pdftotext (poppler) not installed")
@unittest.skipUnless(_fetched(UT_DIR, f.UTAH_FILES.values()), f"Utah PDFs not fetched into {UT_DIR}")
class UtahFetchedTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.got = f.utah_counts(UT_DIR)

    def test_same_bytes_as_recorded(self):
        for n in f.UTAH_FILES.values():
            meta = json.loads((f.ROOT / "reference/source_checksums/ut" / (n + ".meta.json")).read_text())
            self.assertEqual(f.check_against_manifest(UT_DIR, n), meta["sha256"], n)

    def test_counts_match_model(self):
        self.assertEqual(self.got["counts"], ss.SERIES["UT_mih"]["counts"])
        self.assertEqual(self.got["counts"], {2023: 903, 2024: 836, 2025: 1013})

    def test_extracts_equal_committed(self):
        self.assertEqual(self.got["extracts_match_rehosted"], [])

    def test_shares_match_coverage(self):
        sh = self.got["shares"]
        if sh is None:
            self.skipTest("ACS B25024 / Gazetteer files not on disk")
        for row in sh.itertuples():
            self.assertEqual(row.unmatched, "")
            self.assertAlmostEqual(row.share, pr.COVERAGE["UT_mih"][row.year], delta=5e-5)
        self.assertEqual(sorted(sh.year), [2023, 2024, 2025])


if __name__ == "__main__":
    unittest.main()
