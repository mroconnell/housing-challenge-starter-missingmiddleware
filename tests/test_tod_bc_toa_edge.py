"""Tiny checks for the BC TOA edge helpers (distance to a lot, edge sides, unit reader). Standard library only."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import run_tod_bc_toa_edge as m  # noqa: E402

# A 10 m x 10 m square lot from (0, 0) to (10, 10), metres.
SQUARE = [[[(0, 0), (10, 0), (10, 10), (0, 10), (0, 0)]]]


class TestDistance(unittest.TestCase):
    def test_inside_is_zero(self):
        self.assertEqual(m.dist_point_poly(5, 5, SQUARE), 0.0)

    def test_nearest_edge_and_corner(self):
        self.assertAlmostEqual(m.dist_point_poly(13, 5, SQUARE), 3.0)
        self.assertAlmostEqual(m.dist_point_poly(13, 14, SQUARE), 5.0)

    def test_area_acres(self):
        self.assertAlmostEqual(m.ring_area(SQUARE[0][0]), 100.0)


class TestEdgeSide(unittest.TestCase):
    def test_sides(self):
        self.assertEqual(m.edge_side(800.0, 800, 75), "in")  # parcel touching 800 m counts as inside
        self.assertEqual(m.edge_side(726.0, 800, 75), "in")
        self.assertEqual(m.edge_side(800.5, 800, 75), "out")
        self.assertEqual(m.edge_side(875.0, 800, 75), "out")
        self.assertIsNone(m.edge_side(880.0, 800, 75))
        self.assertIsNone(m.edge_side(790.0, 800, 75, donut=25))


class TestUnits(unittest.TestCase):
    def test_reader(self):
        self.assertEqual(m.read_units("for a total of 6 dwelling units, with one parking space", []), (6, "total"))
        self.assertEqual(m.read_units("2 A/C units proposed", ["Duplex"]), (2, "category"))
        self.assertEqual(m.read_units("120 rental units and 2 CRU units", []), (120, "count"))
        self.assertEqual(m.read_units("new building", ["Multiple Dwelling"]), (0, "unread"))
        self.assertEqual(m.read_units("1020 nootka st - dwelling unit", ["Dwelling Unit"]), (1, "category"))
        self.assertEqual(m.read_units("hpo: 360 dream homes ltd", ["Duplex"]), (2, "category"))
        self.assertEqual(m.read_units("27 sleeping units", ["SNRF"]), (0, "unread"))

    def test_combine(self):
        self.assertEqual(m.combine([(42, "count", False), (42, "count", False)]), 42)
        self.assertEqual(m.combine([(9, "total", True), (2, "category", False)]), 9)
        self.assertEqual(m.combine([(1, "total", True), (2, "category", False)]), 2)


if __name__ == "__main__":
    unittest.main()
