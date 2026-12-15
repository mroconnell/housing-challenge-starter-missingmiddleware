"""The uniform range display (docs/UNIFORM_DISPLAY_SPEC.md): TOD's 90% range and side lines in its bundle equal the
reference files, the ADU bundle carries the fields the screens read, and the UI's all-housing baseline constant equals
the shared baseline."""
import json
import re
import unittest
from pathlib import Path

import sys

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from missing_middleware.tod import study_run as SR  # noqa: E402
REF = ROOT / "reference"
TOD = ROOT / "ui" / "public" / "scenarios" / "tod" / "runs"
ADU = ROOT / "ui" / "public" / "runs"


def latest(root: Path) -> Path:
    return root / json.loads((root / "latest.json").read_text())["run_id"]


@unittest.skipUnless((TOD / "latest.json").exists(), "TOD bundle not built")
class TestTodRange(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sw = json.loads((latest(TOD) / "statewide.json").read_text())
        cls.R = cls.sw["range90"]

    def test_ends_are_the_fake_stops_range(self):
        # the counted study-set run of 2026-12-11, set 1 (11 original places, shared city draw; owner 2026-12-14)
        fk = pd.read_csv(REF / "tod_run_2026-12-11_fake_stops.csv")
        m = fk[(fk["job"] == "set1_shared_main") & (fk["slots_version"] == "all slots (Austin borrowed)")].iloc[0]
        # land scale 1.2350 since 2026-12-14 (was 3,830 to 16,745 at the run's 1.2269)
        self.assertEqual(round(self.R["low"]), 493)     # rail main line, 2026-12-14 (was 3,857)
        self.assertEqual(round(self.R["high"]), 2157)   # (was 16,863)
        self.assertAlmostEqual(self.R["low"], m["range_low_wi_homes"] * SR.land_ratio(), delta=0.1)
        self.assertAlmostEqual(self.R["high"], m["range_high_wi_homes"] * SR.land_ratio(), delta=0.1)
        # middle-housing style: real minus the fake 95th / 5th percentile, times the central's factor
        f = m["range_low_wi_homes"] / (m["real_per_100_acres_year"] - m["fake_p95"])
        self.assertAlmostEqual(f, m["real_wi_homes"] / m["real_per_100_acres_year"], places=6)
        self.assertAlmostEqual(m["range_high_wi_homes"], (m["real_per_100_acres_year"] - m["fake_p5"]) * f, places=6)
        self.assertEqual(int(m["fake_sets_at_or_above_real"]), 35)
        self.assertIn("35 of 10,000 fake sets", self.R["coverage"])
        self.assertIn("10,000 sets of fake reforms", self.R["method"])
        self.assertIn("not widened", self.R["coverage"])
        self.assertIn("3,922 to 16,335", self.R["coverage"])
        self.assertEqual(self.R["unit"], "extra homes permitted near major transit stops, Wisconsin, Years 1–5")

    def test_yearly_band_follows_the_central_profile(self):
        typ = next(s for s in self.sw["scenarios"] if s["id"] == "typical")
        tot = sum(typ["by_year"])
        self.assertEqual([y["year"] for y in self.R["years"]], [2027, 2028, 2029, 2030, 2031])
        for y, v in zip(self.R["years"], typ["by_year"]):
            self.assertAlmostEqual(y["low"], self.R["low"] * v / tot, delta=0.05)
            self.assertAlmostEqual(y["high"], self.R["high"] * v / tot, delta=0.05)
        # each end's yearly values add up to the five-year end (AQ-080: year 2's share is negative as measured)
        self.assertAlmostEqual(sum(y["low"] for y in self.R["years"]), self.R["low"], delta=0.1)
        self.assertAlmostEqual(sum(y["high"] for y in self.R["years"]), self.R["high"], delta=0.1)

    def test_side_lines_match_reference(self):
        want = {"average": ("tod_optiond_line.csv", "optiond_average", 1318), "edge": ("tod_causal_lines.csv", "causal_lower_edge", 510),
                "scaled15": ("tod_causal_lines.csv", "upper_average_scaled_15", 1638),
                "new_lines_2x2": ("tod_causal_lines.csv", "causal_upper_2x2", 1732),
                "new_lines_trend": ("tod_causal_lines.csv", "whatif_2x2_trend_adjusted", 724)}   # rail main line (was 10,302 / 3,986 / 12,804 / 13,546 / 5,663)
        got = {s["id"]: s for s in self.sw["side_lines"]}
        self.assertEqual(list(got), list(want))
        for k, (f, line, shown) in want.items():
            tab = SR.optiond_table() if f == "tod_optiond_line.csv" else SR.causal_table()
            v = tab.loc[line, "extra_homes_2027_2031"]
            self.assertAlmostEqual(got[k]["value"], v, delta=0.05)
            self.assertEqual(round(got[k]["value"]), shown)
            # the two 2x2 readings use opening years coded from agency pages: How sure checks (audit 2026-12-15)
            self.assertEqual(got[k]["where"], "howsure" if k.startswith("new_lines") else "chart", k)
            self.assertTrue(got[k]["label"] and got[k]["note"])
        self.assertEqual(got["average"]["label"], "Average district place, 11 places (the former central)")

    def test_record_check_at_high_end_scales_the_central_line(self):
        ck = pd.read_csv(REF / "tod_model_checks.csv")
        ck = ck[(ck["check"] == "scale") & (ck["sizing"] == "net_effect") & (ck["scenario"] == "typical")]
        typ = next(s for s in self.sw["scenarios"] if s["id"] == "typical")["additional_total"]
        for row in self.R["record_check_high"]:
            g = ck[ck["metro"].str.startswith(row["metro"].split(" ")[0])]
            tot = g["baseline_per_1000"] + g["extra_per_1000"] * self.R["high"] / typ
            self.assertAlmostEqual(row["peak_total_per_1000"], tot.max(), delta=0.01)


@unittest.skipUnless((ADU / "latest.json").exists(), "ADU bundle not built")
class TestAduRangeFields(unittest.TestCase):
    def test_adu_bundle_has_the_fields_the_screens_read(self):
        s = json.loads((latest(ADU) / "state.json").read_text())
        R = s["range90"]
        self.assertEqual((R["low"], R["high"]), (8674.0, 21328.0))  # no vacant-lot share 2026-12-15 (was 8261, 20698); states-only main 2026-12-14 (was 7885, 14679); all inputs fetched by script 2026-12-11 (was 7877, 14712; De Pere and Pleasant Prairie out: 7882, 14721; before Vermont out: 8055, 13666)
        for k in ("unit", "method", "coverage", "caveat", "source"):
            self.assertTrue(R[k], k)
        self.assertEqual(len(R["years"]), 5)
        for x in s["side_lines"]:
            self.assertIn(x["where"], ("chart", "howsure"))
            self.assertTrue(("value" in x) or ("low" in x and "high" in x), x["id"])


class TestBaselineConstant(unittest.TestCase):
    def test_ui_constant_equals_shared_baseline(self):
        hb = pd.read_csv(REF / "housing_baseline_statewide_by_year.csv")
        proj = hb[(hb["kind"] == "projected") & (hb["structure_type"] == "all") & hb["year"].between(2027, 2031)]
        src = (ROOT / "ui" / "src" / "range.ts").read_text()
        m = re.search(r"ALL_HOUSING_BASELINE_2027_2031 = (\d+)", src)
        self.assertIsNotNone(m)
        self.assertAlmostEqual(int(m.group(1)), proj["central"].sum(), delta=0.5)


if __name__ == "__main__":
    unittest.main()
