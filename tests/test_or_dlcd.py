"""OR_panel32_exPortland is reproduced from the DLCD HB 4006 PDFs (skipped if the PDFs are absent).

Uses data/raw/statewide_states/or/, or the folder in env OR_DLCD_RAW_DIR. Fetch with
`or_dlcd.fetch(Path(...))`.
"""
import os
import shutil
import unittest
from pathlib import Path

from missing_middleware.comparison import or_dlcd as od
from missing_middleware.comparison.statewide_states import SERIES

ROOT = Path(__file__).resolve().parents[1]
RAW = Path(os.environ.get("OR_DLCD_RAW_DIR", ROOT / "data" / "raw" / "statewide_states" / "or"))
HAVE = all((RAW / od.pdf_name(i)).exists() for i in od.IDS) and shutil.which("pdftotext") and shutil.which("pdfinfo")


class TestConstants(unittest.TestCase):
    def test_panel_from_series(self):
        self.assertEqual(len(od.PANEL_CITIES), 32)
        self.assertEqual(od.PANEL_YEARS, (2018, 2019, 2020, 2021, 2022))
        self.assertEqual(len(od.IDS), 6)
        self.assertTrue(od.URL_TEMPLATE.format(id="167053").endswith("/assets/displaypdf/167053"))


@unittest.skipUnless(HAVE, f"DLCD HB 4006 PDFs not found in {RAW} (or poppler missing)")
class TestCountsFromPdfs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.counts, cls.rows = od.counts(RAW, return_rows=True)

    def test_counts_equal_typed_series(self):
        self.assertEqual(self.counts, SERIES[od.SERIES_KEY]["counts"])

    def test_years_from_pdfs(self):
        years = sorted({r["year"] for r in self.rows})
        self.assertEqual(years, [2018, 2019, 2020, 2021, 2022, 2023])

    def test_every_panel_city_year_observed_and_checked(self):
        panel = [r for r in self.rows if r["year"] in od.PANEL_YEARS]
        self.assertEqual(len(panel), 32 * 5)
        bad = [(r["year"], r["city"], r["status"], r["check"], r["stray_numbers"]) for r in panel
               if r["status"] != "observed" or r["check"] != "sf_total_check_ok" or r["stray_numbers"]]
        self.assertEqual(bad, [])

    def test_blank_cells_do_not_shift_columns(self):
        # 2022 Coos Bay: duplex cell blank; ADU 2, manufactured 8 (a whitespace split reads 8 as ADU).
        r = next(r for r in self.rows if r["year"] == 2022 and r["city"] == "Coos Bay")
        self.assertEqual((r["sf_total"], r["adu"], r["manuf"], r["duplex"]), (26, 2, 8, None))


if __name__ == "__main__":
    unittest.main()
