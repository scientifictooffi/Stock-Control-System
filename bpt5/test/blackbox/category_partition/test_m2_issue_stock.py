"""M2 issue_stock - black-box: category partition (18 frames).

Tools: TSLgenerator, unittest, coverage.py.
"""
import unittest
from bpt5.test.m2_fixtures import (
    MAIN_QTY, SKU, TODAY, UNKNOWN_SKU, add_expired_batch, add_hold, batch,
    make_store, snapshot)
from stock_control.movements.issuing import issue_stock


class TestIssueStockCategoryPartition(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    def one_batch(self):
        self.store.batches = [b for b in self.store.batches
                              if b.batch_id == "B0001"]
        self.store.batches[0].quantity = MAIN_QTY

    def refused(self, sku=SKU, quantity=3, warehouse="MAIN", partial=False):
        before = snapshot(self.store)
        with self.assertRaises((KeyError, ValueError)):
            issue_stock(self.store, sku, quantity, warehouse, TODAY, partial)
        self.assertEqual(self.store, before)

    # Reject frame 1, product unknown
    def test_frame_01_product_unknown_error(self):
        with self.assertRaises(KeyError):
            issue_stock(self.store, UNKNOWN_SKU, 3, "MAIN", TODAY)

    def test_frame_02_quantity_zero_or_negative_error(self):
        self.refused(quantity=-1)

    # Reject frame 3, quantity not whole number
    def test_frame_03_quantity_not_whole_number_error(self):
        self.refused(quantity="3")

    def test_frame_04_warehouse_unknown_error(self):
        self.refused(warehouse="EAST")

    # Reject frame 5, date not valid
    def test_frame_05_date_not_valid_error(self):
        with self.assertRaises(ValueError):
            issue_stock(self.store, SKU, 3, "MAIN", "21-12-2026")

    def test_frame_06_one_batch_expired_single(self):
        expired = add_expired_batch(self.store, 4)
        self.assertEqual(issue_stock(self.store, SKU, 5, "MAIN", TODAY), 5)
        self.assertEqual(expired.quantity, 4)

    # Frame 7, hold leaves enough free
    def test_frame_07_hold_leaves_enough_free_single(self):
        add_hold(self.store, 3)
        self.assertEqual(issue_stock(self.store, SKU, 7, "MAIN", TODAY), 7)

    def test_frame_08_hold_leaves_too_little_free_single(self):
        add_hold(self.store, 3)
        self.refused(quantity=8)

    def test_frame_09_equal_to_stock_single(self):
        self.assertEqual(issue_stock(self.store, SKU, MAIN_QTY, "MAIN",
                                     TODAY), MAIN_QTY)
        self.assertEqual(self.store.products[SKU].stock_by_warehouse["MAIN"],
                         0)

    # Frame 11, one batch less than stock
    def test_frame_11_one_batch_less_than_stock(self):
        self.one_batch()
        self.assertEqual(issue_stock(self.store, SKU, 4, "MAIN", TODAY), 4)
        self.assertEqual(batch(self.store, "B0001").quantity, MAIN_QTY - 4)

    def test_frame_12_one_batch_more_part_orders_not_allowed(self):
        self.one_batch()
        self.refused(quantity=MAIN_QTY + 1)

    # Frame 13, one batch more part orders allowed
    def test_frame_13_one_batch_more_part_orders_allowed(self):
        self.one_batch()
        self.assertEqual(issue_stock(self.store, SKU, MAIN_QTY + 5, "MAIN",
                                     TODAY, True), MAIN_QTY)
        self.assertEqual(batch(self.store, "B0001").quantity, 0)

    # Reject frame 14, one batch more nothing in stock
    def test_frame_14_one_batch_more_nothing_in_stock(self):
        self.one_batch()
        self.store.products[SKU].stock_by_warehouse["MAIN"] = 0
        self.store.products[SKU].quantity = 0
        self.refused(quantity=2, partial=True)

    # Frame 15, several batches less than stock
    def test_frame_15_several_batches_less_than_stock(self):
        self.assertEqual(issue_stock(self.store, SKU, 5, "MAIN", TODAY), 5)
        self.assertEqual(batch(self.store, "B0002").quantity, 0)
        self.assertEqual(batch(self.store, "B0001").quantity, 2)
        self.assertEqual(batch(self.store, "B0003").quantity, 2)

    # Reject frame 16, several batches more part orders not allowed
    def test_frame_16_several_batches_more_part_orders_not_allowed(self):
        self.refused(quantity=MAIN_QTY + 1)

    # Frame 17, several batches more part orders allowed
    def test_frame_17_several_batches_more_part_orders_allowed(self):
        self.assertEqual(issue_stock(self.store, SKU, 50, "MAIN", TODAY,
                                     True), MAIN_QTY)
        self.assertEqual(self.store.products[SKU].stock_by_warehouse["MAIN"],
                         0)

    def test_frame_18_several_batches_more_nothing_in_stock(self):
        self.store.products[SKU].stock_by_warehouse["MAIN"] = 0
        self.store.products[SKU].quantity = 0
        self.refused(quantity=1, partial=True)


class TestIssueStockExpiredElsewhereFrame(unittest.TestCase):

    # Frame 10, expired stock in another warehouse is not free for holds
    def test_frame_10_expired_stock_in_another_warehouse_single(self):
        store = make_store()
        add_hold(store, 5)
        add_expired_batch(store, 5, warehouse="NORTH")
        with self.assertRaises(ValueError):
            issue_stock(store, SKU, 6, "MAIN", TODAY)


if __name__ == "__main__":
    unittest.main()
