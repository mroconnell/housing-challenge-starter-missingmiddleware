"""The two TOD diagnostics of docs/tod/METHOD_DETAILS_2026-12-14.md are rebuilt by scripts in the repo:
scripts/report_tod_census_permit_check.py (section 1) and scripts/report_tod_acres_fill.py (section 3).

Always: the committed CSVs have the scripts' columns and row counts and no id-like column. Where the raw data or the
counted lot tables are on disk (not in CI), the scripts rebuild the committed rows (float round-off only).
"""
from __future__ import annotations

import io
import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import report_tod_acres_fill as AF  # noqa: E402
import report_tod_census_permit_check as CP  # noqa: E402
from missing_middleware.paths import RAW  # noqa: E402

ACRES_COLS = ["set", "place", "group", "cases", "lots", "lots_stacked_split", "lots_census_filled", "lots_no_land",
              "lot_acres_counted", "acres_census_filled", "acres_raw_recorded", "share_acres_filled", "acres_source",
              "distinct_lot_points", "distinct_lot_acres", "note"]
NUM_CP = ["source_homes", "bps_units", "ratio"]


def _counted_tables_on_disk() -> bool:
    try:
        return all((d / f"lots_{c}.parquet").exists() for c, d in AF.sources().items()) and len(AF.sources()) >= 100
    except Exception:  # noqa: BLE001 - no counted folder (CI)
        return False


BPS_ON_DISK = (RAW / "tod_control_cities" / "bps" / "mw2010a.txt").exists()


def assert_frames_close(tc: unittest.TestCase, a: pd.DataFrame, b: pd.DataFrame, num: list[str], tol: float = 1e-6):
    tc.assertEqual(list(a.columns), list(b.columns))
    tc.assertEqual(len(a), len(b))
    a, b = a.reset_index(drop=True), b.reset_index(drop=True)
    for c in a.columns:
        if c in num:
            x, y = pd.to_numeric(a[c]), pd.to_numeric(b[c])
            ok = ((x - y).abs() <= tol * (1 + y.abs())) | (x.isna() & y.isna())
            tc.assertTrue(ok.all(), (c, a.loc[~ok, c].tolist()[:5], b.loc[~ok, c].tolist()[:5]))
        else:
            tc.assertEqual(a[c].fillna("").astype(str).tolist(), b[c].fillna("").astype(str).tolist(), c)


class CommittedFiles(unittest.TestCase):
    def test_census_permit_check_shape(self):
        d = pd.read_csv(CP.OUT_FILE)
        self.assertEqual(list(d.columns), CP.COLS)
        self.assertEqual(len(d), 242)
        self.assertEqual(set(d.kind), {CP.KIND})

    def test_acres_fill_shape(self):
        d = pd.read_csv(AF.OUT_FILE)
        self.assertEqual(list(d.columns), ACRES_COLS)
        self.assertEqual(len(d), 28)
        self.assertEqual(set(d.place[d.distinct_lot_points.notna()]), set(AF.DISTINCT_PLACES))

    def test_no_id_columns(self):
        for f in (CP.OUT_FILE, AF.OUT_FILE):
            cols = {c.lower() for c in pd.read_csv(f, nrows=0).columns}
            self.assertFalse(cols & {"pin", "pin10", "bbl", "parcel_id", "address", "owner", "x", "y", "lat", "lon"}, f)


@unittest.skipUnless(BPS_ON_DISK, "Census BPS raw files not on disk")
class CensusPermitRebuild(unittest.TestCase):
    def test_north_and_sf_rows(self):
        """The quick parts (Seattle, Saint Paul, Charlotte, San Francisco); the full run adds Chicago, the west cluster
        and New York / Philadelphia (about 10 minutes)."""
        new = CP.build(("north", "sf"))
        old = pd.read_csv(CP.OUT_FILE)
        old = old[old.case.isin(set(new.case))]
        assert_frames_close(self, new, old, NUM_CP, tol=1e-9)


@unittest.skipUnless(_counted_tables_on_disk(), "counted TOD lot tables not on disk")
class AcresFillRebuild(unittest.TestCase):
    def test_rebuilds_committed_file(self):
        new = AF.build(listing_order=True)
        old = pd.read_csv(AF.OUT_FILE)
        new = pd.read_csv(io.StringIO(new.to_csv(index=False)))   # same dtypes as the file
        num = [c for c in ACRES_COLS if c not in ("set", "place", "group", "acres_source", "note")]
        assert_frames_close(self, new, old, num)

    def test_name_order_differs_only_in_new_york_comparison_distinct_acres(self):
        a, b = AF.build(), AF.build(listing_order=True)
        diff = (a.distinct_lot_acres.fillna(-1) != b.distinct_lot_acres.fillna(-1))
        self.assertLessEqual(set(zip(a.place[diff], a.group[diff])), {("New York", "comparison")})
        self.assertLess((a.distinct_lot_acres - b.distinct_lot_acres).abs().max(), 5.0)


if __name__ == "__main__":
    unittest.main()
