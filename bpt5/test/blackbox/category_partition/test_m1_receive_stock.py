"""M1 receive_stock - black-box: category partition (13 frames).

Tools: TSLgenerator, unittest, coverage.py.
"""
import unittest
from bpt5.test.m1_fixtures import (
    ACTIVE_SKU, ARCHIVED_SKU, START_QTY, TODAY, UNKNOWN_SKU, make_store,
    snapshot)
from stock_control.movements.receiving import receive_stock


class TestReceiveStockCategoryPartition(unittest.TestCase):

    def setUp(self):
        self.store = make_store()
        self.before = snapshot(self.store)

    def refused(self, error, sku=ACTIVE_SKU, quantity=5, warehouse="MAIN",
                day=TODAY, use_by="2026-12-01"):
        with self.assertRaises(error):
            receive_stock(self.store, sku, quantity, warehouse, day, use_by)
        self.assertEqual(self.store, self.before)

    def test_frame_01_product_unknown_error(self):
        self.refused(KeyError, sku=UNKNOWN_SKU)

    # Reject frame 2, product not active
    def test_frame_02_product_not_active_error(self):
        self.refused(ValueError, sku=ARCHIVED_SKU)

    # Reject frame 3, quantity zero or negative
    def test_frame_03_quantity_zero_or_negative_error(self):
        self.refused(ValueError, quantity=0)

    # Reject frame 4, quantity not whole number
    def test_frame_04_quantity_not_whole_number_error(self):
        self.refused(ValueError, quantity=2.5)

    # Frame 5, warehouse no stock yet
    def test_frame_05_warehouse_no_stock_yet_single(self):
        total = receive_stock(self.store, ACTIVE_SKU, 5, "NORTH", TODAY,
                              "2026-12-01")
        self.assertEqual(total, START_QTY + 5)
        product = self.store.products[ACTIVE_SKU]
        self.assertEqual(product.stock_by_warehouse["NORTH"], 5)

    # Reject frame 6, warehouse unknown
    def test_frame_06_warehouse_unknown_error(self):
        self.refused(ValueError, warehouse="EAST")

    def test_frame_07_delivery_date_invalid_error(self):
        self.refused(ValueError, day="07/11/2026")

    def test_frame_08_use_by_same_as_delivery_single(self):
        total = receive_stock(self.store, ACTIVE_SKU, 5, "MAIN", TODAY, TODAY)
        self.assertEqual(total, START_QTY + 5)
        self.assertEqual(self.store.batches[-1].use_by_date, TODAY)

    def test_frame_09_use_by_not_given_single(self):
        receive_stock(self.store, ACTIVE_SKU, 5, "MAIN", TODAY)
        self.assertIsNone(self.store.batches[-1].use_by_date)

    # Reject frame 10, use by before delivery
    def test_frame_10_use_by_before_delivery_error(self):
        self.refused(ValueError, use_by="2026-11-06")

    def test_frame_11_use_by_invalid_error(self):
        self.refused(ValueError, use_by="next week")

    # Frame 12, quantity one
    def test_frame_12_quantity_one(self):
        total = receive_stock(self.store, ACTIVE_SKU, 1, "MAIN", TODAY,
                              "2026-12-01")
        self.assertEqual(total, START_QTY + 1)
        self.assertEqual(self.store.movements[-1].movement_type, "receive")

    # Frame 13, quantity more than one
    def test_frame_13_quantity_more_than_one(self):
        total = receive_stock(self.store, ACTIVE_SKU, 20, "MAIN", TODAY,
                              "2026-12-01")
        product = self.store.products[ACTIVE_SKU]
        self.assertEqual(total, START_QTY + 20)
        self.assertEqual(product.stock_by_warehouse["MAIN"], START_QTY + 20)
        self.assertEqual(self.store.batches[-1].quantity, 20)


if __name__ == "__main__":
    unittest.main()
