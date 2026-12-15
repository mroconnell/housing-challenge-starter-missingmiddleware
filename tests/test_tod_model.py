"""Offline tests for the TOD Gate 3 model (docs/tod/GATE3_MODEL_SPEC.md section 8; docs/tod/MODEL.md).

Unit tests of the pure functions in missing_middleware/tod/model.py, plus checks on the committed
outputs in reference/: nothing negative, land at the law adds zero, areas add up to counties,
districts and the state, the baseline matches the shared baseline's near-stop split, the Madison
predictions exist and the run script never reads Madison permits, and no parcel ids are committed."""
import math
import re
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from missing_middleware.tod import model as M  # noqa: E402
from missing_middleware.tod import study_run as SR  # noqa: E402

REF = ROOT / "reference"
GAPS = [0.33, 0.31, 0.89, 1.61, 0.22]


class TestRamp(unittest.TestCase):
    def test_ramp_averages_one_and_keeps_shape(self):
        r = M.ramp_from_gaps(GAPS)
        self.assertAlmostEqual(sum(r) / 5, 1.0)
        for a, g in zip(r, GAPS):
            self.assertAlmostEqual(a * np.mean(GAPS), g)

    def test_year5_alternative_replaces_only_year5(self):
        base, alt = M.ramp_from_gaps(GAPS), M.ramp_year5_alternative(GAPS)
        self.assertEqual(base[:4], alt[:4])
        self.assertAlmostEqual(alt[4], np.mean(GAPS[2:5]) / np.mean(GAPS))


class TestMethodA(unittest.TestCase):
    def test_formula(self):
        # 10 eligible acres x 1.5 added FAR x r 0.5 x ramp 1 = 7.5 homes per year
        add = M.method_a_addition(10 * 1.5 * M.SQFT_PER_ACRE, 0.5, [1, 1, 1, 1, 1])
        self.assertTrue(np.allclose(add, 7.5))

    def test_land_at_the_law_adds_zero_and_never_negative(self):
        self.assertTrue(np.all(M.method_a_addition(0.0, 0.67, M.ramp_from_gaps(GAPS)) == 0))
        self.assertTrue(np.all(M.method_a_addition(-5e6, 0.67, M.ramp_from_gaps(GAPS)) == 0))

    def test_fallback_floor_area_identity(self):
        self.assertEqual(M.fallback_added_floor_area(100, 1467), 146_700)
        self.assertEqual(M.fallback_added_floor_area(-3, 1467), 0)


class TestMethodB(unittest.TestCase):
    P = M.FeasibilityParams(cap_rate=0.05, opex_ratio=0.4, cost_per_sqft=200, sqft_per_home=1000)

    def test_value_cost_and_break_even(self):
        self.assertAlmostEqual(M.value_per_home(2000, self.P), 12 * 2000 * 0.6 / 0.05)
        self.assertEqual(M.cost_per_home(self.P), 200_000)
        be = M.break_even_rent(self.P)
        self.assertAlmostEqual(M.value_per_home(be, self.P), M.cost_per_home(self.P))

    def test_feasibility_includes_land(self):
        # value 288,000 - cost 200,000 = 88,000 margin per home; 10 homes: 880,000
        f = M.is_feasible(np.array([10, 10, 0]), np.array([2000, 2000, 2000]), np.array([800_000, 900_000, 0]), self.P)
        self.assertEqual(f.tolist(), [True, False, False])

    def test_take_up_without_feasible_capacity_is_undefined(self):
        self.assertTrue(math.isnan(M.take_up_rate(100, 8, 0)))
        self.assertTrue(np.all(np.isnan(M.method_b_addition(500, float("nan"), [1] * 5))))
        self.assertAlmostEqual(M.take_up_rate(80, 8, 1000), 0.01)

    def test_bootstrap_brackets_point(self):
        lo, hi = M.bootstrap_take_up([10, 50, 200, 5], 8, 5000)
        tu = M.take_up_rate(265, 8, 5000)
        self.assertLessEqual(lo, tu)
        self.assertGreaterEqual(hi, tu)


def read(name):
    return pd.read_csv(REF / name, dtype={"area_id": str})


