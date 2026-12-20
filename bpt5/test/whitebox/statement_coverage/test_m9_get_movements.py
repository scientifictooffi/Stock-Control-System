"""M9 get_movements - white-box: statement coverage.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m9_fixtures import DRILL, history, make_store
from stock_control.movements.history import get_movements


class TestGetMovementsStatementCoverage(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    def test_statement_raise_warehouse(self):
        with self.assertRaises(ValueError):
            get_movements(self.store, warehouse="EAST")

    # Statement raise type
    def test_statement_raise_type(self):
        with self.assertRaises(ValueError):
            get_movements(self.store, movement_type=" ")

    # Statement raise start after end
    def test_statement_raise_start_after_end(self):
        with self.assertRaises(ValueError):
            get_movements(self.store, start_date="2026-12-09",
                          end_date="2026-12-01")

    def test_statement_raise_nothing_found(self):
        with self.assertRaises(LookupError):
            get_movements(self.store, sku="NOPE")

    # Statements every filter
    def test_statements_every_filter(self):
        self.assertEqual(history(self.store, sku=DRILL, warehouse="MAIN",
                                 movement_type="issue",
                                 start_date="2026-12-02",
                                 end_date="2026-12-04"), ["MV0002"])

    # Statement day not a date
    def test_statement_day_not_a_date(self):
        self.assertEqual(history(self.store)[-1], "MV0007")

    def test_statements_date_skips(self):
        self.assertEqual(history(self.store, start_date="2026-12-02",
                                 end_date="2026-12-07"),
                         ["MV0004", "MV0003", "MV0002"])


if __name__ == "__main__":
    unittest.main()
