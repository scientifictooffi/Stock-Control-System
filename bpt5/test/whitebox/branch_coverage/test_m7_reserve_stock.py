"""M7 reserve_stock - white-box: branch coverage.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m7_fixtures import (
    CHAIR, TODAY, UNKNOWN_SKU, cancel, hold, make_store, simple_store)
from bpt5.test.m7_fixtures import expired_store
from stock_control.movements.reservations import reserve_stock


class TestReserveStockBranchCoverage(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    # Reject branch D1 true
    def test_branch_d1_true(self):
        with self.assertRaises(ValueError):
            reserve_stock(self.store, CHAIR, 1, "Eve", TODAY, action="")

    # Reject branch D2 true
    def test_branch_d2_true(self):
        with self.assertRaises(ValueError):
            hold(self.store, today="tomorrow")

    # Reject branch D3 true D4 true
    def test_branch_d3_true_d4_true(self):
        with self.assertRaises(KeyError):
            cancel(self.store, None)

    # Reject branch D4 false D5 true
    def test_branch_d4_false_d5_true(self):
        with self.assertRaises(ValueError):
            cancel(self.store, "RS0002")

    def test_branch_d5_false(self):
        self.assertEqual(cancel(self.store, "RS0001").status, "cancelled")

    def test_branch_d3_false_d6_true(self):
        with self.assertRaises(KeyError):
            hold(self.store, UNKNOWN_SKU)

    # Reject branch D7 true
    def test_branch_d7_true(self):
        with self.assertRaises(ValueError):
            hold(self.store, quantity="2")

    def test_branch_d8_true(self):
        with self.assertRaises(ValueError):
            hold(self.store, customer=None)

    def test_branch_d9_true(self):
        with self.assertRaises(ValueError):
            hold(self.store, hold_days=-1)

    # Branch l1 skip l2 skip
    def test_branch_l1_skip_l2_skip(self):
        self.assertEqual(hold(simple_store(), quantity=10).quantity, 10)

    def test_branch_d12_true(self):
        with self.assertRaises(ValueError):
            hold(self.store, quantity=9)

    # Branch D10 D11 both ways l2 enter
    def test_branch_d10_d11_both_ways_l2_enter(self):
        reservation = hold(self.store, quantity=7)
        self.assertEqual(reservation.reservation_id, "RS0005")
        self.assertEqual(self.store.reservations["RS0002"].status, "expired")
        self.assertEqual(self.store.reservations["RS0001"].status, "active")


class TestReserveExpiredBranches(unittest.TestCase):

    # Expired batch True and good batch False in one run
    def test_expired_true_and_false(self):
        self.assertEqual(hold(expired_store(), quantity=6).quantity, 6)


if __name__ == "__main__":
    unittest.main()
