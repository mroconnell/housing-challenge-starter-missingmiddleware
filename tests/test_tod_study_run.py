"""The TOD numbers the tool shows come from the counted study-set run of 2026-12-11, set 1 (missing_middleware/tod/study_run.py;
owner 2026-12-14). The scripted-only rerun of 2026-12-14 gave the same numbers, and the post hoc set never enters the tool."""
import json
import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from missing_middleware.tod import study_run as SR  # noqa: E402

REF = ROOT / "reference"


class TestTodStudyRun(unittest.TestCase):
    def test_set1_headline(self):
        h = SR.headline()
        self.assertEqual(h["places"], 11)
        # land scale 1.2350 since 2026-12-14 (docs/tod/STATEWIDE_LAND_SCALE_PLAN_2026-12-14.md); the run's own numbers
        # (1.2269): 10,230; 3,830 to 16,745; 7,545 to 12,232
        # rail main line since 2026-12-14 (docs/tod/RAIL_MAIN_LINE_PLAN_2026-12-14.md): 770.213 statewide lot acres within
        # 1/4 mile of rail, streetcar and commuter rail stations. On rail and rapid stops it was 10,302; 3,857 to 16,863;
        # 7,598 to 12,319
        self.assertEqual(round(h["central"]), 1318)
        self.assertAlmostEqual(h["effect_per_100_acres"], 34.2136, places=4)
        self.assertAlmostEqual(SR.run_factor(), 299.0, delta=0.05)
        self.assertAlmostEqual(h["central"] / h["effect_per_100_acres"], 770.213 / 100 * 5, delta=0.05)   # was 6,022.196 acres
        self.assertEqual((round(h["range_low"]), round(h["range_high"])), (493, 2157))
        self.assertEqual((h["fake_sets_at_or_above"], h["fake_sets"]), (35, 10000))
        self.assertEqual((round(h["loo_low"]), round(h["loo_high"])), (972, 1576))
        r = SR.headline_as_run()
        self.assertEqual((round(r["central"]), round(r["range_low"]), round(r["range_high"])), (10230, 3830, 16745))

    def test_scripted_rerun_agrees(self):
        h = SR.headline_as_run()   # the run's own numbers (land scale 1.2269)
        sc = pd.read_csv(REF / SR.SCRIPTED_FILE).set_index("set").loc["set1"]
        for a, b in (("central", "central_wi_homes"), ("range_low", "range_low_wi_homes"), ("range_high", "range_high_wi_homes"),
                     ("loo_low", "loo_low_wi_homes"), ("loo_high", "loo_high_wi_homes")):
            self.assertAlmostEqual(h[a], float(sc[b]), delta=0.01, msg=a)
        self.assertEqual(h["fake_sets_at_or_above"], int(sc["fake_sets_at_or_above_real"]))
        hold = json.loads((REF / "tod_run_2026-12-14_scripted_holdout_summary.json").read_text())
        self.assertEqual((round(hold["rms_miss_wi_homes"]), hold["inside_own_fake_range"], hold["places"]), (12698, 7, 10))

    def test_place_effects_average_to_the_central(self):
        p = SR.place_effects()
        self.assertEqual(len(p), 11)
        self.assertAlmostEqual(sum(p.values()) / 11, SR.headline()["effect_per_100_acres"], places=6)

    def test_set1_rows(self):
        od, raw = SR.optiond_table(), pd.read_csv(REF / "tod_optiond_line.csv").set_index("line")
        self.assertAlmostEqual(od.loc["optiond_average", "extra_homes_2027_2031"], 1317.6, delta=0.05)  # rail main line (was 10,302.5; before, 10,229.9)
        # upper: pooled effect per lot share x 15% x the same factor, as scripts/build_tod_optiond_line.py (was 12,520.8)
        up = od.loc["optiond_average_scaled_15"]
        self.assertEqual((round(up.extra_homes_2027_2031), round(up.range_low), round(up.range_high)), (1638, 1160, 2188))  # rail main line (was 12,804, 9,067, 17,105; before, 12,714, 9,004, 16,985)
        e, sh = SR.place_effects(), SR.lot_shares()
        self.assertAlmostEqual(sum(e.values()) / sum(sh.values()) * 0.15 * SR.factor(), up.extra_homes_2027_2031, delta=0.06)
        self.assertAlmostEqual(od.loc["optiond_scaled_10", "extra_homes_2027_2031"] * 15 / 10, up.extra_homes_2027_2031, delta=0.2)
        cl = SR.causal_table().loc["upper_average_scaled_15"]
        self.assertEqual(cl.extra_homes_2027_2031, up.extra_homes_2027_2031)
        self.assertAlmostEqual(cl.effect_per_100_acres, 42.52, delta=0.01)
        # the former lower (a lot model) is unchanged
        pd.testing.assert_series_equal(od.loc["optiond_little", raw.columns], raw.loc["optiond_little"], check_dtype=False)


if __name__ == "__main__":
    unittest.main()
