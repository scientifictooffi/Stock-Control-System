"""R3 stock_level_report - white-box: symbolic execution.

One test per leaf of the symbolic execution tree in
docs/research/R3_stock_level_report.md, using the solution of that
leaf's path condition (PC).

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r3_fixtures import make_product, make_store
from stock_control.models import Category
from stock_control.reporting.reports import stock_level_report
from stock_control.store import Store


def status_for(quantity, min_level, max_level):
    store = Store()
    store.categories["Tools"] = Category("Tools")
    store.products["TLS-0001"] = make_product(
        "TLS-0001", quantity, min_level, max_level)
    return stock_level_report(store)[0]["status"]


class TestStockLevelReportSymbolicExecution(unittest.TestCase):

    # Symbolic: leaf L1, expected ValueError
    def test_leaf_l1_pc_group_unknown(self):
        with self.assertRaises(ValueError):
            stock_level_report(make_store(), group_by="supplier")

    # Symbolic: leaf L2, expected ValueError
    def test_leaf_l2_pc_category_unknown(self):
        with self.assertRaises(ValueError):
            stock_level_report(make_store(), category="Garden")

    # Symbolic: leaf L3, expected "out"
    def test_leaf_l3_pc_quantity_zero(self):
        self.assertEqual("out", status_for(0, 5, 50))

    # Symbolic: leaf L4, expected "low"
    def test_leaf_l4_pc_quantity_below_min(self):
        self.assertEqual("low", status_for(3, 5, 50))

    # Symbolic: leaf L5, expected "overstocked"
    def test_leaf_l5_pc_quantity_above_max(self):
        self.assertEqual("overstocked", status_for(60, 5, 50))

    # Symbolic: leaf L6, expected "in stock"
    def test_leaf_l6_pc_between_levels(self):
        self.assertEqual("in stock", status_for(20, 5, 50))

    # Symbolic: leaf L7, expected "in stock"
    def test_leaf_l7_pc_no_max_set(self):
        self.assertEqual("in stock", status_for(60, 5, 0))

    # Symbolic: leaf L8, expected []
    def test_leaf_l8_pc_no_products(self):
        self.assertEqual([], stock_level_report(Store()))

    # Symbolic: leaf L9, expected "TLS-0009" not in the result
    def test_leaf_l9_pc_archived_left_out(self):
        skus = [line["sku"] for line in stock_level_report(make_store())]
        self.assertNotIn("TLS-0009", skus)

    # Symbolic: leaf L9, expected ["PNT-0001", "PNT-0002"]
    def test_leaf_l9_pc_other_category_left_out(self):
        skus = [line["sku"] for line in stock_level_report(
            make_store(), category="Paint")]
        self.assertEqual(["PNT-0001", "PNT-0002"], skus)

    # Symbolic: leaf L10, expected []
    def test_leaf_l10_pc_no_warehouse_stock(self):
        store = Store()
        store.products["TLS-0001"] = make_product("TLS-0001", 20)
        self.assertEqual([], stock_level_report(store, "warehouse"))

    # Symbolic: leaf L11, expected WH1 line first, then WH2
    def test_leaf_l11_pc_sorted_by_warehouse(self):
        store = Store()
        store.products["TLS-0001"] = make_product(
            "TLS-0001", 20, stock_by_warehouse={"WH2": 5, "WH1": 15})
        lines = stock_level_report(store, "warehouse")
        self.assertEqual([("WH1", 15, "in stock"), ("WH2", 5, "in stock")],
                         [(line["warehouse"], line["quantity"],
                           line["status"]) for line in lines])


if __name__ == "__main__":
    unittest.main()
