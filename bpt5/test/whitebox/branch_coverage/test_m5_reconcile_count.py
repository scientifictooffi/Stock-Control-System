"""M5 reconcile_count - white-box: branch coverage.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m5_fixtures import (
    BOX, PIPE, TAP, TODAY, UNKNOWN_SKU, VALVE, make_store, statuses)
from stock_control.models import Warehouse
from stock_control.movements.stocktake import reconcile_count
from stock_control.store import Store


class TestReconcileCountBranchCoverage(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    def count(self, counted, warehouse="MAIN"):
        return reconcile_count(self.store, counted, warehouse, TODAY)

    def test_branch_d1_true(self):
        with self.assertRaises(ValueError):
            self.count({}, "SOUTH")

    def test_branch_d2_true(self):
        with self.assertRaises(ValueError):
            self.count("PIP-0001=100")

    # Reject branch l1 enter D3 true
    def test_branch_l1_enter_d3_true(self):
        with self.assertRaises(KeyError):
            self.count({UNKNOWN_SKU: 0})

    # Reject branch D3 false D4 true
    def test_branch_d3_false_d4_true(self):
        with self.assertRaises(ValueError):
            self.count({PIPE: 1.0})

    # Branch l1 l2 skip l3 enter D6 true
    def test_branch_l1_l2_skip_l3_enter_d6_true(self):
        self.assertEqual(self.count({})["not_counted"], [PIPE, TAP, VALVE])

    # Branch l3 skip
    def test_branch_l3_skip(self):
        store = Store()
        store.warehouses["MAIN"] = Warehouse("MAIN", "Main")
        result = reconcile_count(store, {}, "MAIN", TODAY)
        self.assertEqual((result["lines"], result["not_counted"]), ([], []))

    def test_branch_d4_false_d5_true_and_false_d6_false(self):
        result = self.count({PIPE: 100, TAP: 45, VALVE: 0, BOX: 0})
        self.assertEqual(statuses(result),
                         {BOX: "accepted", PIPE: "accepted",
                          TAP: "recount", VALVE: "accepted"})
        self.assertEqual(result["not_counted"], [])


if __name__ == "__main__":
    unittest.main()
