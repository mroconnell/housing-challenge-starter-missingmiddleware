"""The Data credits page data (owner 2026-12-10): reference/data_credits.csv covers every outside dataset in
docs/DATA_PROVENANCE.md once, the uses are the three agreed groups, licences that ask for credit carry a credit line,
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
        for s in ("City of Milwaukee", "National Transit Map", "Denver", "Utah Geospatial Resource Center", "Toronto", "Ottawa", "MCTS"):
            self.assertIn(s, lines)
        self.assertEqual(set(d["counts"]), {"model", "development", "read"})
        self.assertEqual(sum(d["counts"].values()), len(d["items"]))

    def test_hand_read_or_retired_sources_are_not_in_the_model_group(self):
        rows = B.load()
        use = lambda start: next(r["use"] for r in rows if r["key"].startswith(start))  # noqa: E731
        # station opening years (hand-read agency facts and Wikidata) feed How sure checks only (owner 2026-12-10)
        self.assertEqual(use("TOD stop traits: Wikidata"), "development")
        # the cost survey figures were typed from hand-downloaded PDFs (development only)
        self.assertEqual(use("TOD model inputs: multifamily cap rate"), "development")
        # parking is off the tool, so parking-only sources are development only
        for r in rows:
            if r["reforms"] == "parking":
                self.assertNotEqual(r["use"], "model", r["key"])


if __name__ == "__main__":
    unittest.main()
