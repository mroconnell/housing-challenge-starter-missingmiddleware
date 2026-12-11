"""The Utah MIH ADU extractor (scripts/extract_ut_mih_adu.py) reproduces the recorded extracts (SHA-256 in
reference/source_checksums/ut/) from the fetched report PDFs. Needs poppler's pdftotext and the fetched PDFs."""
import hashlib
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UT_DIR = ROOT / "reference" / "source_checksums" / "ut"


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
@unittest.skipUnless(all(p.exists() for p in ex.PDFS.values()), "Utah PDFs not fetched (scripts/build_state_series.py --fetch)")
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

    def test_extracts_match_recorded_checksums(self):
        for name in (ex.CSV_NAME, ex.JSON_NAME):
            want = json.loads((UT_DIR / (name + ".meta.json")).read_text())["sha256"]
            self.assertEqual(hashlib.sha256((self.tmp / name).read_bytes()).hexdigest(), want, name)

    def test_refuses_to_overwrite_committed_files(self):
        with self.assertRaises(SystemExit):
            ex.main(["--out", str(UT_DIR)])


if __name__ == "__main__":
    unittest.main()
