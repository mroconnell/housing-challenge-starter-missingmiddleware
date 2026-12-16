"""TOD tool bundle (scripts/build_tod_bundle.py): contract keys, validation, numbers equal the reference CSVs,
byte-for-byte rebuild, and no parcel ids."""
import hashlib
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from missing_middleware.tod import study_run as SR  # noqa: E402
REF = ROOT / "reference"
RUNS = ROOT / "ui" / "public" / "scenarios" / "tod" / "runs"


@unittest.skipUnless((RUNS / "latest.json").exists(), "TOD bundle not built")
class TestTodBundle(unittest.TestCase):
    def setUp(self):
        self.run = json.loads((RUNS / "latest.json").read_text())["run_id"]
        self.d = RUNS / self.run
        self.m = json.loads((self.d / "manifest.json").read_text())
        self.sw = json.loads((self.d / "statewide.json").read_text())
        self.areas = json.loads((self.d / "areas.json").read_text())

    def test_contract_keys_and_validation(self):
        for k in ("run_id", "scenario_id", "title", "outcome", "dates", "vintages", "validation", "repo_url", "inputs"):
            self.assertIn(k, self.m)
        for k in ("short", "long", "rate_units", "count_units"):
            self.assertIn(k, self.m["outcome"])
        self.assertEqual(self.m["run_id"], self.run)
        self.assertEqual(self.m["validation"]["failed"], 0)
        self.assertGreater(self.m["validation"]["passed"], 0)
        for f in self.m["files"]:
            self.assertTrue((self.d / f).exists(), f)
        self.assertEqual([p.name for p in RUNS.iterdir() if p.is_dir()], [self.run], "only the current run is kept")

    def test_run_id_is_hash_of_inputs(self):
        hs = []
        adu = json.loads((ROOT / "ui" / "public" / "runs" / "latest.json").read_text())["run_id"]
        for i in self.m["inputs"]:
            # the ADU outline file is listed through ADU's latest pointer, not a run id
            self.assertNotRegex(i["path"], r"runs/adu-[0-9a-f]+/", i["path"])
            p = ROOT / i["path"].replace("<latest>", adu)
            self.assertTrue(p.exists(), i["path"])
            self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), i["sha256"], i["path"])
            hs.append(i["sha256"])
        self.assertEqual(self.run, "tod-" + hashlib.sha256("".join(hs).encode()).hexdigest()[:10])

    def test_statewide_numbers_match_reference(self):
        st = pd.read_csv(REF / "tod_model_statewide.csv")
        five = st[st["year"].astype(str) == "2027-2031"].set_index("scenario")
        for sc in self.sw["scenarios"]:
            self.assertAlmostEqual(sc["additional_total"], five.loc[sc["id"], "addition"], delta=0.01)
            self.assertAlmostEqual(sc["with_law_total"], five.loc[sc["id"], "with_law_central"], delta=0.01)
            yrs = st[(st["scenario"] == sc["id"]) & (st["year"].astype(str) != "2027-2031")].sort_values("year")["addition"].tolist()
            for a, b in zip(sc["by_year"], yrs):
                self.assertAlmostEqual(a, b, delta=0.01)
        self.assertAlmostEqual(self.sw["baseline"]["total"], five.loc["typical", "baseline_near_stops_central"], delta=0.01)
        # AQ-054: no median line with fewer than 4 comparable cases (TOD has one whole-city study per scenario)
        self.assertNotIn("reference_line", self.sw)
        self.assertFalse(self.sw["median_line"]["shown"])
        self.assertEqual(self.sw["median_line"]["n_studies"], len(self.sw["scenarios"]))
        self.assertLess(self.sw["median_line"]["n_studies"], self.sw["median_line"]["min_cases"])
        self.assertEqual(self.sw["stock_homes"], int(five.loc["typical", "stock_homes_station_areas"]))
        d = pd.read_csv(REF / "tod_definition_summary.csv").set_index("definition")
        for row in self.sw["ladder"]:
            self.assertEqual(row["homes"], int(d.loc[row["id"], "homes"]))
        homes = [r["homes"] for r in self.sw["ladder"]]
        self.assertEqual(homes, sorted(homes), "ladder runs narrowest to widest")

    def test_shared_units_match_reference(self):
        """AQ-054: extra homes a year statewide against the shared all-housing baseline, and shares of Wisconsin's ACS
        2020-2024 home count, all from the reference files."""
        hb = pd.read_csv(REF / "housing_baseline_statewide_by_year.csv")
        proj = hb[(hb["kind"] == "projected") & (hb["structure_type"] == "all") & hb["year"].between(2027, 2031)]
        state_base = proj["central"].sum()
        self.assertAlmostEqual(self.sw["state_baseline_total"], state_base, delta=0.01)
        self.assertAlmostEqual(self.sw["state_baseline_per_year"], state_base / 5, delta=0.01)
        hh = pd.read_csv(REF / "gate5_housing_health.csv")
        acs = int(hh[hh["indicator"] == "total_housing_units_acs"]["value"].iloc[0])
        self.assertEqual(self.sw["acs_homes"], acs)
        for sc in self.sw["scenarios"]:
            self.assertAlmostEqual(sc["per_year"], sc["additional_total"] / 5, delta=0.001)
            self.assertAlmostEqual(sc["share_of_state_baseline"], sc["additional_total"] / state_base, delta=1e-6)
            self.assertAlmostEqual(sc["share_of_acs_homes"], sc["additional_total"] / acs, delta=1e-6)
        # by area: each place's all-housing baseline, and every level plus the unallocated row adds up to the state
        ab = pd.read_csv(REF / "housing_baseline_by_area.csv").groupby("area_id")["five_year_central"].sum()
        for m in self.areas["munis"]:
            self.assertAlmostEqual(m["all_baseline"], ab[m["id"]], delta=0.001, msg=m["name"])
        unalloc = ab[~ab.index.str.startswith("muni:")].sum()
        self.assertAlmostEqual(self.areas["all_baseline_unallocated"], unalloc, delta=0.001)
        for lvl in ("counties", "assembly", "senate"):
            self.assertAlmostEqual(self.areas[lvl]["all_baseline_total"] + self.areas["all_baseline_unallocated"], state_base, delta=1, msg=lvl)

    def test_areas_match_reference(self):
        a = pd.read_csv(REF / "tod_model_by_area.csv")
        for m in self.areas["munis"]:
            for sc, v in m["add"].items():
                ref = a[(a["area_id"] == m["id"]) & (a["scenario"] == sc)]["add_2027_2031"].iloc[0]
                self.assertAlmostEqual(v, ref, delta=0.01)
        c = pd.read_csv(REF / "tod_model_by_county.csv")
        for row in self.areas["counties"]["rows"]:
            ref = c[(c["county"] == row["name"]) & (c["scenario"] == "typical")]["add_2027_2031"].iloc[0]
            self.assertAlmostEqual(row["add"]["typical"], ref, delta=0.01)
        se = pd.read_csv(REF / "tod_model_sensitivities.csv")
        mm = se[(se["sizing"] == "net_effect") & (se["group"] == "main") & (se["scenario"] == "typical")].iloc[0]
        met = {m["id"]: m for m in self.areas["metros"]}
        self.assertAlmostEqual(met["milwaukee"]["add"]["typical"], mm["milwaukee_metro_2027_2031"], delta=0.5)
        self.assertAlmostEqual(met["madison"]["add"]["typical"], mm["madison_metro_2027_2031"], delta=0.5)

    def test_today_density_matches_reference(self):
        """Today screen: homes per acre of land within 1/4 and 1/2 mile of rail and rapid stops and in the 1/2-1 mile ring
        (2020 snapshot), Wisconsin beside the five older non-industrial reforms (BelRed left out), from the reference CSV."""
        self.assertIn("today.json", self.m["files"])
        t = json.loads((self.d / "today.json").read_text())
        d = pd.read_csv(REF / "tod_today_density.csv").set_index(["place", "band"])
        bands = {"quarter": "quarter_mile", "half": "half_mile", "ring": "ring_half_to_one_mile"}
        pooled = "five older non-industrial reforms (pooled)"
        rows = [("Wisconsin (all)", t["state"]), (pooled, t["five_places"])] + \
            [(x["label"], x) for x in t["systems"]] + [(x["id"], x) for x in t["reforms"]]
        for place, got in rows:
            for k, band in bands.items():
                ref = d.loc[(place, band)]
                self.assertEqual(got[k]["homes"], int(ref["homes_2020"]), place)
                self.assertEqual(got[k]["stops"], int(ref["n_stops"]), place)
                self.assertAlmostEqual(got[k]["homes_per_acre"], ref["homes_per_acre"], delta=0.006, msg=place)
            ring = d.loc[(place, "ring_half_to_one_mile")]
            for k, band in (("quarter", "quarter_mile"), ("half", "half_mile")):
                near = d.loc[(place, band)]
                want = (near["homes_2020"] / near["land_acres"]) / (ring["homes_2020"] / ring["land_acres"])
                self.assertAlmostEqual(got["vs_ring"][k], want, delta=0.002, msg=place)
        # systems' rings do not overlap, so they add up to Wisconsin's
        self.assertEqual(sum(x["ring"]["homes"] for x in t["systems"]), t["state"]["ring"]["homes"])
        stops = pd.read_csv(REF / "tod_stops.csv")
        self.assertEqual(t["stops_total"], int(stops["flag_a_rapid"].astype(bool).sum()))
        self.assertEqual([x["half"]["stops"] for x in t["systems"]], [106, 138, 23])  # Kenosha + Metra (stops located in WI, 2026-12-14)
        self.assertEqual([x["place"] for x in t["reforms"]], ["Austin", "Salt Lake City", "Saint Paul", "Seattle", "Seattle"])
        self.assertEqual([x["id"] for x in t["left_out"]], ["bellevue_belred_2009"])
        self.assertEqual(t["reform_years"], [2009, 2014])
        # five together counts each stop once (Beacon Hill is in both Seattle reforms)
        self.assertEqual(t["five_places"]["half"]["stops"], 34)
        self.assertEqual(sum(x["half"]["stops"] for x in t["reforms"]) - t["stops_counted_twice"], 34)
        # BelRed stays in the file, flagged; the five-place pool has no industrial rezone in it
        self.assertEqual(int(d.loc[("bellevue_belred_2009", "half_mile"), "industrial_rezone"]), 1)
        self.assertEqual(int(d.loc[(pooled, "half_mile"), "industrial_rezone"]), 0)
        # context: Wisconsin's 1/2-mile land at the five places' pooled density
        w, p = d.loc[("Wisconsin (all)", "half_mile")], d.loc[(pooled, "half_mile")]
        extra = (p["homes_2020"] / p["land_acres"] - w["homes_2020"] / w["land_acres"]) * w["land_acres"]
        c = t["context"]["half"]
        self.assertAlmostEqual(c["extra_homes"], extra, delta=0.1)
        self.assertEqual(c["extra_homes_rounded"], round(extra, -2))
        self.assertAlmostEqual(c["extra_share"], extra / w["homes_2020"], delta=1e-4)
        self.assertNotIn("ratio", t, "the rest-of-city ratio is no longer on the screen")

    def test_option_d_labels(self):
        # owner 2026-11-02 22:29: central and upper labels name the district share of lots within 1/4 mile
        lab = {s["id"]: s["label"] for s in self.sw["scenarios"]}
        self.assertIn("about 12% of lots within ¼ mile of transit", lab["typical"])
        # AQ-072 (owner 2026-11-03 00:17): lower and upper from the causal framework
        self.assertEqual(lab["little"], "Lower: the rezoned parcels' own gain only")
        # AQ-075 (owner 2026-11-03 11:52): upper = the average district place scaled to 15%; the 2x2 lines are what-ifs
        self.assertTrue(lab["strong"].startswith("Upper: the average district place, scaled up to 15%"))
        tot = {s["id"]: s["additional_total"] for s in self.sw["scenarios"]}
        # rail main line (2026-12-14): was 3,986.1 / 10,302.5 / 12,804.3 on rail and rapid stops with land scale 1.2350
        for k, v in (("little", 509.8), ("typical", 1317.6), ("strong", 1637.6)):
            self.assertAlmostEqual(tot[k], v, delta=0.05)

    def test_law_wording_and_qualifying(self):
        # owner Ryan, 2026-12-15 14:42 UTC: "rail, streetcar and commuter rail stations", "qualifying", "over 15%";
        # the modelled district share stays 15% and the lines do not change
        d = self.sw["district"]
        self.assertEqual(d["law"], "By-right apartment districts on over 15% of the lot acres within ¼ mile of qualifying "
                                   "rail, streetcar and commuter rail stations. The district allows up to 85 ft (7 stories) "
                                   "and has no parking minimums.")
        self.assertEqual(d["share"], 0.15)
        q = d["qualifying"]
        self.assertTrue(q.startswith("A qualifying station is a passenger stop on a rail, light rail, streetcar or "
                                     "commuter rail line listed in the federal National Transit Map."))
        self.assertLessEqual(len(re.findall(r"\.(?:\s|$)", q)), 4, "at most 4 sentences")
        for clause in ("Amtrak intercity stations do not count", "within 150 m of each other count as one station",
                       "Bus stops do not count"):
            self.assertIn(clause, q)
        self.assertNotIn("rapid-bus", d["law"] + q)
        # where the method is explained: the main estimate keeps the studied districts as they were (set 1 means)
        sh = pd.read_csv(REF / SR.SHARE_FILE).set_index("city")
        keys = [SR.SHARE_CITY.get(p, p) for p in SR.place_effects()]
        lots, acres = sh.loc[keys, "lot_share"].mean(), sh.loc[keys, "acre_share"].mean()
        self.assertEqual((round(lots * 100), round(acres * 100)), (12, 18))
        self.assertIn("The main estimate uses the studied districts as they were: on average 12% of the lots and 18% "
                      "of the lot acres within ¼ mile.", d["text"])

    def test_eau_claire_pilot_adds_nothing(self):
        p = {x["slug"]: x for x in json.loads((self.d / "pilots.json").read_text())}
        self.assertEqual(p["eau-claire"]["city_homes_near"], 0)
        self.assertTrue(all(v == 0 for v in p["eau-claire"]["city_add"].values()))
        for slug in ("milwaukee-connect-1", "madison-route-a"):
            c = p[slug]["corridor"]
            self.assertLessEqual(c["add"]["typical"], self.sw["scenarios"][1]["additional_total"])
            for pl in c["places"]:
                # option D (AQ-071): the modelled district is 15% of the place's land within 1/4 mile of qualifying stations
                self.assertAlmostEqual(pl["district_acres"], 0.15 * pl["acres"], delta=1.0, msg=pl["name"])
                self.assertEqual(pl["share_of_place"], 1.0, pl["name"])

    def test_no_parcel_ids_and_small(self):
        size = 0
        for f in self.d.iterdir():
            text = f.read_text()
            size += len(text.encode())
            self.assertNotRegex(text, r'"(parcel|parcel_id|pin|taxkey|tax_key|parcelnum|bbl)"', f.name)
            # no long digit strings other than municipality ids (muni:55...) and hashes
            for n in re.findall(r"(?<![\w:./-])\d{10,}(?![\w.])", text):
                self.fail(f"{f.name}: long number {n}")
        self.assertLess(size, 5_000_000)

    def test_tornado_matches_sensitivities(self):
        hs = json.loads((self.d / "howsure.json").read_text())
        se = pd.read_csv(REF / "tod_model_sensitivities.csv")
        ne = se[se["sizing"] == "net_effect"]
        central = ne[(ne["group"] == "main") & (ne["scenario"] == "typical")]["addition_2027_2031"].iloc[0]
        self.assertAlmostEqual(hs["tornado"]["central"], central, delta=0.1)
        rows = hs["tornado"]["rows"]
        # owner 2026-12-14 ("TOD can drop them"): the three earlier-method rows that used the team-coded zoning tables
        # (former central at 71% coverage, former little station-area model, drift rule) are gone
        # 2026-12-14 rail main line: + the labelled B row (bus rapid transit at the rail rate), so 18
        self.assertEqual(len(rows), 18)
        # AQ-075: the upper bar is the scaled average (12,714 on set 1 since 2026-12-14; was 12,521); the 2x2 readings are current what-ifs
        byid = {x["id"]: x for x in rows}
        self.assertAlmostEqual(byid["main:strong"]["extra"], 1637.6, delta=0.1)  # rail main line (was 12,804.3; before 12,714.2)
        self.assertAlmostEqual(byid["strong_range:strong_low"]["extra"], 1159.6, delta=0.1)   # rail main line (was 9,067.3)
        self.assertAlmostEqual(byid["strong_range:strong_high"]["extra"], 2187.6, delta=0.1)  # (was 17,105.1)
        for k in ("upper_2x2:strong", "upper_2x2_trend_adjusted:strong"):
            self.assertEqual(byid[k]["kind"], "current", k)
        self.assertNotIn("optiond_upper:strong", byid)
        for k in ("upper_2x2:strong", "upper_2x2_trend_adjusted:strong", "line_age_matched:typical"):
            self.assertTrue(byid[k]["label"].startswith("Check:"), k)   # opening years coded from agency pages (audit 2026-12-15)
        for k in ("former_central_average_reform:typical", "former_little_station_area:little", "drift_central:typical"):
            self.assertNotIn(k, byid)
        for row in rows:
            sens, sc = row["id"].split(":")
            src = ne[(ne["group"] == ("main" if sens == "main" else "law_addition")) & (ne["sensitivity"] == sens) & (ne["scenario"] == sc)]
            self.assertEqual(len(src), 1, row["id"])
            self.assertAlmostEqual(row["extra"], src["addition_2027_2031"].iloc[0], delta=0.1)
            self.assertAlmostEqual(row["vs_central"], row["extra"] - central, delta=0.2)
        ids = {x["id"].split(":")[0] for x in rows}
        self.assertNotIn("ramp_year5_alt", ids)   # timing only: the five-year total is unchanged
        self.assertNotIn("ramp_new_york", ids)

    def test_no_zoning_table_outputs(self):
        # owner 2026-12-14: no tool output rests on reference/tod_zoning_rules_{milwaukee,madison}.csv
        hs = json.loads((self.d / "howsure.json").read_text())
        why = json.loads((self.d / "why.json").read_text())
        areas = json.loads((self.d / "areas.json").read_text())
        self.assertNotIn("per_acre", hs)
        self.assertNotIn("madison_share", hs)
        self.assertNotIn("madison", why)
        self.assertFalse(any("eligible_acres" in m for m in areas["munis"]))
        where = next(g for g in hs["groups"] if g["id"] == "where_homes_land")
        self.assertNotIn("old_law_placement", {r["id"] for r in where["rows"]})
        man = json.loads((self.d / "manifest.json").read_text())
        for p in [x["path"] for x in man["inputs"]]:
            self.assertNotIn("tod_zoning_rules", p)
            self.assertNotIn("tod_madison_test", p)
        for f in ("build_tod_bundle.py", "run_tod_model.py"):
            src = (ROOT / "scripts" / f).read_text()
            self.assertNotIn("read_rules", src, f)
            self.assertNotIn('tod_zoning_rules_{', src, f)

    def test_in_out_card(self):
        """Why's "In and out of the model": the 11 places average 34.21 (the central's per-acre effect, study-set run of
        2026-12-11, set 1), their
        shares match the candidate table, and the edge check names the 5 balance-passing places."""
        io = json.loads((self.d / "why.json").read_text())["in_out"]
        names = [p["name"] for p in io["places"]]
        self.assertEqual(len(names), 11)
        for n in ("New York", "Philadelphia", "Austin 2009", "Charlotte 2019", "Chicago 2015", "Denver 2018", "Portland 2020",
                  "Seattle Mount Baker 2014", "Seattle Othello 2012", "Salt Lake City 2010", "Saint Paul 2011"):
            self.assertEqual(sum(x.startswith(n) for x in names), 1, n)
        mean = sum(p["effect"] for p in io["places"]) / 11
        self.assertAlmostEqual(mean, 34.21, places=2)
        self.assertAlmostEqual(mean, io["mean_effect"], places=3)
        self.assertAlmostEqual(mean, SR.headline()["effect_per_100_acres"], places=3)
        self.assertAlmostEqual(round(mean, 2), round(SR.optiond_table().loc["optiond_average", "mean_effect_per_100_acres"], 2), places=2)
        meta = json.loads((REF / "tod_line_draws_meta.json").read_text())
        real = SR.place_effects()
        self.assertEqual(sorted(round(v, 4) for v in real.values()), sorted(p["effect"] for p in io["places"]))
        edge = [p["name"] for p in io["edge"]["places"]]
        self.assertEqual(edge, ["Philadelphia", "Austin 2009", "Chicago 2015", "Denver 2018", "Saint Paul 2011"])
        self.assertIn("5 places Philadelphia; Austin 2009; Chicago 2015; Denver 2018; Saint Paul 2011", meta["methods"]["lower"])
        self.assertAlmostEqual(sum(p["effect"] for p in io["edge"]["places"]) / 5, io["edge"]["pooled"], places=1)
        self.assertAlmostEqual(io["edge"]["pooled"], meta["point_values_per100ac"]["lower"], places=1)
        out = [c["name"] for c in io["out_broad"] + io["out_other"]]
        for n in ("Los Angeles TOC 2017", "San Diego 2021", "Chicago 2022", "Bellevue BelRed 2009", "Honolulu 2017",
                  "Seattle Roosevelt 2012", "Madison", "Toronto", "Ottawa"):
            self.assertEqual(sum(x.startswith(n) for x in out), 1, n)
        for c in io["out_broad"]:
            self.assertGreaterEqual(c["share"], 0.3, c["name"])
        for c in io["out_broad"] + io["out_other"]:
            self.assertTrue(c["why"] and c["source"].startswith("docs/tod/"), c)

    def test_rebuild_is_byte_identical(self):
        before = {f.name: f.read_bytes() for f in self.d.iterdir()}
        subprocess.run([sys.executable, str(ROOT / "scripts" / "build_tod_bundle.py")], check=True, capture_output=True)
        after = {f.name: f.read_bytes() for f in self.d.iterdir()}
        self.assertEqual(before, after)
        self.assertEqual(json.loads((RUNS / "latest.json").read_text())["run_id"], self.run)


