"""The published TOD reform-dates table (reference/tod_reform_dates.csv) matches the years the code uses."""
import ast
import csv
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _literal(path: Path, name: str):
    tree = ast.parse(path.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise KeyError(name)


class ReformDates(unittest.TestCase):
    def setUp(self):
        with open(ROOT / "reference" / "tod_reform_dates.csv", newline="") as f:
            self.rows = {r["case"]: r for r in csv.DictReader(f)}

    def year(self, case):
        return int(self.rows[case]["model_year"])

    def test_every_row_cites_a_primary_source(self):
        self.assertEqual(len(self.rows), 11)
        for r in self.rows.values():
            self.assertTrue(r["primary_source"].strip(), r["case"])
            self.assertTrue(r["primary_source_url"].startswith("https://"), r["case"])
            self.assertTrue(r["date_type"].strip(), r["case"])

    def test_typed_years_match(self):
        tod = ROOT / "missing_middleware" / "tod"
        for case, mod in (("chicago_2015", "case_chicago"), ("charlotte_2019", "case_charlotte"), ("stpaul_2011", "case_stpaul")):
            self.assertEqual(_literal(tod / f"{mod}.py", "EFFECTIVE_YEAR"), self.year(case), case)
        sea = _literal(tod / "case_seattle.py", "CASES")
        self.assertEqual(sea["seattle_nbh_othello_2012"]["year"], self.year("seattle_othello_2012"))
        self.assertEqual(sea["seattle_mount_baker_2014"]["year"], self.year("seattle_mount_baker_2014"))
        west = _literal(ROOT / "scripts" / "station_cases" / "cluster_west.py", "CASES")
        for case, w in west.items():
            y = self.year(case)
            self.assertEqual(w["before"][1] + 1, y, case)
            self.assertEqual(w["after"][0] - 1, y, case)

    def test_dates_fall_in_model_year(self):
        for r in self.rows.values():
            if re.fullmatch(r"\d{4}", r["model_year"]):
                self.assertTrue(r["date_in_model"].startswith(r["model_year"]), r["case"])


if __name__ == "__main__":
    unittest.main()
