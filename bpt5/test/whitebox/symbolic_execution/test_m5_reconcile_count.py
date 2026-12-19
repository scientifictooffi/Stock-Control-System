"""M5 reconcile_count - white-box: symbolic execution (10 leaves).

Tools: unittest, coverage.py.
"""
import unittest
from stock_control.models import Product, Warehouse
from stock_control.movements.stocktake import reconcile_count
from stock_control.store import Store


def make_store(*products):
    store = Store()
    store.warehouses["MAIN"] = Warehouse("MAIN", "Main warehouse")
    for sku, stock in products:
        store.products[sku] = Product(sku, sku, "Plumbing", 5.0,
                                      stock_by_warehouse=stock)
    return store


def run(store, counted, warehouse="MAIN"):
    return reconcile_count(store, counted, warehouse, "2026-11-25")


class TestReconcileCountSymbolicExecution(unittest.TestCase):

    def test_leaf_l1_pc_unknown_warehouse(self):
        with self.assertRaises(ValueError):
            run(make_store(), {}, "NORTH")

    def test_leaf_l2_pc_not_a_dict(self):
        with self.assertRaises(ValueError):
            run(make_store(), ("PIP-0001", 4))

    # Leaf 3, unknown sku, rejected
    def test_leaf_l3_pc_unknown_sku(self):
        with self.assertRaises(KeyError):
            run(make_store(), {"XYZ-9999": 4})

    # Leaf 4, bad quantity, rejected
    def test_leaf_l4_pc_bad_quantity(self):
        with self.assertRaises(ValueError):
            run(make_store(("PIP-0001", {"MAIN": 50})), {"PIP-0001": False})

    def test_leaf_l5_pc_accepted(self):
        result = run(make_store(("PIP-0001", {"MAIN": 50})),
                     {"PIP-0001": 49})
        self.assertEqual("accepted", result["lines"][0]["status"])

    def test_leaf_l6_pc_recount(self):
        result = run(make_store(("PIP-0001", {"MAIN": 50})),
                     {"PIP-0001": 52})
        self.assertEqual("recount", result["lines"][0]["status"])

    # Leaf 7, listed
    def test_leaf_l7_pc_listed(self):
        result = run(make_store(("PIP-0001", {"MAIN": 50})), {})
        self.assertEqual(["PIP-0001"], result["not_counted"])

    # Leaf 8, counted not listed
    def test_leaf_l8_pc_counted_not_listed(self):
        result = run(make_store(("PIP-0001", {"MAIN": 50})),
                     {"PIP-0001": 50})
        self.assertEqual([], result["not_counted"])

    # Leaf 9, no record not listed
    def test_leaf_l9_pc_no_record_not_listed(self):
        result = run(make_store(("BOX-0001", {"NORTH": 9})), {})
        self.assertEqual([], result["not_counted"])

    # Leaf 10, all loops skipped
    def test_leaf_l10_pc_all_loops_skipped(self):
        result = run(make_store(), {})
        self.assertEqual(([], [], []), (result["lines"], result["recount"],
                                        result["not_counted"]))


if __name__ == "__main__":
    unittest.main()