if __name__ == "__main__":
    unittest.main()


@unittest.skipUnless((RUNS / "latest.json").exists(), "TOD bundle not built")
class TestTodAuditCleanup(unittest.TestCase):
    """Audit of 2026-12-15: the 2x2 readings are How sure checks, and the duplicate Milwaukee what-if is gone."""

    def setUp(self):
        run = json.loads((RUNS / "latest.json").read_text())["run_id"]
        self.sw = json.loads((RUNS / run / "statewide.json").read_text())
        self.hs = json.loads((RUNS / run / "howsure.json").read_text())

    def test_2x2_side_lines_on_how_sure_only(self):
        where = {x["id"]: x["where"] for x in self.sw["side_lines"]}
        self.assertEqual(where, {"average": "chart", "edge": "chart", "scaled15": "chart",
                                 "new_lines_2x2": "howsure", "new_lines_trend": "howsure"})
        cl = SR.causal_table()
        sl = {x["id"]: x["value"] for x in self.sw["side_lines"]}
        self.assertAlmostEqual(sl["new_lines_2x2"], cl.loc["causal_upper_2x2", "extra_homes_2027_2031"], delta=0.1)
        self.assertAlmostEqual(sl["new_lines_trend"], cl.loc["whatif_2x2_trend_adjusted", "extra_homes_2027_2031"], delta=0.1)

    def test_no_census_as_published_duplicate(self):
        ids = [r["id"] for g in self.hs["groups"] for r in g["rows"]]
        self.assertNotIn("census_as_published", ids)
        self.assertNotIn("property", json.dumps(self.hs["trace"]))

    def test_how_sure_home_counts_read_the_causal_lines_file(self):
        # 2026-12-15: two How sure texts had stale hard-coded or old-scale counts (5,300 and 5,624)
        cl = SR.causal_table()
        n = lambda v: f"{int(float(v) + 0.5):,}".replace("-", "\u2212")  # noqa: E731
        card = next(c["text"] for c in self.hs["cannot_tell"] if c["title"] == "How much comes from the new lines themselves")
        for line in ("beside_transit_alone", "beside_line_age_m3", "causal_upper_2x2", "whatif_2x2_trend_adjusted"):
            self.assertIn(n(cl.loc[line, "extra_homes_2027_2031"]), card, line)
        ta = next(r["text"] for g in self.hs["groups"] for r in g["rows"] if r["id"] == "upper_2x2_trend_adjusted")
        t = cl.loc["whatif_2x2_trend_adjusted"]
        for c in ("extra_homes_2027_2031", "range_low", "range_high", "loo_low", "loo_high"):
            self.assertIn(n(t[c]), ta, c)
