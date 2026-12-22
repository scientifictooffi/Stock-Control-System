"""M3 adjust_stock - black-box: boundary value analysis.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m3_fixtures import (
    DEAR_SKU, MAIN_QTY, SKU, TODAY, make_store)
from bpt5.test.m3_fixtures import batch_left, batch_store
from stock_control.movements.adjustments import adjust_stock


class TestAdjustStockBoundaryValues(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    def test_change_exactly_10_percent_is_accepted(self):
        self.assertEqual(
            adjust_stock(self.store, SKU, -5, "lost", "MAIN", TODAY),
            MAIN_QTY - 5)

    # Reject change just above 10 percent
    def test_change_just_above_10_percent_is_rejected(self):
        with self.assertRaises(ValueError):
            adjust_stock(self.store, SKU, -6, "lost", "MAIN", TODAY)

    # Accept change just below 10 percent
    def test_change_just_below_10_percent_is_accepted(self):
        self.assertEqual(
            adjust_stock(self.store, SKU, 4, "count error", "MAIN", TODAY),
            MAIN_QTY + 4)

    # Reject change in empty warehouse
    def test_change_in_empty_warehouse_is_rejected(self):
        with self.assertRaises(ValueError):
            adjust_stock(self.store, SKU, 1, "count error", "NORTH", TODAY)

    # Accept value just below 500
    def test_value_just_below_500_is_accepted(self):
        self.store.products[DEAR_SKU].cost = 249.995
        self.assertEqual(
            adjust_stock(self.store, DEAR_SKU, -2, "damaged", "MAIN", TODAY),
            98)

    def test_value_exactly_500_is_accepted(self):
        self.assertEqual(
            adjust_stock(self.store, DEAR_SKU, -2, "damaged", "MAIN", TODAY),
            98)

    # Reject value just above 500
    def test_value_just_above_500_is_rejected(self):
        self.store.products[DEAR_SKU].cost = 250.005
        with self.assertRaises(ValueError):
            adjust_stock(self.store, DEAR_SKU, -2, "damaged", "MAIN", TODAY)

    def test_stock_down_to_zero_is_accepted(self):
        self.assertEqual(
            adjust_stock(self.store, SKU, -MAIN_QTY, "lost", "MAIN", TODAY,
                         "kim"), 0)

    # Reject stock down to minus one
    def test_stock_down_to_minus_one_is_rejected(self):
        with self.assertRaises(ValueError):
            adjust_stock(self.store, SKU, -MAIN_QTY - 1, "lost", "MAIN",
                         TODAY, "kim")

    # Accept change minus one
    def test_change_minus_one_is_accepted(self):
        self.assertEqual(
            adjust_stock(self.store, SKU, -1, "lost", "MAIN", TODAY),
            MAIN_QTY - 1)

    def test_change_zero_is_rejected(self):
        with self.assertRaises(ValueError):
            adjust_stock(self.store, SKU, 0, "lost", "MAIN", TODAY)

    def test_change_plus_one_is_accepted(self):
        self.assertEqual(
            adjust_stock(self.store, SKU, 1, "count error", "MAIN", TODAY),
            MAIN_QTY + 1)

    # Reject a random low change, far below -10%
    def test_random_low_change_is_rejected(self):
        with self.assertRaises(ValueError):
            adjust_stock(self.store, SKU, -23, "lost", "MAIN", TODAY)

    def test_random_mid_range_change_is_accepted(self):
        self.assertEqual(
            adjust_stock(self.store, SKU, -2, "lost", "MAIN", TODAY),
            MAIN_QTY - 2)

    # Reject a random high change, far above +10%
    def test_random_high_change_is_rejected(self):
        with self.assertRaises(ValueError):
            adjust_stock(self.store, SKU, 31, "count error", "MAIN", TODAY)


class TestWriteOffBatchBoundary(unittest.TestCase):
    """B1 holds 20, so 19, 20 and 21 are the edges of the first batch."""

    def left(self, change):
        store = batch_store()
        adjust_stock(store, SKU, change, "damaged", "MAIN", TODAY, "kim")
        return batch_left(store)

    # B1 - 1 leaves 1 item in B1
    def test_one_less_than_first_batch(self):
        self.assertEqual(self.left(-19), {"B1": 1, "B2": 30})

    def test_exactly_first_batch(self):
        self.assertEqual(self.left(-20), {"B1": 0, "B2": 30})

    # B1 + 1 also takes 1 from B2
    def test_one_more_than_first_batch(self):
        self.assertEqual(self.left(-21), {"B1": 0, "B2": 29})

    def test_random_low_mid_high(self):
        # random low 2, random mid 27, random high 46
        for change in (-2, -27, -46):
            with self.subTest(change=change):
                self.assertEqual(sum(self.left(change).values()),
                                 MAIN_QTY + change)


if __name__ == "__main__":
    unittest.main()
