"""The Maine ADU count and coverage used by the model must match the fetched MOCA report."""
import shutil
import unittest

from missing_middleware.comparison import maine_moca
from missing_middleware.comparison import pooled_regression as pr
from missing_middleware.comparison import statewide_states as ss


@unittest.skipUnless(maine_moca.FETCHED_PDF.exists(), "Maine PDF not fetched (scripts/build_state_series.py --fetch)")
class MaineMocaTest(unittest.TestCase):
    def test_sha256_matches_meta(self):
        maine_moca.check_sha256()

    @unittest.skipIf(shutil.which("pdftotext") is None, "pdftotext not available")
    def test_model_values_match_report(self):
        got = maine_moca.read_2025()
        self.assertEqual(got["adus"], ss.SERIES["ME_statewide"]["counts"][2025])
        self.assertEqual(got["municipalities"], 182)
        self.assertIn("182 reporting municipalities", ss.SERIES["ME_statewide"]["geography"])
        self.assertAlmostEqual(got["population_share"], pr.COVERAGE["ME_statewide"][2025], places=3)


if __name__ == "__main__":
    unittest.main()
