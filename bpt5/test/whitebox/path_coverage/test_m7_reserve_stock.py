"""M7 reserve_stock - white-box: path coverage (17 basis paths).

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m7_fixtures import (
    CHAIR, TABLE, TODAY, UNKNOWN_SKU, cancel, hold, simple_store)
from bpt5.test.m7_fixtures import expired_store
from stock_control.models import Product, Reservation
from stock_control.movements.reservations import reserve_stock


class TestReserveStockPathCoverage(unittest.TestCase):

    # Reject path 1, bad action
    def test_path_1_bad_action(self):
        with self.assertRaises(ValueError) as ctx:
            reserve_stock(simple_store(), CHAIR, 1, "Eve", TODAY,
                          action="CREATE")
        self.assertIn("action", str(ctx.exception))

    def test_path_2_bad_today(self):
        with self.assertRaises(ValueError) as ctx:
            hold(simple_store(), today="20261210")
        self.assertIn("today", str(ctx.exception))

    # Reject path 3, cancel unknown
    def test_path_3_cancel_unknown(self):
        with self.assertRaises(KeyError):
            cancel(simple_store(), "RS0001")

    # Reject path 4, cancel not active
    def test_path_4_cancel_not_active(self):
        store = simple_store(10, [(2, "2026-12-20", "expired")])
        with self.assertRaises(ValueError):
            cancel(store, "RS0001")

    def test_path_5_cancel_ended(self):
        store = simple_store(10, [(2, "2026-12-01", "active")])
        with self.assertRaises(ValueError):
            cancel(store, "RS0001")

    def test_path_6_cancel(self):
        store = simple_store(10, [(2, "2026-12-20", "active")])
        self.assertEqual(cancel(store, "RS0001").status, "cancelled")

    def test_path_7_unknown_product(self):
        with self.assertRaises(KeyError):
            hold(simple_store(), UNKNOWN_SKU)

    # Reject path 8, bad quantity
    def test_path_8_bad_quantity(self):
        with self.assertRaises(ValueError) as ctx:
            hold(simple_store(), quantity=False)
        self.assertIn("quantity", str(ctx.exception))

    # Reject path 9, bad customer
    def test_path_9_bad_customer(self):
        with self.assertRaises(ValueError) as ctx:
            hold(simple_store(), customer=" ")
        self.assertIn("customer", str(ctx.exception))

    # Reject path 10, bad hold days
    def test_path_10_bad_hold_days(self):
        with self.assertRaises(ValueError) as ctx:
            hold(simple_store(), hold_days=1.0)
        self.assertIn("hold days", str(ctx.exception))

    def test_path_11_no_holds(self):
        self.assertEqual(hold(simple_store(), quantity=3).quantity, 3)

    # Path 12, other product hold skipped
    def test_path_12_other_product_hold_skipped(self):
        store = simple_store(10)
        store.products[TABLE] = Product(TABLE, "Table", "Furniture", 120.0,
                                        quantity=5)
        store.reservations["RS0001"] = Reservation(
            "RS0001", TABLE, 5, "Ann", "2026-12-01", "2026-12-20")
        self.assertEqual(hold(store, quantity=10).quantity, 10)

    # Path 13, live hold counted
    def test_path_13_live_hold_counted(self):
        store = simple_store(10, [(4, "2026-12-20", "active")])
        self.assertEqual(hold(store, quantity=6).quantity, 6)

    def test_path_14_ended_hold_expired(self):
        store = simple_store(10, [(4, "2026-12-05", "active")])
        hold(store, quantity=10)
        self.assertEqual(store.reservations["RS0001"].status, "expired")

    # Reject path 15, not enough free
    def test_path_15_not_enough_free(self):
        store = simple_store(10, [(4, "2026-12-20", "active")])
        with self.assertRaises(ValueError) as ctx:
            hold(store, quantity=7)
        self.assertIn("not enough free stock", str(ctx.exception))


class TestReserveExpiredPaths(unittest.TestCase):

    # Path 16, expired batch makes the hold too big
    def test_path_16_expired_batch_counted(self):
        with self.assertRaises(ValueError):
            hold(expired_store(), quantity=7)

    def test_path_17_batch_not_expired(self):
        self.assertEqual(
            hold(expired_store(use_by="2027-01-01"), quantity=10).quantity,
            10)


if __name__ == "__main__":
    unittest.main()
