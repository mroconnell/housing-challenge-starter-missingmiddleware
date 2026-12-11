"""Seattle OPCD Exhibit 10 parser reproduces the typed values in other_cities.py.
Skips when the fetched PDF (scripts/build_other_cities.py --fetch) or pdftotext is absent."""
import shutil
import unittest

from missing_middleware.comparison import other_cities as oc
from missing_middleware.comparison import seattle_opcd as so


@unittest.skipUnless(so.DEFAULT_PDF.exists() and shutil.which("pdftotext"),
                     "OPCD PDF not fetched or pdftotext missing")
class TestSeattleOpcdExhibit10(unittest.TestCase):
    def test_units_match_typed(self):
        self.assertEqual(so.seattle_opcd(), oc.SEATTLE_OPCD)

    def test_condo_share_matches_typed(self):
        self.assertEqual(so.seattle_opcd_condo_share(), oc.SEATTLE_OPCD_CONDO_SHARE)

    def test_rows_and_totals(self):
        rows = so.parse_exhibit10()
        self.assertEqual([r["year"] for r in rows], list(range(2010, 2025)))
        for r in rows:
            self.assertEqual(r["aadu"] + r["dadu"], r["total"])


if __name__ == "__main__":
    unittest.main()
