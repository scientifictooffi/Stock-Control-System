"""M8 process_return - black-box: category partition.

18 frames from m8_process_return.tsl.

Tools: TSLgenerator, unittest, coverage.py.
"""
import unittest
from bpt5.test.m8_fixtures import (
    DRILL, TODAY, UNKNOWN_SKU, give_back, make_store, snapshot, stock)


def no_record_store():
    store = make_store()
    store.products[DRILL].stock_by_warehouse.pop("NORTH")
    store.products[DRILL].quantity = 15
    return store


class TestProcessReturnCategoryPartition(unittest.TestCase):

    def refused(self, error, **kwargs):
        store = make_store()
        before = snapshot(store)
        with self.assertRaises(error):
            give_back(store, **kwargs)
        self.assertEqual(store, before)

    def test_frame_01_unknown_product_error(self):
        self.refused(KeyError, sku=UNKNOWN_SKU)

    def test_frame_02_unknown_warehouse_error(self):
        self.refused(ValueError, warehouse="WEST")

    # Reject frame 3, quantity zero or negative
    def test_frame_03_quantity_zero_or_negative_error(self):
        self.refused(ValueError, quantity=-1)

    # Reject frame 4, quantity not whole
    def test_frame_04_quantity_not_whole_error(self):
        self.refused(ValueError, quantity=0.5)

    # Reject frame 5, bought zero or negative
    def test_frame_05_bought_zero_or_negative_error(self):
        self.refused(ValueError, sold=0)

    # Frame 6, equal to bought
    def test_frame_06_equal_to_bought_single(self):
        store = make_store()
        give_back(store, quantity=4, sold=4)
        self.assertEqual(stock(store), 19)

    def test_frame_07_more_than_bought_error(self):
        self.refused(ValueError, quantity=5, sold=4)

    # Reject frame 8, unknown condition
    def test_frame_08_unknown_condition_error(self):
        self.refused(ValueError, condition="opened")

    # Reject frame 9, invalid date
    def test_frame_09_invalid_date_error(self):
        self.refused(ValueError, return_date="13-12-2026")

    # Frame 10, exactly 30 days
    def test_frame_10_exactly_30_days_single(self):
        store = make_store()
        give_back(store, sale_date="2026-11-13")
        self.assertEqual(stock(store), 16)

    # Reject frame 11, more than 30 days
    def test_frame_11_more_than_30_days_error(self):
        self.refused(ValueError, sale_date="2026-11-12")

    def test_frame_12_before_the_sale_error(self):
        self.refused(ValueError, sale_date="2026-12-14")

    def test_frame_13_good_same_day_has_record(self):
        store = make_store()
        give_back(store, sale_date=TODAY)
        self.assertEqual(stock(store), 16)

    # Frame 14, good same day no record
    def test_frame_14_good_same_day_no_record(self):
        store = no_record_store()
        give_back(store, sale_date=TODAY, warehouse="NORTH")
        self.assertEqual(stock(store, "NORTH"), 1)

    def test_frame_15_good_within_30_days_has_record(self):
        store = make_store()
        give_back(store, sale_date="2026-12-05", warehouse="NORTH")
        self.assertEqual(stock(store, "NORTH"), 6)

    def test_frame_16_good_within_30_days_no_record(self):
        store = no_record_store()
        give_back(store, warehouse="NORTH")
        self.assertEqual(store.products[DRILL].quantity, 16)

    # Frame 17, damaged same day
    def test_frame_17_damaged_same_day(self):
        store = make_store()
        give_back(store, sale_date=TODAY, condition="damaged")
        self.assertEqual(stock(store), 15)

    # Frame 18, damaged within 30 days
    def test_frame_18_damaged_within_30_days(self):
        store = make_store()
        movement = give_back(store, condition="damaged")
        self.assertEqual(movement.movement_type, "return damaged")


if __name__ == "__main__":
    unittest.main()
