"""scripts/build_state_series.py: a state that fails its checks stops the build by default (naming the state and
the check); with omit_failed_states it is left out and the omission is recorded (audit 2026-12-11)."""
import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_state_series", ROOT / "scripts" / "build_state_series.py")
bss = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bss)


def boom(*a, **k):
    raise ValueError("Maine report: statewide-survey permitted-units row not found")


def _stub_states(stack):
    p = mock.patch.object
    f = ROOT / "README.md"
    stack.enter_context(p(bss, "sha", lambda path: "test"))  # add() records each source's hash
    stack.enter_context(p(bss.wa_ofm, "counts", lambda path: {"WA_inc_exSeattle": {2025: 1}}))
    stack.enter_context(p(bss, "SS", ROOT))
    stack.enter_context(p(bss.or_dlcd, "counts", lambda d: {2020: 1}))
    stack.enter_context(p(Path, "glob", lambda self, pat: iter([f])))
    stack.enter_context(p(bss.ri_eoh, "counts", lambda pdf: {2025: 1}))
    stack.enter_context(p(bss.ri_eoh, "reporting_shares", lambda *a: {2025: 0.8}))
    stack.enter_context(p(bss.me_ut_fetch, "maine_count", boom))
    stack.enter_context(p(bss.me_ut_fetch, "compare_with_rehosted", lambda *a: {}))
    stack.enter_context(p(bss.me_ut_fetch, "utah_counts", lambda *a: {
        "counts": {2025: 1}, "extracts_match_rehosted": [],
        "shares": pd.DataFrame({"year": [2025], "share": [0.8]})}))
    stack.enter_context(p(bss.ma_eohlc, "count_2025", lambda path: {"count": 1, "towns": 1, "mid_year": 0}))
    stack.enter_context(p(bss.ma_eohlc, "reporting_share_2025", lambda *a: {"share": 0.8}))
    stack.enter_context(p(bss, "vacant_lot_share", lambda: dict(name="vacant_lot_share", value=0.049, numerator=None, denominator=18)))
    stack.enter_context(p(bss, "minneapolis_duplex_share", lambda: dict(name="minneapolis_duplex_share", value=0.151, numerator=11, denominator=73)))


class OmitFailedStatesTest(unittest.TestCase):
    def setUp(self):
        import contextlib
        self.stack = contextlib.ExitStack()
        self.tmp = Path(tempfile.mkdtemp(prefix="bss_test_"))
        self.stack.enter_context(mock.patch.object(bss, "REF", self.tmp))
        _stub_states(self.stack)

    def tearDown(self):
        self.stack.close()

    def test_default_stops_and_names_the_state_and_check(self):
        with self.assertRaises(SystemExit) as cm:
            bss.build(log=lambda *a: None)
        self.assertIn("ME", str(cm.exception))
        self.assertIn("permitted-units row not found", str(cm.exception))
        self.assertIn("--omit-failed-states", str(cm.exception))

    def test_switch_leaves_the_state_out_and_records_it(self):
        logs = []
        bss.build(log=logs.append, omit_failed_states=True)
        counts = pd.read_csv(self.tmp / "statewide_series_counts.csv")
        cov = pd.read_csv(self.tmp / "statewide_series_coverage.csv")
        om = pd.read_csv(self.tmp / "statewide_series_omitted.csv")
        self.assertNotIn("ME_statewide", set(counts.series))
        self.assertNotIn("ME_statewide", set(cov.series))
        self.assertEqual(om.state.tolist(), ["ME"])
        self.assertTrue(any("ME left out of the model" in str(m) for m in logs))
        for s in ("WA_inc_exSeattle", "UT_mih", "MA_statewide", "RI_statewide"):
            self.assertIn(s, set(counts.series))


if __name__ == "__main__":
    unittest.main()
