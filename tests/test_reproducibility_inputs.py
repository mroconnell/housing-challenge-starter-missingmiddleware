"""Reproducibility fixes of 2026-12-02 (docs/REPRODUCIBILITY_AUDIT_2026-12-02.md, fixes 1 and 4). Offline.

- The TOD hand-check corrections are committed (reference/tod_hand_check_corrections.csv), hold no evidence notes,
  links, addresses or parcel ids, and every build that applies them stops with an error when the file is missing.
- scripts/fetch_middle_inputs.py lists the middle housing raw files and checks them against the logged checksums.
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
import fetch_middle_inputs as FM  # noqa: E402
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
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "hc.csv"
            pd.DataFrame({"case": ["c", "c", "c", "other"], "lot_index": [1, 2, 3, 1],
                          "window": ["after", "before", "after", "after"],
                          "class": ["wrong count", "duplicate", "unverifiable", "duplicate"],
                          "homes_recorded": [200.0, 150.0, 120.0, 200.0],
                          "homes_corrected": [20.0, None, None, None]}).to_csv(f, index=False)
            D = pd.DataFrame({"homes_before_win": [5.0, 150.0, 0.0], "homes_after_win": [200.0, 0.0, 120.0]},
                             index=[1, 2, 3])
            with mock.patch.object(B, "HAND_CHECK", f):
                B.apply_hand_check(D, "c")
        self.assertEqual(D.loc[1, "homes_after_win"], 20.0)
        self.assertEqual(D.loc[2, "homes_before_win"], 0.0)
        self.assertEqual(D.loc[3, "homes_after_win"], 120.0)
        self.assertEqual(list(D.hand_check), ["wrong count", "duplicate", "unverifiable"])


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


if __name__ == "__main__":
    unittest.main()
