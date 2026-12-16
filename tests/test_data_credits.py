"""The Data credits page data (owner 2026-12-10): reference/data_credits.csv covers every outside dataset in
docs/DATA_PROVENANCE.md once, the uses are the agreed groups (model, sensitivity, development, dropped, read), licences that ask for credit carry a credit line,
and ui/public/credits.json is current."""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_credits as B  # noqa: E402


class TestDataCredits(unittest.TestCase):
    def test_csv_passes_checks_and_json_is_current(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "build_credits.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_every_provenance_dataset_is_credited_once(self):
        rows = [r for r in B.load() if not r["key"].startswith("extra:")]
        prov = B.provenance_rows()
        self.assertGreater(len(prov), 100)
        for p in prov:
            self.assertEqual(sum(p["dataset"].startswith(r["key"]) for r in rows), 1, p["dataset"][:60])

    def test_cc_by_sources_named_by_the_audit_have_credit_lines(self):
        d = json.loads((ROOT / "ui" / "public" / "credits.json").read_text(encoding="utf-8"))
        lines = " ".join(d["credit_lines"])
        for s in ("City of Milwaukee", "National Transit Map", "Denver", "Utah Geospatial Resource Center", "Toronto", "Ottawa", "MCTS",
                  "City of Madison, WI, Metro Transit", "CC BY-NC-SA 4.0", "BuildinganADU.com"):
            self.assertIn(s, lines)
        self.assertEqual(set(d["counts"]), set(B.USES))
        self.assertEqual(sum(d["counts"].values()), len(d["items"]))

    def test_hand_read_or_retired_sources_are_not_in_the_model_group(self):
        rows = B.load()
        # the cost survey figures were typed from hand-downloaded PDFs; no TOD script reads them now
        self.assertEqual(use(rows, "TOD model inputs: multifamily cap rate"), "dropped")
        # parking is off the tool, so parking-only sources are development only
        for r in rows:
            if r["reforms"] == "parking":
                self.assertEqual(r["use"], "development", r["key"])


def use(rows, start):
    hits = [r["use"] for r in rows if r["key"].startswith(start)]
    assert len(hits) == 1, (start, len(hits))
    return hits[0]


def src(path):
    return (ROOT / path).read_text(encoding="utf-8")


class TestUsesMatchTheCode(unittest.TestCase):
    """Each status the 2026-12-15 refresh changed, checked against the code that builds the bundles (audit of
    2026-12-15, PR 35 row)."""

    @classmethod
    def setUpClass(cls):
        cls.rows = B.load()

    def test_unfinished_tabs_are_greyed(self):
        # checks shown only on Why or Pilots do not count as shown numbers: both stay unfinished and out of the tab row
        # (owner, 2026-12-16); the ADU Brief is finished and repeats only numbers shown on Summary and How sure
        f = src("ui/src/finished.ts")
        adu = f[f.index("adu: ["):f.index("middle: [")]
        for tab in ('"/why"', '"/pilot"'):
            self.assertNotIn(tab, adu)
            self.assertIn(tab, f[f.index("HIDDEN_TABS"):])
        self.assertIn('"/brief"', adu)

    def test_adu_main_fit_uses_no_wisconsin_permits_but_the_side_case_does(self):
        sens = src("reference/adu_model_sensitivities.csv")
        self.assertIn("the 7 law states only, no Wisconsin permit data or code", sens)
        self.assertIn("minus today's ADUs: Wisconsin permit data and coded rules", sens)
        base = src("scripts/build_wi_baseline.py")
        for raw in ("milwaukee_permits", "milwaukee_mprop", "fitchburg_permits"):
            self.assertIn(raw, base)
        meas = src("reference/wi_measured_permits_2022_2025.csv")
        for place in ("Madison", "Milwaukee", "Sun Prairie", "Fitchburg", "Howard", "Verona", "Waunakee", "Kaukauna",
                      "Watertown", "Neenah", "Green Bay"):
            self.assertIn(place + " ", meas)
        for k in ("Building permit Construction Summary report", "All Submitted Permits Report", "Green Bay",
                  "Howard", "Kaukauna \"Building", "Neenah", "Verona", "Watertown", "Waunakee", "Fitchburg"):
            self.assertEqual(use(self.rows, k), "sensitivity", k)
        self.assertNotIn("De Pere", meas)
        self.assertEqual(use(self.rows, "De Pere"), "dropped")
        self.assertNotIn("Pleasant Prairie", meas)
        self.assertEqual(use(self.rows, "Issued permits detail report"), "dropped")

    def test_adu_city_series_feed_side_cases_and_the_forest_view(self):
        sens = src("reference/adu_model_sensitivities.csv")
        self.assertIn("states and cities: the 5 city series back in the fit", sens)
        self.assertIn("vacant-lot share removed", sens)
        panel = src("scripts/build_adu_predictive_panel.py")
        for city in ("seattle", "portland", "austin", "denver", "minneapolis"):
            self.assertIn(f'"{city}"', panel)
        self.assertIn("where_forest.json", src("ui/src/data.ts"))
        for k in ("Seattle building permits", "Seattle OPCD", "Portland BDS", "Austin issued construction permits",
                  "Denver residential", "Minneapolis CCS"):
            self.assertEqual(use(self.rows, k), "sensitivity", k)

    def test_vermont_is_out_of_the_fit(self):
        self.assertIn('EXCLUDED_SERIES = {"VT_chittenden"', src("missing_middleware/comparison/pooled_regression.py"))
        self.assertEqual(use(self.rows, "Vermont: Chittenden"), "dropped")

    def test_tod_lot_method_reads_milwaukee_mprop(self):
        self.assertIn('RAW / "milwaukee_mprop" / "mprop.csv"', src("scripts/build_tod_station_wisconsin.py"))
        self.assertIn("milwaukee_lots", src("scripts/build_tod_statewide_land_scale.py"))
        self.assertEqual(use(self.rows, "Milwaukee building permits and Master Property file"), "model")

    def test_tod_bus_schedules_feed_only_the_brt_case(self):
        # Madison's feed is read only by the BRT tier report, whose output the bundle shows as a labelled case
        readers = [p.name for p in (ROOT / "scripts").glob("*.py") if "50005_madison" in p.read_text(encoding="utf-8")]
        self.assertEqual(sorted(readers), ["fetch_tod_transit.py", "report_tod_brt_tiers.py"])
        inputs = [x["path"] for x in json.loads(src(self._tod_manifest()))["inputs"]]
        self.assertIn("reference/tod_sensitivity_brt_at_rail_rate.csv", inputs)
        for k in ("Madison Metro Transit GTFS", "Milwaukee County Transit System GTFS", "Wisconsin transit agencies' official GTFS"):
            self.assertEqual(use(self.rows, k), "sensitivity", k)

    def test_tod_stop_layer_sources(self):
        stops = src("scripts/build_tod_stops.py")
        self.assertIn("wi_location_stops.json", stops)
        self.assertEqual(use(self.rows, "National Transit Map stops, agencies and route shapes located in Wisconsin"), "model")
        # the NTD rapid-bus rows are fetched, but no script outside the fetch reads them
        readers = [p.name for p in (ROOT / "scripts").glob("*.py") if "rb_segments_2025" in p.read_text(encoding="utf-8")]
        self.assertEqual(readers, ["fetch_tod_transit.py"])
        self.assertEqual(use(self.rows, "National Transit Database 2025"), "development")

    def test_tod_zoning_layers_feed_no_shown_number(self):
        self.assertNotIn("milwaukee_zoning", src("scripts/build_tod_bundle.py"))
        for k in ("City of Milwaukee zoning districts", "City of Madison zoning districts"):
            self.assertEqual(use(self.rows, k), "development", k)

    @staticmethod
    def _tod_manifest():
        run = json.loads(src("ui/public/scenarios/tod/runs/latest.json"))["run_id"]
        return f"ui/public/scenarios/tod/runs/{run}/manifest.json"


if __name__ == "__main__":
    unittest.main()
