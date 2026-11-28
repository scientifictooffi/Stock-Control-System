import unittest
from bpt5.test.m5_fixtures import (
    BOX, PIPE, TAP, TODAY, UNKNOWN_SKU, make_store, product, statuses)
from stock_control.models import Warehouse
from stock_control.movements.stocktake import reconcile_count
from stock_control.store import Store


def store_with(*products):
    store = Store()
    store.warehouses = {"MAIN": Warehouse("MAIN", "Main"),
                        "NORTH": Warehouse("NORTH", "North")}
    for sku, stock in products:
        store.products[sku] = product(sku, stock)
    return store


class TestReconcileCountPathCoverage(unittest.TestCase):

    def test_path_1_unknown_warehouse(self):
        with self.assertRaises(ValueError) as ctx:
            reconcile_count(make_store(), {}, "EAST", TODAY)
        self.assertIn("warehouse", str(ctx.exception))

    def test_path_2_not_a_map(self):
        with self.assertRaises(ValueError) as ctx:
            reconcile_count(make_store(), [], "MAIN", TODAY)
        self.assertIn("map", str(ctx.exception))

    def test_path_3_unknown_product(self):
        with self.assertRaises(KeyError):
            reconcile_count(make_store(), {UNKNOWN_SKU: 2}, "MAIN", TODAY)

    def test_path_4_bad_quantity(self):
        with self.assertRaises(ValueError) as ctx:
            reconcile_count(make_store(), {PIPE: -2}, "MAIN", TODAY)
        self.assertIn("whole number", str(ctx.exception))

    def test_path_5_all_loops_skipped(self):
        result = reconcile_count(store_with(), {}, "MAIN", TODAY)
        self.assertEqual((result["lines"], result["not_counted"]), ([], []))

    def test_path_6_nothing_counted_product_listed(self):
        result = reconcile_count(store_with((TAP, {"MAIN": 5})), {},
                                 "MAIN", TODAY)
        self.assertEqual(result["not_counted"], [TAP])

    def test_path_7_nothing_counted_product_elsewhere(self):
        result = reconcile_count(store_with((BOX, {"NORTH": 5})), {},
                                 "MAIN", TODAY)
        self.assertEqual(result["not_counted"], [])

    def test_path_8_counted_accepted(self):
        result = reconcile_count(store_with((PIPE, {"MAIN": 100})),
                                 {PIPE: 101}, "MAIN", TODAY)
        self.assertEqual(statuses(result), {PIPE: "accepted"})
        self.assertEqual(result["not_counted"], [])

    def test_path_9_counted_recount(self):
        result = reconcile_count(store_with((PIPE, {"MAIN": 100})),
                                 {PIPE: 110}, "MAIN", TODAY)
        self.assertEqual(statuses(result), {PIPE: "recount"})
        self.assertEqual(result["recount"], [PIPE])

    def test_path_10_counted_and_another_listed(self):
        store = store_with((PIPE, {"MAIN": 100}), (TAP, {"MAIN": 5}))
        result = reconcile_count(store, {PIPE: 100}, "MAIN", TODAY)
        self.assertEqual(statuses(result), {PIPE: "accepted"})
        self.assertEqual(result["not_counted"], [TAP])


if __name__ == "__main__":
    unittest.main()
