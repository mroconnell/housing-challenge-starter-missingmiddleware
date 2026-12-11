import unittest
from pathlib import Path

from missing_middleware.comparison import wa_ofm

RAW = Path(__file__).resolve().parents[1] / "data/raw/statewide_states/wa" / wa_ofm.FILENAME

EXPECTED = {
    "WA_inc_exSeattle": {2011: 101, 2012: 91, 2013: 91, 2014: 169, 2015: 140, 2016: 156, 2017: 243, 2018: 256,
                         2019: 306, 2020: 368, 2021: 379, 2022: 416, 2023: 617, 2024: 717, 2025: 861, 2026: 888},
    "WA_statewide": {2021: 1253, 2022: 1604, 2023: 2110, 2024: 2169, 2025: 2216, 2026: 2133},
    "WA_spokane": {2011: 4, 2012: 2, 2013: 3, 2014: 5, 2015: 0, 2016: 6, 2017: 6, 2018: 9, 2019: 12,
                   2020: 6, 2021: 5, 2022: 18, 2023: 46, 2024: 24, 2025: 28, 2026: 40},
}


@unittest.skipUnless(RAW.exists(), "OFM permits workbook not fetched (run wa_ofm.fetch)")
class TestWaOfm(unittest.TestCase):
    def test_counts_match_typed_series(self):
        self.assertEqual(wa_ofm.counts(RAW), EXPECTED)

    def test_url_filename(self):
        self.assertEqual(wa_ofm.FILENAME, "ofm_april1_postcensal_permits_1990-present.xlsx")


if __name__ == "__main__":
    unittest.main()
