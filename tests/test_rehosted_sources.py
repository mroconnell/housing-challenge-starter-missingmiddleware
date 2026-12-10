"""Rehosted sources must be committed and match their recorded checksum."""
import hashlib
import json
import unittest
from pathlib import Path

from missing_middleware.comparison import ca_sources

REHOSTED = Path(__file__).resolve().parents[1] / "reference" / "rehosted"


class RehostedSourcesTest(unittest.TestCase):
    def test_buildinganadu_fallback_exists_and_matches_meta(self):
        path = ca_sources.COMPILATION_LOCAL_FALLBACK
        self.assertEqual(path.parent, REHOSTED)
        self.assertTrue(path.exists(), f"rehosted fallback missing: {path}")
        meta = json.loads(path.with_suffix(".meta.json").read_text())
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), meta["sha256"])


if __name__ == "__main__":
    unittest.main()
