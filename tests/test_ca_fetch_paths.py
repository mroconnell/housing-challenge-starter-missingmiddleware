"""The California build fetches only paths that the hosts' robots.txt allow (owner 2026-12-11: direct download)."""
import re
import unittest
from pathlib import Path

from missing_middleware.comparison import ca_sources as S

ROOT = Path(__file__).resolve().parents[1]
DISALLOWED = re.compile(r"data\.ca\.gov/(api|datastore)/")


class CaFetchPathsTest(unittest.TestCase):
    def test_sources_use_direct_downloads(self):
        for sid, src in S.SOURCES.items():
            for name, url in src.files:
                with self.subTest(source=sid, file=name):
                    self.assertIsNone(DISALLOWED.search(url), url)

    def test_build_does_not_call_the_api(self):
        text = (ROOT / "scripts" / "build_ca_comparison_data.py").read_text()
        self.assertNotIn("fetch_api_queries", text)
        self.assertNotIn("read_api_records", text)
        self.assertNotIn("datastore_search", (ROOT / "missing_middleware" / "comparison" / "ca_sources.py").read_text())


if __name__ == "__main__":
    unittest.main()
