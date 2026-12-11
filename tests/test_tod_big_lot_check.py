"""Scripted big-lot check R1-R4 (missing_middleware/tod/big_lot_check.py) on synthetic events: each rule, its scope,
one-to-one pairing, the R4 vintage gate, the code list's citations, and the counted path's refusal of AI-helper rows.
Offline; no effect is computed."""
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from missing_middleware.tod import big_lot_check as BL  # noqa: E402

CFG = {"before": (2010, 2014), "after": (2016, 2020)}


def ev(rows):
    return pd.DataFrame(rows, columns=["lot_index", "homes", "permit_year", "completed_year"])


def yr(E):
    return E.permit_year.where(E.permit_year.notna(), E.completed_year)


def changed(H):
    return {(int(r.lot_index), r.window): (r.homes_corrected, r.rule) for r in H.itertuples()}


class Rules(unittest.TestCase):
    def test_thresholds_are_named_conventions(self):
        self.assertEqual((BL.CONVENTION_BIG_LOT_MIN_HOMES, BL.CONVENTION_R2_UNITS_REL_TOL, BL.CONVENTION_R2_MAX_YEARS,
                          BL.CONVENTION_R2_MAX_DIST_M, BL.CONVENTION_R3_MIN_UNITS, BL.CONVENTION_R3_YEARS,
                          BL.CONVENTION_R4_FACTOR), (100, 0.01, 2, 150.0, 20, (1, 4), 1.5))

    def test_r1_only_big_lot_windows(self):
        E = ev([(1, 150, 2012, np.nan), (1, 50, 2017, np.nan), (2, 150, 2012, np.nan)])
        H, log = BL.check("x", E, yr(E), CFG, {"place": None, "r1_not_homes": pd.Series({1: True, 2: False})})
        self.assertEqual(changed(H), {(1, "before"): (0.0, "R1")})      # lot 1 after window has 50: out of scope
        r1 = {r["window"]: r for r in log if r["rule"] == "R1"}
        self.assertEqual((r1["before"]["lots_changed"], r1["after"]["lots_changed"]), (1, 0))

    def test_r2_one_to_one_nearest_first(self):
        # one completion matches two same-size permits on lots 0 m and 100 m away: only the nearest pair is made
        E = ev([(1, 120, 2012, np.nan), (2, 120, 2012, np.nan), (3, 120, np.nan, 2013), (3, 1, np.nan, 2011)])
        xy = pd.DataFrame({"x": [0.0, 100.0, 0.0], "y": [0.0, 0.0, 0.0]}, index=[1, 2, 3])
        H, _ = BL.check("x", E, yr(E), CFG, {"place": None, "xy": xy})
        self.assertEqual(changed(H), {(3, "before"): (1.0, "R2")})      # later (completion) record dropped, lot 2 kept

    def test_r2_needs_distance_units_years(self):
        E = ev([(1, 120, 2010, np.nan), (2, 120, np.nan, 2014), (3, 130, np.nan, 2011)])
        xy = pd.DataFrame({"x": [0.0, 10.0, 200.0], "y": [0.0, 0.0, 0.0]}, index=[1, 2, 3])
        H, _ = BL.check("x", E, yr(E), CFG, {"place": None, "xy": xy})
        self.assertTrue(H.empty)            # 4 years apart; 130 units differs by >1%; and lot 3 is 200 m away

    def test_r3_reissued_same_lot(self):
        E = ev([(1, 60, 2011, np.nan), (1, 60, 2013, np.nan), (1, 60, 2019, np.nan), (2, 60, 2012, np.nan),
                (2, 60, 2013, np.nan)])
        H, _ = BL.check("x", E, yr(E), CFG, {"place": None})
        # lot 1: 2013 is a re-issue of 2011 (before window 120 -> 60); 2019 is 8 years after the kept 2011 permit and
        # is kept. Lot 2's before window has 120: its 2013 re-issue goes too.
        self.assertEqual(changed(H), {(1, "before"): (60.0, "R3"), (2, "before"): (60.0, "R3")})

    def test_r4_caps_and_vintage_gate(self):
        E = ev([(1, 100, 2011, np.nan), (1, 101, 2012, np.nan), (1, 102, 2017, np.nan), (1, 103, 2018, np.nan)])
        units = pd.Series({1: 120.0})
        H, log = BL.check("x", E, yr(E), CFG, {"place": None, "units": units, "vintage": 2021}, lag=1)
        self.assertEqual(changed(H), {(1, "before"): (120.0, "R4")})    # after window: 2021 is not later than 2020 + 1
        r4 = {r["window"]: r for r in log if r["rule"] == "R4"}
        self.assertTrue(r4["before"]["ran"])
        self.assertFalse(r4["after"]["ran"])
        self.assertIn("vintage", r4["after"]["reason"])

    def test_missing_fields_reported(self):
        E = pd.DataFrame({"lot_index": [1], "homes": [200.0], "yr": [2012]})
        H, log = BL.check("x", E, E.yr, CFG, {"place": None})
        self.assertTrue(H.empty)
        self.assertEqual({r["rule"] for r in log if not r["ran"]}, set(BL.RULES))
        self.assertTrue(all(r["reason"] for r in log))

    def test_deterministic(self):
        rng = np.random.default_rng(1)
        n = 400
        E = ev(list(zip(rng.integers(0, 30, n), rng.integers(1, 80, n).astype(float),
                        np.where(rng.random(n) < .5, rng.integers(2008, 2021, n), np.nan),
                        np.where(rng.random(n) < .5, rng.integers(2008, 2021, n), np.nan))))
        E.loc[E.permit_year.isna() & E.completed_year.isna(), "permit_year"] = 2012
        xy = pd.DataFrame({"x": rng.random(30) * 500, "y": rng.random(30) * 500}, index=range(30))
        tr = {"place": None, "xy": xy, "r1_not_homes": pd.Series(rng.random(30) < .2, index=range(30)),
              "units": pd.Series(rng.integers(10, 200, 30).astype(float), index=range(30)), "vintage": 2030}
        a, la = BL.check("x", E, yr(E), CFG, tr)
        b, lb = BL.check("x", E.sample(frac=1, random_state=3).sort_index(), yr(E), CFG, tr)
        pd.testing.assert_frame_equal(a, b)
        self.assertEqual(la, lb)