class TestMadisonPredictions(unittest.TestCase):
    """The Madison test's blind prediction (2026-10-26): a frozen record since 2026-12-14, no longer written or shown."""

    def test_file_and_rows(self):
        p = read("tod_madison_test_predictions.csv")
        self.assertIn("A", set(p.method))
        self.assertIn("B", set(p.method))
        a = p[(p.method == "A") & p.variant.str.startswith("main")].iloc[0]
        self.assertLessEqual(a.interval90_low, a.prediction)
        self.assertLessEqual(a.prediction, a.interval90_high)
        b = p[(p.method == "B") & p.variant.str.startswith("main")].iloc[0]
        self.assertTrue(pd.notna(b.prediction) or b.status.startswith("not computable"))

    def test_blind_no_madison_permits_read(self):
        src = (ROOT / "scripts" / "run_tod_model.py").read_text() + (ROOT / "missing_middleware" / "tod" / "model.py").read_text()
        for bad in ("madison_permits", "construction_summary", "madison_new_multifamily", "floor_area_per_home("):
            self.assertNotIn(bad, src)


class TestNetSizing(unittest.TestCase):
    """Sizing by citywide net effect (spec section 9, proposed): the switch and its outputs."""

    def test_timing_and_total(self):
        e = M.NetEffect(0.008, M.timing_from_ramp(M.ramp_from_gaps(GAPS)))
        tot = M.net_effect_total(100_000, e)
        self.assertAlmostEqual(tot.sum(), 800.0)
        self.assertTrue((tot >= 0).all())
        with self.assertRaises(ValueError):
            M.timing_from_profile([-2.63, 2.34, 6.79, 8.95, 12.09])  # a negative year would subtract
        # measured yearly effects keep a negative year (AQ-080, no zero floor); shares still sum to 1
        t = M.timing_from_yearly_effects([25.5778, -5.223, 85.9163, 42.3403, 19.0751])
        self.assertAlmostEqual(sum(t), 1.0)
        self.assertAlmostEqual(t[1], -0.0311, places=4)
        tot = M.net_effect_total(100_000, M.NetEffect(0.01, t))
        self.assertAlmostEqual(tot.sum(), 1000.0)
        self.assertLess(tot[1], 0)
        with self.assertRaises(ValueError):
            M.timing_from_yearly_effects([1.0, -2.0, 0.5, 0.2, 0.1])  # sum not positive
        with self.assertRaises(ValueError):
            M.NetEffect(0.01, (0.3, 0.3, 0.3, 0.3, 0.3))  # does not sum to 1
        # the smoothed ramp's logistic shares (2026-12-15): positive, sum to 1, symmetric about a midpoint of 2.5
        t = M.timing_logistic(2.99, 0.57)
        self.assertAlmostEqual(sum(t), 1.0)
        np.testing.assert_allclose(t, [0.0252, 0.1244, 0.3671, 0.3626, 0.1208], atol=1e-4)
        np.testing.assert_allclose(M.timing_logistic(2.5, 1.0), M.timing_logistic(2.5, 1.0)[::-1])
        with self.assertRaises(ValueError):
            M.timing_logistic(2.0, 0.0)

    def test_switch(self):
        df = pd.DataFrame({"area_id": ["a", "b", "c"], **{f"add_y{k}": [3.0 * k, 1.0 * k, 0.0] for k in M.YEARS}})
        self.assertTrue(M.size_additions(df, "per_acre").equals(df))
        e = M.NetEffect(0.01, (0.2,) * 5)
        out = M.size_additions(df, "net_effect", 10_000, e)
        ycols = [f"add_y{k}" for k in M.YEARS]
        self.assertAlmostEqual(out[ycols].sum().sum(), 100.0)
        self.assertAlmostEqual(out.loc[0, ycols].sum() / out[ycols].sum().sum(), 0.75)
        self.assertEqual(out.loc[2, ycols].sum(), 0.0)
        with self.assertRaises(ValueError):
            M.size_additions(df, "other")

    def test_cap_by_group(self):
        df = pd.DataFrame({"add_y1": [60.0, 60.0, 10.0], **{f"add_y{k}": [1.0, 1.0, 1.0] for k in (2, 3, 4, 5)}})
        out = M.cap_by_group(df, pd.Series(["m", "m", "x"]), {"m": 30.0})
        self.assertAlmostEqual(out.add_y1[:2].sum(), 30.0)
        self.assertEqual(out.add_y1[2], 10.0)
        self.assertEqual(out.add_y2.tolist(), [1.0, 1.0, 1.0])

    def test_outputs(self):
        st = read("tod_model_statewide.csv")
        area = read("tod_model_by_area.csv")
        self.assertEqual(set(st.sizing), {"net_effect"})
        five = st.year == "2027-2031"
        self.assertTrue(M.check_no_negative(st[five].addition))
        # 2026-12-15: the smoothed ramp's shares are all positive, so every year's addition is positive (the measured
        # build-up, AQ-080 to 2026-12-15, dipped below zero in 2028; no zero floor was ever applied)
        self.assertTrue(M.check_no_negative(st[~five].addition))
        # the little line's range may go below zero (best lot model; owner rule: no evidence-free floors)
        self.assertTrue(M.check_no_negative(st[five & (st.scenario != "little")].addition_range_low.dropna()))
        lit = st[(st.scenario == "little") & (st.year == "2027-2031")].iloc[0]
        self.assertLess(lit.addition_range_low, lit.addition)
        self.assertGreater(lit.addition_range_high, lit.addition)
        add_cols = [f"add_{y}" for y in (2027, 2029, 2030, 2031)] + ["add_2027_2031"]   # 2028 dips as measured (AQ-080)
        self.assertTrue(M.check_no_negative(area[add_cols].to_numpy().ravel()))
        net = st[st.year == "2027-2031"].set_index("scenario")
        # totals reconcile: state = share x stock; areas, counties and districts add to the state
        for sid, r in net.iterrows():
            self.assertAlmostEqual(r.addition, r.parameter * r.stock_homes_station_areas, delta=1e-4 * r.addition + 0.01)
            self.assertAlmostEqual(area[area.scenario == sid].add_2027_2031.sum(), r.addition, delta=0.05)
            for name in ("tod_model_by_county.csv", "tod_model_by_assembly_district.csv", "tod_model_by_senate_district.csv"):
                d = read(name)
                self.assertAlmostEqual(d[d.scenario == sid].add_2027_2031.sum(), r.addition, delta=1.0, msg=name)
                self.assertAlmostEqual(d[d.scenario == sid].baseline_near_central_2027_2031.sum(), 60.61, delta=1.0, msg=name)  # baseline v6 (was 15,342.82 on v5); 11,526.55 with stops located in WI; 60.61 on the rail main line, 1/4 mile (2026-12-14)
        yrs = st[st.year != "2027-2031"].groupby("scenario").addition.sum()
        for sid, v in yrs.items():
            self.assertAlmostEqual(v, net.loc[sid, "addition"], delta=0.01)
        t = net.addition
        self.assertLess(t["little"], t["typical"])
        self.assertLess(t["typical"], t["strong"])
        # the reference line (median of the three published studies, 2,509) is not shown; since AQ-072 it sits below the lower line
        self.assertLess(net.loc["typical", "addition_range_low"], t["typical"])
        self.assertLess(t["typical"], net.loc["typical", "addition_range_high"])
        self.assertAlmostEqual(float(net.stock_homes_station_areas.iloc[0]), 12_924, delta=0.5)  # rail main line, 1/4 mile (2026-12-14; was 313,627; before 313,564)
        # option D (AQ-071, owner 2026-11-02): little = best lot model, central = the 11 district places' average,
        # strong = that average scaled to a 15% district; totals and ranges straight from reference/tod_optiond_line.csv
        od = SR.optiond_table()  # central row from the study-set run of 2026-12-11, set 1 (owner 2026-12-14)
        # statewide scale (owner 2026-11-02 14:54): 1/4-mile rail and rapid lot acres, state / Milwaukee + Madison cities;
        # since 2026-12-14 both on A's lot method (reference/tod_statewide_land_scale.csv; was 1.2269 from tod_station_areas.csv)
        # rail main line (2026-12-14): the stations are rail, streetcar and commuter rail (flag_rail), and the scale is
        # statewide acres / the run's 4,874.093, so wi_acres x scale = the statewide 770.213 acres (was 1.2356 = state / two cities)
        ls = read("tod_statewide_land_scale.csv").set_index("place").loc["Wisconsin (all places)"]
        self.assertEqual(ls.stop_flag, "flag_rail")
        self.assertAlmostEqual(ls.statewide_acres, 770.213, delta=0.001)
        self.assertAlmostEqual(ls.acres_part1, 520.103, delta=0.001)
        scale = ls.statewide_acres / 4874.093
        self.assertTrue((od.statewide_scale.round(6) == round(scale, 6)).all())
        lf = read("tod_optiond_wisconsin_lot_place_fix_equal_fill_k5_s1.csv").drop_duplicates("band").set_index("band").loc["0-1/4"]
        self.assertAlmostEqual(od.loc["optiond_little", "extra_homes_2027_2031"], lf.central * scale / (89_528 / 80_930), delta=0.06)
        for share, tot in ((10, 1091.7), (25, 2729.3)):  # rail main line (was 8,536.2 and 21,340.6 on rail and rapid stops)
            self.assertAlmostEqual(od.loc[f"optiond_scaled_{share}", "extra_homes_2027_2031"], tot, delta=0.05)
            d = read("tod_model_sensitivities.csv")
            d = d[(d.sizing == "net_effect") & (d.sensitivity == f"district_{share}")].addition_2027_2031.iloc[0]
            self.assertAlmostEqual(d, tot, delta=0.05)
        self.assertAlmostEqual(od.loc["optiond_average_scaled_15", "extra_homes_2027_2031"] * 10 / 15,
                               od.loc["optiond_scaled_10", "extra_homes_2027_2031"], delta=0.1)
        bc = read("tod_optiond_broad_check.csv").set_index("city")
        self.assertEqual(len(bc), 6)
        self.assertAlmostEqual(bc.loc["median", "miss_average_rule"], 42.94, delta=0.05)
        self.assertAlmostEqual(bc.loc["median", "miss_zero"], 10.58, delta=0.05)
        # AQ-072 (owner 2026-11-03 00:17): lower = edge-test floor, central = D-11 average; the 2x2 near new lines was the
        # upper until AQ-075 and is kept in the file as a what-if
        cl = SR.causal_table()  # upper row from set 1 (owner 2026-12-14)
        self.assertAlmostEqual(cl.loc["causal_lower_edge", "extra_homes_2027_2031"], 509.8, delta=0.5)  # rail main line (was 3,986.1; before 3,958.0)
        self.assertAlmostEqual(cl.loc["causal_upper_2x2", "extra_homes_2027_2031"], 1732.4, delta=0.5)   # (was 13,546.0)
        self.assertAlmostEqual(cl.loc["causal_upper_2x2", "effect_per_100_acres"], 44.985, delta=0.002)
        self.assertAlmostEqual(cl.loc["causal_lower_edge", "effect_per_100_acres"] * 0.15 * 770.213 / 100 * 5,
                               cl.loc["causal_lower_edge", "extra_homes_2027_2031"], delta=2.0)
        se0 = read("tod_model_sensitivities.csv")
        se0 = se0[se0.sizing == "net_effect"]
        # AQ-075 (owner 2026-11-03 11:52): upper = the D-11 average scaled to 15% (the option D upper before AQ-072);
        # the 2x2 (13,451) and the trend-adjusted 2x2 (from the T2b-PT file) are what-ifs
        up = cl.loc["upper_average_scaled_15"]
        for c in ("extra_homes_2027_2031", "range_low", "range_high"):
            self.assertEqual(up[c], od.loc["optiond_average_scaled_15", c], c)
        self.assertAlmostEqual(up.extra_homes_2027_2031, 1637.6, delta=0.05)  # rail main line (was 12,804.3; before 12,714.2 and 12,520.8)
        pt = read("tod_causal_line_age_pretrend.csv")
        ta = pt[(pt.version == "trend-adjusted") & (pt["row"] == "upper")].iloc[0]
        tw = cl.loc["whatif_2x2_trend_adjusted"]
        rs = od.loc["optiond_average", "statewide_scale"] / 1.2269   # that file's Wisconsin columns use the run's 1.2269
        for c, v in (("extra_homes_2027_2031", ta.wisconsin), ("range_low", ta.wisconsin_lo90), ("range_high", ta.wisconsin_hi90),
                     ("loo_low", ta.wisconsin_loo_low), ("loo_high", ta.wisconsin_loo_high)):
            self.assertAlmostEqual(tw[c], v * rs, delta=0.06, msg=c)
        self.assertAlmostEqual(tw.extra_homes_2027_2031, 724.3, delta=0.5)   # rail main line (was 5,663.4)
        self.assertNotIn("optiond_upper", set(se0.sensitivity), "the option D upper is the upper line now, not a what-if")
        # rail main line (was 13,546.0 / 5,663.4 / 829.6 / 6,981.0)
        for sens, sc, v in (("upper_2x2", "strong", 1732.4), ("upper_2x2_trend_adjusted", "strong", 724.3),
                            ("optiond_lower", "little", 106.1), ("line_age_matched", "typical", 892.8)):
            self.assertAlmostEqual(se0[(se0.sensitivity == sens) & (se0.scenario == sc)].addition_2027_2031.iloc[0], v, delta=0.1, msg=sens)
        # rail main line, 2026-12-14 (was 3,986.1 / 10,302.5 / 12,804.3 with ranges 2,295.6-5,832.1, 7,598.4-12,319.1, 9,067.3-17,105.1)
        for sid, line, tot, lo, hi in (("little", "causal_lower_edge", 509.8, 293.6, 745.9),
                                       ("typical", "optiond_average", 1317.6, 971.8, 1575.5),
                                       ("strong", "upper_average_scaled_15", 1637.6, 1159.6, 2187.6)):
            src = cl if line in cl.index else od
            self.assertAlmostEqual(src.loc[line, "extra_homes_2027_2031"], tot, delta=0.05)
            self.assertAlmostEqual(net.loc[sid, "addition"], tot, delta=0.05)
            self.assertAlmostEqual(net.loc[sid, "addition_range_low"], lo, delta=0.05)
            self.assertAlmostEqual(net.loc[sid, "addition_range_high"], hi, delta=0.05)
        se = read("tod_model_sensitivities.csv")
        se = se[se.sizing == "net_effect"]
        la = se[(se.sensitivity == "la_toc_little") & (se.scenario == "little")].addition_2027_2031.iloc[0]
        self.assertAlmostEqual(la / float(net.stock_homes_station_areas.iloc[0]), 0.0004 * 5 / 6 / 0.61, places=7)
        # the former lines (broader law) are labelled what-ifs
        fs = se[(se.sensitivity == "former_strong_auckland") & (se.scenario == "strong")].iloc[0]
        self.assertAlmostEqual(fs.parameter, 21_808 / 530_300 / 0.752, places=4)
        self.assertAlmostEqual(fs.addition_2027_2031, 706.8, delta=0.5)  # 12,924 station-area homes, rail main line (2026-12-14; was 17,151.0 on 313,627; before 17,147.6)
        # owner 2026-12-14 ("TOD can drop them"): the earlier lines that used the team-coded zoning tables are gone
        for gone in ("former_central_average_reform", "former_little_station_area", "drift_central", "old_law_placement"):
            self.assertNotIn(gone, set(se.sensitivity), gone)
        self.assertEqual(set(read("tod_model_sensitivities.csv").sizing), {"net_effect"})
        for sens, k in (("typical_range", "typical"), ("strong_range", "strong"), ("little_range", "little")):
            g = se[se.sensitivity == sens].set_index("scenario").addition_2027_2031
            self.assertAlmostEqual(g[f"{k}_low"], net.loc[k, "addition_range_low"], delta=0.05)
            self.assertAlmostEqual(g[f"{k}_high"], net.loc[k, "addition_range_high"], delta=0.05)
        # Stacy et al. kept as a labelled comparison, at its published 0.008
        sens = read("tod_model_sensitivities.csv")
        st = sens[(sens.sensitivity == "stacy_typical") & (sens.scenario == "typical")]
        self.assertAlmostEqual(float(st.parameter.iloc[0]), 0.008, places=7)

    def test_auckland_rescaled_profile(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        import importlib.util
        spec = importlib.util.spec_from_file_location("rtm", ROOT / "scripts" / "run_tod_model.py")
        rtm = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(rtm)
        prof = rtm.auckland_profile_rescaled()
        self.assertEqual(sorted(prof), [2017, 2018, 2019, 2020, 2021])
        self.assertAlmostEqual(sum(prof.values()), 21_808, delta=0.01)
        self.assertTrue(all(v > 0 for v in prof.values()))

    def test_placement_and_year5_sensitivity(self):
        # AQ-071: each place's share of the statewide homes = its share of lot acres within 1/4 mile of rail and rapid
        # stops. The old-law placement what-if (AQ-051) and its coded/fallback ratio were dropped on 2026-12-14 (they
        # used the team-coded zoning tables). Since 2026-12-14 the acres are the land-scale table's (decision 2).
        ls = read("tod_statewide_land_scale.csv")
        qa = ls[ls.place != "Wisconsin (all places)"].groupby("place").acres.sum()
        area0 = read("tod_model_by_area.csv")
        typ0 = area0[area0.scenario == "typical"].set_index("name").add_2027_2031
        tot = typ0.sum()
        # rail main line (2026-12-14): only Milwaukee and Kenosha have qualifying land; Madison gets none
        self.assertNotIn("Madison city", qa.index)
        for city in ("Milwaukee city", "Kenosha city"):
            self.assertAlmostEqual(typ0[city] / tot, qa[city] / qa.drop("(unknown)", errors="ignore").sum(), delta=0.002, msg=city)
        area = read("tod_model_by_area.csv")
        typ = area[area.scenario == "typical"].set_index("name")
        self.assertGreater(typ.loc["Kenosha city", "add_2027_2031"], 0)   # was Wauwatosa before the rail main line
        self.assertEqual(round(typ.add_2027_2031.sum() / tot, 6), 1.0)
        sens = read("tod_model_sensitivities.csv")
        net = sens[sens.sizing == "net_effect"]
        main = net[net.sensitivity == "main"].set_index("scenario").addition_2027_2031
        for sid in ("no_suburbs", "ramp_new_york", "ramp_year5_alt", "rapid_only", "high", "b_half"):
            alt = net[net.sensitivity == sid].set_index("scenario").addition_2027_2031
            for k in ("little", "typical", "strong"):
                self.assertAlmostEqual(alt[k], main[k], delta=0.01, msg=sid)
        # 2026-12-15 (docs/tod/SMOOTH_RAMP_PLAN_2026-12-15.md): the lines are timed by the smoothed ramp that won the
        # leave-one-place-out test (reference/tod_smooth_ramp_check.csv; logistic m 2.99, s 0.57); the New York ramp
        # is a timing-only what-if
        sc = pd.read_csv(REF / "tod_smooth_ramp_check.csv")
        w = sc[(sc.section == "score") & (sc.winner.astype(str) == "True")].iloc[0]
        self.assertEqual(w.candidate, "logistic")
        m = net[(net.sensitivity == "main") & (net.scenario == "typical")].iloc[0]
        got = np.array([m[f"add_{y}"] for y in range(2027, 2032)]) / m.addition_2027_2031
        np.testing.assert_allclose(got, M.timing_logistic(float(w.m), float(w.s)), atol=1e-6)
        np.testing.assert_allclose(got, [0.0252, 0.1244, 0.3671, 0.3626, 0.1208], atol=1e-4)
        self.assertTrue((got > 0).all())
        nyr = net[(net.sensitivity == "ramp_new_york") & (net.scenario == "typical")].iloc[0]
        self.assertAlmostEqual(nyr.add_2030 / nyr.addition_2027_2031, 0.479, delta=0.001)
        y5 = net[(net.sensitivity == "ramp_year5_alt") & (net.scenario == "typical")].iloc[0]
        m5 = net[(net.sensitivity == "main") & (net.scenario == "typical")].iloc[0]
        self.assertGreater(y5.add_2031, m5.add_2031)

    def test_checks_are_the_net_effect_scale_check(self):
        # the Madison share rows and the per-acre scale rows (team-coded zoning tables) were dropped on 2026-12-14
        ck = read("tod_model_checks.csv")
        self.assertEqual(set(ck.check), {"scale"})
        self.assertEqual(set(ck.sizing), {"net_effect"})
        self.assertEqual(set(ck.scenario), {"little", "typical", "strong", "reference_line"})

    def test_model_never_opens_the_zoning_tables(self):
        src = (ROOT / "scripts" / "run_tod_model.py").read_text()
        self.assertNotIn("read_rules", src)
        self.assertNotIn("rule_table", src)
        self.assertNotIn("tod_zoning_rules_{", src)


class TestPrivacy(unittest.TestCase):
    def test_no_parcel_ids(self):
        long_num = re.compile(r"(?<![\w.:/-])\d{8,}(?![\w.])")
        for f in sorted(REF.glob("tod_model*.csv")) + [REF / "tod_madison_test_predictions.csv"]:
            text = f.read_text()
            head = text.splitlines()[0].lower()
            for bad in ("parcel", "taxkey", "pin"):
                self.assertNotIn(bad, head.split(","), f.name)
            stripped = re.sub(r"https?://\S+", "", text)
            stripped = re.sub(r"muni:\d+", "", stripped)
            self.assertIsNone(long_num.search(stripped), f"{f.name}: long number {long_num.search(stripped)}")


if __name__ == "__main__":
    unittest.main()
