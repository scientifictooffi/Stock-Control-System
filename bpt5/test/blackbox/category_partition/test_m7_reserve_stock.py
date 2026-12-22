"""M7 reserve_stock - black-box: category partition.

16 frames from m7_reserve_stock.tsl.

Tools: TSLgenerator, unittest, coverage.py.
"""
import unittest
from bpt5.test.m7_fixtures import (
    CHAIR, TODAY, UNKNOWN_SKU, cancel, hold, simple_store, snapshot)
from bpt5.test.m7_fixtures import expired_store
from stock_control.movements.reservations import reserve_stock


class TestReserveStockCategoryPartition(unittest.TestCase):

    def refused(self, error, call, store=None):
        store = store or simple_store()
        before = snapshot(store)
        with self.assertRaises(error):
            call(store)
        self.assertEqual(store, before)

    def test_frame_01_unknown_action_error(self):
        self.refused(ValueError, lambda s: reserve_stock(
            s, CHAIR, 1, "Eve", TODAY, action="swap"))

    def test_frame_02_invalid_today_error(self):
        self.refused(ValueError, lambda s: hold(s, today="2026-12-32"))

    # Reject frame 3, unknown product
    def test_frame_03_unknown_product_error(self):
        self.refused(KeyError, lambda s: hold(s, UNKNOWN_SKU))

    # Reject frame 4, quantity zero or negative
    def test_frame_04_quantity_zero_or_negative_error(self):
        self.refused(ValueError, lambda s: hold(s, quantity=-1))

    # Reject frame 5, quantity not whole
    def test_frame_05_quantity_not_whole_error(self):
        self.refused(ValueError, lambda s: hold(s, quantity=2.5))

    # Reject frame 6, customer blank
    def test_frame_06_customer_blank_error(self):
        self.refused(ValueError, lambda s: hold(s, customer=""))

    def test_frame_07_hold_days_zero_or_negative_error(self):
        self.refused(ValueError, lambda s: hold(s, hold_days=-7))

    # Frame 8, free equal to requested
    def test_frame_08_free_equal_to_requested_single(self):
        store = simple_store(10)
        self.assertEqual(hold(store, quantity=10).quantity, 10)

    def test_frame_09_free_less_than_requested_error(self):
        self.refused(ValueError, lambda s: hold(s, quantity=11))

    def test_frame_10_unknown_id_error(self):
        self.refused(KeyError, lambda s: cancel(s, "RS0042"))

    # Reject frame 11, already cancelled
    def test_frame_11_already_cancelled_error(self):
        store = simple_store(10, [(2, "2026-12-20", "cancelled")])
        self.refused(ValueError, lambda s: cancel(s, "RS0001"), store)

    # Reject frame 12, already ended
    def test_frame_12_already_ended_error(self):
        store = simple_store(10, [(2, "2026-12-09", "active")])
        self.refused(ValueError, lambda s: cancel(s, "RS0001"), store)

    # Frame 14, create no other holds
    def test_frame_14_create_no_other_holds(self):
        store = simple_store(10)
        self.assertEqual(hold(store, quantity=4).reservation_id, "RS0001")

    # Reject frame 15, create other hold still active
    def test_frame_15_create_other_hold_still_active(self):
        store = simple_store(10, [(5, "2026-12-15", "active")])
        self.assertEqual(hold(store, quantity=4).quantity, 4)
        with self.assertRaises(ValueError):
            hold(store, quantity=2)

    def test_frame_16_create_other_hold_ended(self):
        store = simple_store(10, [(5, "2026-12-09", "active")])
        self.assertEqual(hold(store, quantity=9).quantity, 9)
        self.assertEqual(store.reservations["RS0001"].status, "expired")

    # Frame 17, cancel active hold
    def test_frame_17_cancel_active_hold(self):
        store = simple_store(10, [(5, "2026-12-15", "active")])
        self.assertEqual(cancel(store, "RS0001").status, "cancelled")
        self.assertEqual(hold(store, quantity=10).quantity, 10)


class TestReserveExpiredFrame(unittest.TestCase):

    # Frame 13, a hold that needs expired stock is refused
    def test_frame_13_expired_stock_single(self):
        with self.assertRaises(ValueError):
            hold(expired_store(), quantity=7)


if __name__ == "__main__":
    unittest.main()
