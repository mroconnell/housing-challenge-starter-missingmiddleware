"""Reproducibility fixes of 2026-12-02 (docs/REPRODUCIBILITY_AUDIT_2026-12-02.md, fixes 1 and 4). Offline.

- The TOD hand-check corrections are committed (reference/tod_hand_check_corrections.csv), hold no evidence notes,
  links, addresses or parcel ids, and every build that applies them stops with an error when the file is missing.
- scripts/fetch_middle_inputs.py lists the middle housing raw files and checks them against the logged checksums.
Rules check of 2026-12-04 (audit/tod_contest_rules_check_2026-12-04.md):
- the public hand-check evidence has one row per correction and publishes notes only for rule rows (no addresses);
- the committed Wikidata snapshot is what the stop traits read; the case-document fetch rejects saved error pages;
- the Metra and TheBus (Honolulu) GTFS feeds are not read.
"""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import build_tod_station_lot_table as B  # noqa: E402
import build_tod_hand_check_rules as HR  # noqa: E402
import build_tod_stop_table as ST  # noqa: E402
import fetch_middle_inputs as FM  # noqa: E402
import fetch_tod_case_documents as CD  # noqa: E402
import fetch_tod_wikidata as WD  # noqa: E402
import run_tod_causal_predict as P  # noqa: E402

COLS = ["case", "lot_index", "window", "class", "homes_recorded", "homes_corrected"]


class TestHandCheckReference(unittest.TestCase):
    def test_committed_table_shape(self):
        h = pd.read_csv(ROOT / "reference" / "tod_hand_check_corrections.csv")
        self.assertEqual(list(h.columns), COLS)   # no evidence notes, links, addresses or parcel ids
        self.assertGreater(len(h), 5000)
        self.assertFalse(h.duplicated(["case", "lot_index", "window"]).any())
        self.assertTrue(set(h["class"]) <= {"wrong count", "duplicate", "plausible", "confirmed", "unverifiable"})
        self.assertTrue(set(h["window"]) <= {"before", "after"})
        self.assertTrue(pd.api.types.is_integer_dtype(h.lot_index))

    def test_builds_stop_when_missing(self):
        gone = Path(tempfile.gettempdir()) / "no_such_hand_check.csv"
        with mock.patch.object(B, "HAND_CHECK", gone):
            with self.assertRaises(FileNotFoundError):
                B.load_hand_check()
            D = pd.DataFrame({"homes_before_win": [1.0], "homes_after_win": [1.0]}, index=[0])
            with self.assertRaises(FileNotFoundError):
                B.apply_hand_check(D, "x")
        with mock.patch.object(P, "HAND_CHECK", gone), \
                mock.patch.object(P, "cfg", lambda case: {"before": (2001, 2006), "after": (2008, 2012)}), \
                mock.patch.object(P, "event_years", lambda case, src=None: pd.DataFrame({"lot_index": [0], "homes": [1.0], "yr": [2002]})):
            with self.assertRaises(FileNotFoundError):
                P.placebo_windows("x", pd.DataFrame({"homes_before_win": [1.0], "homes_after_win": [1.0]}, index=[0]))

    def test_apply_hand_check_rules(self):
        """Counted builds apply only scripted rule rows (New York / Philadelphia); the AI-helper rows of other places
        apply only behind the not-for-counted flag."""
        def frame():
            return pd.DataFrame({"homes_before_win": [5.0, 150.0, 0.0], "homes_after_win": [200.0, 0.0, 120.0]},
                                index=[1, 2, 3])
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "hc.csv"
            rows = {"lot_index": [1, 2, 3, 1], "window": ["after", "before", "after", "after"],
                    "class": ["wrong count", "duplicate", "unverifiable", "duplicate"],
                    "homes_recorded": [200.0, 150.0, 120.0, 200.0], "homes_corrected": [20.0, None, None, None]}
            for case, legacy, applied in (("nyc_c", None, True), ("c", None, False), ("c", True, True)):
                pd.DataFrame({"case": [case, case, case, "other"], **rows}).to_csv(f, index=False)
                D = frame()
                with mock.patch.object(B, "HAND_CHECK", f):
                    B.apply_hand_check(D, case, ai_helper_rows_not_for_counted_results=legacy)
                if applied:
                    self.assertEqual(D.loc[1, "homes_after_win"], 20.0)
                    self.assertEqual(D.loc[2, "homes_before_win"], 0.0)
                    self.assertEqual(D.loc[3, "homes_after_win"], 120.0)
                    self.assertEqual(list(D.hand_check), ["wrong count", "duplicate", "unverifiable"])
                else:
                    pd.testing.assert_frame_equal(D.drop(columns="hand_check"), frame())
                    self.assertEqual(list(D.hand_check), ["", "", ""])


