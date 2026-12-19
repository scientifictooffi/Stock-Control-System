"""M9 get_movements - white-box: branch coverage.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m9_fixtures import DRILL, SAW, history, make_store
from stock_control.movements.history import get_movements


class TestGetMovementsBranchCoverage(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    def test_branch_d1_true(self):
        with self.assertRaises(ValueError):
            get_movements(self.store, warehouse="SOUTH")

    # Reject branch D2 true
    def test_branch_d2_true(self):
        with self.assertRaises(ValueError):
            get_movements(self.store, movement_type=3)

    # Reject branch D3 D4 true bad dates
    def test_branch_d3_d4_true_bad_dates(self):
        with self.assertRaises(ValueError):
            get_movements(self.store, start_date="soon")
        with self.assertRaises(ValueError):
            get_movements(self.store, end_date="later")

    # Reject branch D5 true
    def test_branch_d5_true(self):
        with self.assertRaises(ValueError):
            get_movements(self.store, start_date="2026-12-02",
                          end_date="2026-12-01")

    def test_branch_l1_skip_d12_true(self):
        self.store.movements = []
        with self.assertRaises(LookupError):
            get_movements(self.store)

    def test_branch_all_filters_false(self):
        self.assertEqual(len(history(self.store)), 7)

    # Branch D6 true
    def test_branch_d6_true(self):
        self.assertEqual(history(self.store, sku=SAW), ["MV0006", "MV0003"])

    def test_branch_d7_true(self):
        self.assertNotIn("MV0001", history(self.store, warehouse="NORTH"))

    # Branch D8 true
    def test_branch_d8_true(self):
        self.assertEqual(history(self.store, movement_type="adjust"),
                         ["MV0005"])

    # Branch D9 D10 D11 true and false
    def test_branch_d9_d10_d11_true_and_false(self):
        self.assertEqual(history(self.store, sku=DRILL,
                                 start_date="2026-12-02",
                                 end_date="2026-12-06"),
                         ["MV0004", "MV0002"])


if __name__ == "__main__":
    unittest.main()
