"""Rhode Island EOH ADU reports: parsed counts and reporting shares match the values the model uses.

Needs the downloaded reports (missing_middleware.comparison.ri_eoh.fetch) in data/raw/statewide_states/ri/, or the
folder named by the RI_EOH_RAW environment variable; skipped when they are absent. The reporting-share test also
needs the 2024 Gazetteer county subdivision file and the ACS 2020-2024 B25024 summary file in data/raw/.
"""
import os
import shutil
import unittest
from pathlib import Path

from missing_middleware.comparison import ri_eoh
from missing_middleware.comparison.pooled_regression import COVERAGE
from missing_middleware.comparison.statewide_states import SERIES

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RI = Path(os.environ.get("RI_EOH_RAW", RAW / "statewide_states" / "ri"))
PDFS = [RI / n for n in ri_eoh.URLS]
GAZ = RAW / "census_gazetteer_2024" / "2024_Gaz_cousubs_national.zip"
B25024 = RAW / "census_acs5_2024_tbsf" / "acsdt5y2024-b25024.dat"


@unittest.skipUnless(all(p.exists() for p in PDFS) and shutil.which("pdftotext"),
                     f"RI EOH reports not in {RI} (run ri_eoh.fetch) or pdftotext missing")
class TestRiEoh(unittest.TestCase):
    def test_counts_match_series(self):
        got = ri_eoh.counts(RI / "ri_eoh_adu_report_2026.pdf")
        self.assertEqual(got, {2021: 62, 2022: 53, 2023: 71, 2024: 163, 2025: 262})
        self.assertEqual(got, SERIES["RI_statewide"]["counts"])

    def test_earlier_report_agrees(self):
        got = ri_eoh.counts(RI / "ri_eoh_adu_report_2025.pdf")
        self.assertEqual(got, {2021: 62, 2022: 53, 2023: 71, 2024: 163})

    def test_reporting_towns(self):
        towns = ri_eoh.series_reporting_towns(PDFS)
        self.assertEqual({y: len(t) for y, t in towns.items()}, {2023: 33, 2024: 33, 2025: 32})
        everyone = set(ri_eoh.town_table(PDFS[0])[1])
        self.assertEqual(everyone - set(towns[2024]),
                         {"Barrington", "Hopkinton", "North Kingstown", "North Providence", "North Smithfield",
                          "Tiverton"})
        self.assertEqual(everyone - set(towns[2025]),
                         {"Coventry", "Johnston", "Little Compton", "North Providence", "North Smithfield",
                          "Pawtucket", "Tiverton"})

    def test_attachment1_totals_match_counts(self):
        c = ri_eoh.counts(RI / "ri_eoh_adu_report_2026.pdf")
        for p in PDFS:
            years, _, total = ri_eoh.town_table(p)
            if p.name.endswith("2025.pdf"):          # first publication of 2023 and 2024
                self.assertEqual(total[:2], [c[years[0]], c[years[1]]])
            else:                                    # 2026 report: its own 2025 column is the series value
                self.assertEqual(total[1], c[years[1]])

    @unittest.skipUnless(GAZ.exists() and B25024.exists(), "Gazetteer or ACS B25024 file missing")
    def test_reporting_shares_match_coverage(self):
        got = ri_eoh.reporting_shares(PDFS, GAZ, B25024)
        self.assertEqual(got, {2023: 0.8704, 2024: 0.8704, 2025: 0.8099})
        self.assertEqual(got, COVERAGE["RI_statewide"])


if __name__ == "__main__":
    unittest.main()