class CodeList(unittest.TestCase):
    def test_every_code_cited_one_line(self):
        t = pd.read_csv(BL.R1_CODES, dtype=str, keep_default_na=False)
        cited = t[t.status == "cited"]
        self.assertFalse(cited.duplicated(["place", "code"]).any())
        self.assertTrue(cited.source_url.str.startswith("https://").all())
        self.assertTrue((cited.lot_use_value != "").all())
        self.assertEqual(set(t.place), {"cook", "denver", "king", "multnomah", "mecklenburg", "salt_lake"})
        # left out as drafted: mixed use, exempt, vacant land, parks, retirement facilities
        self.assertFalse(cited.lot_use_value.str.contains("MIXED USE|Retirement|ORS 308|VACANT|PARK|SENIOR", case=False).any())

    def test_flagged_places_have_no_list(self):
        self.assertIsNone(BL.r1_values("mecklenburg"))
        self.assertIsNone(BL.r1_values("salt_lake"))
        self.assertIn("Hotel/Motel", BL.r1_values("king"))


class CountedPath(unittest.TestCase):
    def test_ai_helper_rows_not_applied_by_default(self):
        self.assertFalse(BL.AI_HELPER_ROWS_NOT_FOR_COUNTED_RESULTS)
        self.assertTrue(BL.scripted_rule_rows("denver_2018").empty)
        h = BL.scripted_rule_rows("phl_x")
        self.assertTrue(h.empty or h.case.str.startswith("phl_").all())


if __name__ == "__main__":
    unittest.main()


class ScriptedRuleRowsOnlyRules(unittest.TestCase):
    """Audit 2026-12-11: every applied New York or Philadelphia row must be a scripted rule row."""

    def test_only_rule_rows_applied(self):
        import pandas as pd
        from missing_middleware.tod import big_lot_check as BL
        E = pd.read_csv(BL.HAND_CHECK_EVIDENCE)
        k = ["case", "lot_index", "window", "class"]
        cases = sorted(c for c in pd.read_csv(BL.HAND_CHECK)["case"].unique() if c.startswith(BL.SCRIPTED_RULE_PREFIXES))
        self.assertTrue(cases)
        applied = 0
        for c in cases:
            R = BL.scripted_rule_rows(c).merge(E[k + ["evidence_kind"]], on=k, how="left")
            applied += len(R)
            self.assertTrue(R["evidence_kind"].str.startswith("rule ").all(), c)
        self.assertEqual(applied, 3929)