class TestFetchMiddleInputs(unittest.TestCase):
    def test_targets(self):
        t = FM.bps_targets()
        self.assertEqual(len(t), 4 * 14)
        self.assertTrue(all(u.startswith("https://www2.census.gov/econ/bps/Place/") for _, u in t))
        self.assertEqual(FM.adjacency_targets()[0][0].name, "county_adjacency2023.txt")

    def test_verify(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "a.txt"
            f.write_bytes(b"abc")
            t = [(f, "https://example.invalid/a.txt"), (Path(d) / "b.txt", "https://example.invalid/b.txt")]
            (Path(d) / "_downloads.json").write_text(json.dumps({"a.txt": {"sha256": hashlib.sha256(b"abc").hexdigest()}}))
            self.assertEqual(len(FM.verify(t)), 1)          # b.txt missing
            f.write_bytes(b"abd")
            self.assertEqual(len(FM.verify(t)), 2)          # and a.txt changed


class TestRulesCheckFixes(unittest.TestCase):
    def test_hand_check_evidence(self):
        c = pd.read_csv(ROOT / "reference" / "tod_hand_check_corrections.csv")
        e = pd.read_csv(ROOT / "reference" / "tod_hand_check_evidence.csv", keep_default_na=False)
        self.assertEqual(list(e.columns), ["case", "lot_index", "window", "class", "evidence_kind", "note", "source_sites"])
        self.assertTrue(c[["case", "lot_index", "window", "class"]].equals(e[["case", "lot_index", "window", "class"]]))
        self.assertTrue(e.note[e.note != ""].str.startswith("rule ").all())        # hand-entered notes stay local
        self.assertFalse(e.evidence_kind.eq("").any())
        self.assertFalse(e.source_sites.str.contains("/|openstreetmap").any())     # domains only

    def test_evidence_table_rules(self):
        H = pd.DataFrame({"case": ["a", "b"], "lot_index": [1, 2], "window": ["after", "before"],
                          "class": ["wrong count", "confirmed"],
                          "evidence_short": ["rule nyc_hotel: class H3, 0 residential units", "120 units at 12 Main St; city permit 2015"],
                          "source_url": ["https://www.nyc.gov/x", "https://urbanize.la/post/12-main-st ; https://www.openstreetmap.org/way/1"]})
        e = HR.evidence_table(H)
        self.assertEqual(list(e.evidence_kind), ["rule nyc_hotel", "permit records"])
        self.assertEqual(list(e.note), ["rule nyc_hotel: class H3, 0 residential units", ""])
        self.assertEqual(list(e.source_sites), ["nyc.gov", "urbanize.la"])

    def test_wikidata_snapshot(self):
        with tempfile.TemporaryDirectory() as d:
            b = {"item": {"value": "http://www.wikidata.org/entity/Q1"}, "itemLabel": {"value": "A St"},
                 "coord": {"value": "Point(-87.6 41.8)"}, "open": {"value": "1900-01-01T00:00:00Z"}, "instLabel": {"value": "metro station"}}
            (Path(d) / "wd_x.json").write_text(json.dumps({"results": {"bindings": [b, b, {"item": {"value": "x/Q2"}}]}}))
            D = WD.extract(Path(d))
        self.assertEqual(len(D), 1)                                   # duplicate dropped, no-coordinate row skipped
        self.assertEqual((D.qid[0], D.open[0], D.lon[0]), ("Q1", "1900", "-87.6"))
        snap = pd.read_csv(WD.SNAPSHOT, dtype=str, keep_default_na=False)
        self.assertEqual(list(snap.columns), WD.COLS)
        self.assertGreater(snap.qid.nunique(), 2000)

    def test_case_documents(self):
        self.assertTrue(CD.looks_right(Path("a.pdf"), b"%PDF-1.7"))
        self.assertFalse(CD.looks_right(Path("a.pdf"), b"<!DOCTYPE html>"))  # a saved error page
        self.assertFalse(CD.looks_right(Path("a.geojson"), b'{"features": []}'))
        a = {"features": [{"type": "Feature", "geometry": None, "properties": {"p": 1}}]}
        self.assertTrue(CD.same_features(a, {"type": "FeatureCollection", "crs": {}, **a}))

    def test_no_metra_or_thebus_feeds(self):
        names = [str(f[0].name) for feeds in ST.FEEDS.values() for f in feeds]
        self.assertFalse(any("metra" in n or "thebus" in n for n in names))
        self.assertNotIn("Honolulu", ST.FEEDS)


if __name__ == "__main__":
    unittest.main()
