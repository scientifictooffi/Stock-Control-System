"""M5 reconcile_count - white-box: concolic testing (9 iterations).

Tools: unittest, coverage.py.
"""
import unittest
from stock_control.models import Product, Warehouse
from stock_control.movements.stocktake import reconcile_count
from stock_control.store import Store


def make_store(empty=False):
    store = Store()
    store.warehouses["MAIN"] = Warehouse("MAIN", "Main warehouse")
    if not empty:
        for sku, stock in (("PIP-0001", 100), ("TAP-0001", 50)):
            store.products[sku] = Product(sku, sku, "Plumbing", 5.0,
                                          stock_by_warehouse={"MAIN": stock})
    return store


def run(counted, warehouse="MAIN", empty=False):
    return reconcile_count(make_store(empty), counted, warehouse,
                           "2026-11-25")


class TestReconcileCountConcolic(unittest.TestCase):

    def test_iteration_0_seed_input(self):
        result = run({"PIP-0001": 100})
        self.assertEqual("accepted", result["lines"][0]["status"])
        self.assertEqual(["TAP-0001"], result["not_counted"])

    # Iteration 1, negate D6 count the last product
    def test_iteration_1_negate_d6_count_the_last_product(self):
        result = run({"PIP-0001": 100, "TAP-0001": 50})
        self.assertEqual([], result["not_counted"])

    # Iteration 2, negate D5 over two percent
    def test_iteration_2_negate_d5_over_two_percent(self):
        result = run({"PIP-0001": 103, "TAP-0001": 50})
        self.assertEqual(["PIP-0001"], result["recount"])

    def test_iteration_3_negate_loop_entry_count_nothing(self):
        result = run({})
        self.assertEqual(["PIP-0001", "TAP-0001"], result["not_counted"])

    # Iteration 4, negate l3 entry no products
    def test_iteration_4_negate_l3_entry_no_products(self):
        self.assertEqual([], run({}, empty=True)["not_counted"])

    def test_iteration_5_negate_d4_bad_quantity(self):
        with self.assertRaises(ValueError):
            run({"PIP-0001": -1})

    def test_iteration_6_negate_d3_unknown_sku(self):
        with self.assertRaises(KeyError):
            run({"XYZ-9999": 1})

    # Reject iteration 7, negate D2 not a dict
    def test_iteration_7_negate_d2_not_a_dict(self):
        with self.assertRaises(ValueError):
            run([("PIP-0001", 100)])

    # Reject iteration 8, negate D1 unknown warehouse
    def test_iteration_8_negate_d1_unknown_warehouse(self):
        with self.assertRaises(ValueError):
            run({"PIP-0001": 100}, "EAST")


if __name__ == "__main__":
    unittest.main()
