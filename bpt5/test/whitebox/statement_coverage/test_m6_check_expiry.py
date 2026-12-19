"""M6 check_expiry - white-box: statement coverage.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m6_fixtures import MILK, TODAY, ids, make_store
from stock_control.movements.batches import check_expiry


class TestCheckExpiryStatementCoverage(unittest.TestCase):

    def test_statement_raise_bad_days(self):
        with self.assertRaises(ValueError):
            check_expiry(make_store(), TODAY, 0)

    # Statements full report
    def test_statements_full_report(self):
        store = make_store()
        result = check_expiry(store, TODAY, 7)
        self.assertEqual(ids(result["expiring"]), ["B2", "B3"])
        self.assertEqual(ids(result["expired"]), ["B1"])
        self.assertEqual(store.products[MILK].stock_by_warehouse["MAIN"], 20)
        self.assertEqual((result["today"], result["days"]), (TODAY, 7))


if __name__ == "__main__":
    unittest.main()
