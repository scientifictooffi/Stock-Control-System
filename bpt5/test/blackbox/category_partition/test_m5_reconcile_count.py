"""M5 reconcile_count - black-box: category partition (20 frames).

Tools: TSLgenerator, unittest, coverage.py.
"""
import unittest
from bpt5.test.m5_fixtures import (
    PIPE, TAP, TODAY, UNKNOWN_SKU, make_store, product, snapshot, statuses)
from stock_control.models import Warehouse
from stock_control.movements.stocktake import reconcile_count
from stock_control.store import Store


SYSTEM = {"positive": {"MAIN": 100}, "zero record": {"MAIN": 0},
          "no record": {"NORTH": 20}}


def frame_store(system, uncounted):
    store = Store()
    store.warehouses = {"MAIN": Warehouse("MAIN", "Main"),
                        "NORTH": Warehouse("NORTH", "North")}
    store.products[PIPE] = product(PIPE, SYSTEM[system])
    if uncounted:
        store.products[TAP] = product(TAP, {"MAIN": 50})
    return store


class TestReconcileCountCategoryPartition(unittest.TestCase):

    def check(self, system, counted, status, uncounted):
        store = frame_store(system, uncounted)
        result = reconcile_count(store, {PIPE: counted}, "MAIN", TODAY)
        self.assertEqual(statuses(result), {PIPE: status})
        self.assertEqual(result["not_counted"], [TAP] if uncounted else [])

    def refused(self, error, counted, warehouse="MAIN"):
        store = make_store()
        before = snapshot(store)
        with self.assertRaises(error):
            reconcile_count(store, counted, warehouse, TODAY)
        self.assertEqual(store, before)

    # Frame 1, none counted
    def test_frame_01_none_counted_single(self):
        result = reconcile_count(make_store(), {}, "MAIN", TODAY)
        self.assertEqual(result["lines"], [])
        self.assertEqual(len(result["not_counted"]), 3)

    def test_frame_02_unknown_warehouse_error(self):
        self.refused(ValueError, {PIPE: 100}, "EAST")

    # Reject frame 3, not a map
    def test_frame_03_not_a_map_error(self):
        self.refused(ValueError, [PIPE, 100])

    # Reject frame 4, unknown product
    def test_frame_04_unknown_product_error(self):
        self.refused(KeyError, {UNKNOWN_SKU: 5})

    def test_frame_05_negative_error(self):
        self.refused(ValueError, {PIPE: -3})

    def test_frame_06_not_a_whole_number_error(self):
        self.refused(ValueError, {PIPE: 100.5})

    # Frame 7, positive zero none
    def test_frame_07_positive_zero_none(self):
        self.check("positive", 100, "accepted", False)

    def test_frame_08_positive_zero_some(self):
        self.check("positive", 100, "accepted", True)

    # Frame 9, positive within none
    def test_frame_09_positive_within_none(self):
        self.check("positive", 102, "accepted", False)

    # Frame 10, positive within some
    def test_frame_10_positive_within_some(self):
        self.check("positive", 98, "accepted", True)

    # Frame 11, positive over none
    def test_frame_11_positive_over_none(self):
        self.check("positive", 103, "recount", False)

    def test_frame_12_positive_over_some(self):
        self.check("positive", 97, "recount", True)

    # Frame 13, zero record zero none
    def test_frame_13_zero_record_zero_none(self):
        self.check("zero record", 0, "accepted", False)

    # Frame 14, zero record zero some
    def test_frame_14_zero_record_zero_some(self):
        self.check("zero record", 0, "accepted", True)

    # Frame 15, zero record not zero none
    def test_frame_15_zero_record_not_zero_none(self):
        self.check("zero record", 4, "recount", False)

    # Frame 16, zero record not zero some
    def test_frame_16_zero_record_not_zero_some(self):
        self.check("zero record", 4, "recount", True)

    def test_frame_17_no_record_zero_none(self):
        self.check("no record", 0, "accepted", False)

    def test_frame_18_no_record_zero_some(self):
        self.check("no record", 0, "accepted", True)

    # Frame 19, no record not zero none
    def test_frame_19_no_record_not_zero_none(self):
        self.check("no record", 20, "recount", False)

    def test_frame_20_no_record_not_zero_some(self):
        self.check("no record", 20, "recount", True)


if __name__ == "__main__":
    unittest.main()
