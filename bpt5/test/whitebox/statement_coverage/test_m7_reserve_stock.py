"""M7 reserve_stock - white-box: statement coverage.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m7_fixtures import (
    CHAIR, TODAY, UNKNOWN_SKU, cancel, hold, make_store)
from bpt5.test.m7_fixtures import expired_store
from stock_control.movements.reservations import reserve_stock


class TestReserveStockStatementCoverage(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    def test_statement_raise_action(self):
        with self.assertRaises(ValueError):
            reserve_stock(self.store, CHAIR, 1, "Eve", TODAY, action="hold")

    def test_statement_raise_unknown_reservation(self):
        with self.assertRaises(KeyError):
            cancel(self.store, "RS0042")

    # Statement raise cannot cancel
    def test_statement_raise_cannot_cancel(self):
        with self.assertRaises(ValueError):
            cancel(self.store, "RS0003")

    # Statements cancel
    def test_statements_cancel(self):
        self.assertEqual(cancel(self.store, "RS0001").status, "cancelled")

    def test_statement_raise_unknown_product(self):
        with self.assertRaises(KeyError):
            hold(self.store, UNKNOWN_SKU)

    # Statement raise quantity
    def test_statement_raise_quantity(self):
        with self.assertRaises(ValueError):
            hold(self.store, quantity=0)

    def test_statement_raise_customer(self):
        with self.assertRaises(ValueError):
            hold(self.store, customer="")

    # Statement raise hold days
    def test_statement_raise_hold_days(self):
        with self.assertRaises(ValueError):
            hold(self.store, hold_days=0)

    # Statement raise not enough free
    def test_statement_raise_not_enough_free(self):
        with self.assertRaises(ValueError):
            hold(self.store, quantity=8)

    # Statements create
    def test_statements_create(self):
        reservation = hold(self.store, quantity=7)
        self.assertEqual(reservation.status, "active")
        self.assertEqual(self.store.reservations["RS0002"].status, "expired")


class TestReserveStatementsExpired(unittest.TestCase):

    # Runs the expired stock lines
    def test_expired_lines(self):
        with self.assertRaises(ValueError):
            hold(expired_store(), quantity=8)


if __name__ == "__main__":
    unittest.main()
