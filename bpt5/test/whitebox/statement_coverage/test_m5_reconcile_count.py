"""M5 reconcile_count - white-box: statement coverage.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m5_fixtures import (
    PIPE, TAP, TODAY, UNKNOWN_SKU, VALVE, make_store, statuses)
from stock_control.movements.stocktake import reconcile_count


class TestReconcileCountStatementCoverage(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    # Statement raise unknown warehouse
    def test_statement_raise_unknown_warehouse(self):
        with self.assertRaises(ValueError):
            reconcile_count(self.store, {PIPE: 1}, "EAST", TODAY)

    def test_statement_raise_not_a_map(self):
        with self.assertRaises(ValueError):
            reconcile_count(self.store, None, "MAIN", TODAY)

    # Statement raise unknown product
    def test_statement_raise_unknown_product(self):
        with self.assertRaises(KeyError):
            reconcile_count(self.store, {UNKNOWN_SKU: 1}, "MAIN", TODAY)

    def test_statement_raise_bad_quantity(self):
        with self.assertRaises(ValueError):
            reconcile_count(self.store, {PIPE: -5}, "MAIN", TODAY)

    # Statements full report
    def test_statements_full_report(self):
        result = reconcile_count(self.store, {PIPE: 100, TAP: 40}, "MAIN",
                                 TODAY)
        self.assertEqual(statuses(result),
                         {PIPE: "accepted", TAP: "recount"})
        self.assertEqual(result["recount"], [TAP])
        self.assertEqual(result["not_counted"], [VALVE])
        self.assertEqual((result["warehouse"], result["date"]),
                         ("MAIN", TODAY))


if __name__ == "__main__":
    unittest.main()
