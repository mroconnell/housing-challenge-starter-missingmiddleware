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

    def test_every_rehosted_file_matches_its_meta(self):
        metas = sorted(REHOSTED.glob("*/*.meta.json"))
        self.assertGreaterEqual(len(metas), 1)  # Massachusetts only since 2026-12-11 (Maine and Utah: checksums only)
        for meta_path in metas:
            data = meta_path.with_name(meta_path.name[: -len(".meta.json")])
            with self.subTest(file=data.name):
                self.assertTrue(data.exists(), f"rehosted file missing: {data}")
                meta = json.loads(meta_path.read_text())
                self.assertEqual(hashlib.sha256(data.read_bytes()).hexdigest(), meta["sha256"])
                # a copy of a source file names its URL; a derived, de-identified table (TOD fallbacks, PR 39) names the
                # file it was built from and the source's terms instead
                self.assertTrue(meta.get("source_url") or (meta.get("derived_from") and meta.get("licence_url")))


if __name__ == "__main__":
    unittest.main()
