"""Rehosted fallback copies of the TOD station-area inputs (reference/rehosted/tod_<place>/, built by
missing_middleware/tod/rehosted_fallback.py; terms in docs/tod/REHOST_TERMS_CHECK_2026-12-14.md).

For every case: the copy loads (SHA-256 verified), carries no id, address, owner or coordinate column, its folder has a
LICENSE and a credit README, and the places whose terms do not allow a rehost have no folder. Where the counted tables
are on disk, the copy matches them: same rows and homes totals, and the station model's per-lot window totals and the
big-lot check's rule log (R1-R4) are the same from either copy. No effect is computed or printed.
"""
from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from missing_middleware.tod import rehosted_fallback as RF  # noqa: E402

BANNED = re.compile(r"(^|_)(id|pin|parno|parcel|parcelnum|parcelid|key|addr|address|street|owner|name|x|y|lat|lon|"
                    r"lng|latitude|longitude|geom|geometry|coord|wkt|geoid|dist|dist_m|permitnum|stop|use|value)($|_)",
                    re.I)
HOMES = ["homes_existing", "homes_before_win", "homes_after_win"]
BUILT = [c for c in RF.CASES if RF.files(c)[0].exists()]


class Folders(unittest.TestCase):
    def test_every_case_has_a_copy(self):
        self.assertEqual(sorted(BUILT), sorted(RF.CASES))

    def test_licence_files(self):
        for d, p in RF.PLACES.items():
            f = RF.REHOSTED / d
            lic, readme = (f / "LICENSE").read_text(), (f / "README.md").read_text()
            self.assertIn("Apache-2.0", lic, d)
            if p["licence_url"]:
                self.assertIn(p["licence_url"], lic, d)
            for s in ("Apache-2.0", "2026-12-14", "## Credit", "REHOST_TERMS_CHECK_2026-12-14.md"):
                self.assertIn(s, readme, f"{d}: {s}")

    def test_not_rehosted_places_have_no_folder(self):
        names = {p.name for p in RF.REHOSTED.iterdir()}
        for bad in ("tod_newyork", "tod_nyc", "tod_philadelphia", "tod_chicago", "tod_stpaul"):
            self.assertNotIn(bad, names)
        self.assertEqual(set(RF.NOT_REHOSTED), {"New York", "Philadelphia", "Chicago", "Saint Paul"})

    def test_ugrc_disclaimer_unmodified(self):
        lic = (RF.REHOSTED / "tod_saltlake" / "LICENSE").read_text()
        self.assertIn("You agree that your sole remedy for any dissatisfaction or claims is to discontinue use of the data.",
                      " ".join(lic.split()))


@unittest.skipUnless(BUILT, "no rehosted copy built yet")
class Copies(unittest.TestCase):
    def test_loads_and_no_identifying_columns(self):
        for case in BUILT:
            L, E, T = RF.load(case, verify=True)
            self.assertEqual(list(L.columns), RF.LOT_COLS, case)
            self.assertEqual(list(L.index), list(range(len(L))), case)
            self.assertTrue(E.lot_index.isin(L.index).all(), case)
            self.assertTrue(T["fallback"], case)
            lo, ev = RF.files(case)
            for f in (lo, ev):
                cols = list(pd.read_parquet(f).columns)
                bad = [c for c in cols if c and BANNED.search(str(c))]
                self.assertEqual(bad, [], f"{f.name}: identifying column names {bad}")
                meta = json.loads(f.with_name(f.name + ".meta.json").read_text())
                self.assertEqual(meta["case"], case)
                self.assertIn("Apache-2.0", meta["apache_note"])

    def test_use_writes_dated_fetch_status(self):
        from missing_middleware import fetch_status as FS
        case = BUILT[0]
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"MM_FETCH_STATUS": str(Path(d) / "fs.csv")}):
            RF.log_used(case, "test")
            T = FS.read()
        self.assertEqual(T.status.iloc[0], "saved copy")
        self.assertEqual(T.copy_date.iloc[0], RF.COPY_DATE)

    def test_ai_helper_rows_refused_on_copy(self):
        import run_tod_station_model as M
        case = BUILT[0]
        L, E, T = RF.load(case)
        with self.assertRaises(ValueError):
            M.event_windows(case, L, "permit_est", E=E, traits=T, ai_helper_rows_not_for_counted_results=True)


ON_DISK = [c for c in BUILT if RF.counted_available(c)]


@unittest.skipUnless(ON_DISK, "counted tables not on disk")
class MatchesCounted(unittest.TestCase):
    def test_totals(self):
        for case in ON_DISK:
            L, E, _ = RF.load(case)
            lf, ef = RF.counted_files(case)
            L0, E0 = pd.read_parquet(lf, columns=RF.LOT_COLS), pd.read_parquet(ef)
            self.assertEqual(len(L), len(L0), case)
            self.assertEqual(len(E), len(E0), case)
            for c in HOMES + ["acres_land"]:
                self.assertAlmostEqual(L[c].sum(), L0[c].sum(), places=6, msg=f"{case} {c}")
            self.assertAlmostEqual(E.homes.sum(), E0.homes.sum(), places=6, msg=case)
            for k in ("group", "band", "in_reform_area"):
                a = L.groupby(k)[HOMES].sum().sort_index()
                b = L0.groupby(L0[k].astype(str) if k != "in_reform_area" else L0[k])[HOMES].sum().sort_index()
                pd.testing.assert_frame_equal(a, b, check_names=False, check_index_type=False)

    def test_event_windows_and_rule_log(self):
        import run_tod_station_model as M
        for case in ON_DISK:
            L, E, T = RF.load(case)
            la = []
            a = M.event_windows(case, L, "permit_est", E=E, traits=T, log=la)
            b, lb = RF._counted_log(case, RF.CASES[case][1], RF.CASES[case][2])
            for c in ("homes_before_win", "homes_after_win"):
                self.assertAlmostEqual(a[c].sum(), b[c].sum(), places=6, msg=f"{case} {c}")
                self.assertEqual(sorted(a[c].round(9)), sorted(b[c].round(9)), msg=f"{case} {c}")
            self.assertEqual(la, lb, case)


if __name__ == "__main__":
    unittest.main()
