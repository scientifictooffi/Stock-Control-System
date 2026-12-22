"""M3 adjust_stock - black-box: category partition (19 frames).

Tools: TSLgenerator, unittest, coverage.py.
"""
import unittest
from bpt5.test.m3_fixtures import (
    DEAR_SKU, MAIN_QTY, SKU, TODAY, UNKNOWN_SKU, make_store, snapshot)
from bpt5.test.m3_fixtures import batch_left, batch_store
from stock_control.movements.adjustments import adjust_stock


class TestAdjustStockCategoryPartition(unittest.TestCase):

    def setUp(self):
        self.store = make_store()
        self.before = snapshot(self.store)

    def refused(self, error=ValueError, sku=SKU, change=-2, reason="damaged",
                warehouse="MAIN", approved_by=None):
        with self.assertRaises(error):
            adjust_stock(self.store, sku, change, reason, warehouse, TODAY,
                         approved_by)
        self.assertEqual(self.store, self.before)

    # Reject frame 1, product unknown
    def test_frame_01_product_unknown_error(self):
        self.refused(KeyError, sku=UNKNOWN_SKU)

    # Frame 2, reason lost
    def test_frame_02_reason_lost_single(self):
        self.assertEqual(adjust_stock(self.store, SKU, -2, "lost", "MAIN",
                                      TODAY), MAIN_QTY - 2)

    # Frame 3, reason count error
    def test_frame_03_reason_count_error_single(self):
        adjust_stock(self.store, SKU, -2, "count error", "MAIN", TODAY)
        self.assertEqual(self.store.movements[-1].reason, "count error")

    def test_frame_04_reason_other_error(self):
        self.refused(reason="stolen")

    # Frame 5, change positive
    def test_frame_05_change_positive_single(self):
        self.assertEqual(adjust_stock(self.store, SKU, 3, "count error",
                                      "MAIN", TODAY), MAIN_QTY + 3)

    def test_frame_06_change_zero_error(self):
        self.refused(change=0)

    # Reject frame 7, change not whole number
    def test_frame_07_change_not_whole_number_error(self):
        self.refused(change=-1.5)

    # Reject frame 8, warehouse unknown
    def test_frame_08_warehouse_unknown_error(self):
        self.refused(warehouse="EAST")

    def test_frame_09_stock_below_zero_error(self):
        self.refused(change=-(MAIN_QTY + 1), approved_by="kim")

    # Frame 11, small not needed
    def test_frame_11_small_not_needed(self):
        self.assertEqual(adjust_stock(self.store, SKU, -2, "damaged", "MAIN",
                                      TODAY), MAIN_QTY - 2)
        self.assertEqual(self.store.movements[-1].reason, "damaged")

    # Frame 12, over 10 percent active manager
    def test_frame_12_over_10_percent_active_manager(self):
        adjust_stock(self.store, SKU, -10, "damaged", "MAIN", TODAY, "kim")
        self.assertEqual(self.store.movements[-1].reason,
                         "damaged, approved by kim")

    # Reject frame 13, over 10 percent not a manager
    def test_frame_13_over_10_percent_not_a_manager(self):
        self.refused(change=-10, approved_by="sam")

    def test_frame_14_over_10_percent_inactive_manager(self):
        self.refused(change=-10, approved_by="lee")

    def test_frame_15_over_10_percent_missing(self):
        self.refused(change=-10)

    # Frame 16, over 500 pounds active manager
    def test_frame_16_over_500_pounds_active_manager(self):
        self.assertEqual(adjust_stock(self.store, DEAR_SKU, -3, "damaged",
                                      "MAIN", TODAY, "kim"), 97)

    def test_frame_17_over_500_pounds_not_a_manager(self):
        self.refused(sku=DEAR_SKU, change=-3, approved_by="sam")

    # Reject frame 18, over 500 pounds inactive manager
    def test_frame_18_over_500_pounds_inactive_manager(self):
        self.refused(sku=DEAR_SKU, change=-3, approved_by="lee")

    def test_frame_19_over_500_pounds_missing(self):
        self.refused(sku=DEAR_SKU, change=-3)


class TestAdjustBatchFrame(unittest.TestCase):

    # Frame 10, write-off taken from batches
    def test_frame_10_write_off_from_batches_single(self):
        store = batch_store()
        adjust_stock(store, SKU, -25, "damaged", "MAIN", TODAY, "kim")
        self.assertEqual(batch_left(store), {"B1": 0, "B2": 25})


if __name__ == "__main__":
    unittest.main()
