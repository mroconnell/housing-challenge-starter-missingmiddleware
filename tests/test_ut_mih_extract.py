"""The Utah MIH ADU extractor (scripts/extract_ut_mih_adu.py) reproduces the committed extracts
in reference/rehosted/ut/ from the rehosted report PDFs. Needs poppler's pdftotext; skipped without it."""
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UT_DIR = ROOT / "reference" / "rehosted" / "ut"


def _load():
    spec = importlib.util.spec_from_file_location("extract_ut_mih_adu", ROOT / "scripts" / "extract_ut_mih_adu.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ex = _load()


class CountRuleTest(unittest.TestCase):
    def test_count_from_text(self):
        self.assertEqual(ex.count_from_text("16"), 16)
        self.assertEqual(ex.count_from_text("1,111 - exterior entrances"), 1111)
        self.assertEqual(ex.count_from_text("9, but only one applied for"), 9)
        self.assertEqual(ex.count_from_text("the previous year: 6"), 6)
        self.assertIsNone(ex.count_from_text("2022: 4"))
        self.assertIsNone(ex.count_from_text("N/A"))
        self.assertIsNone(ex.count_from_text(""))

    def test_overrides_only_cover_answers_the_rule_cannot_read(self):
        for (year, juris, text), value in ex.OVERRIDES.items():
            self.assertNotEqual(ex.count_from_text(text), value, (year, juris))


@unittest.skipUnless(shutil.which("pdftotext"), "pdftotext (poppler) not installed")
class ReproduceCommittedExtractsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="ut_mih_test_"))
        cls.rc = ex.main(["--out", str(cls.tmp), "--check"])

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_check_mode_passes(self):
        self.assertEqual(self.rc, 0)

    def test_csv_byte_for_byte(self):
        self.assertEqual((self.tmp / ex.CSV_NAME).read_bytes(), (UT_DIR / ex.CSV_NAME).read_bytes())

    def test_json_parsed_equal(self):
        got = json.loads((self.tmp / ex.JSON_NAME).read_text(encoding="utf-8"))
        want = json.loads((UT_DIR / ex.JSON_NAME).read_text(encoding="utf-8"))
        self.assertEqual(len(got), len(want))
        for g, w in zip(got, want):
            self.assertEqual(g, w)

    def test_refuses_to_overwrite_committed_files(self):
        with self.assertRaises(SystemExit):
            ex.main(["--out", str(UT_DIR)])


if __name__ == "__main__":
    unittest.main()
