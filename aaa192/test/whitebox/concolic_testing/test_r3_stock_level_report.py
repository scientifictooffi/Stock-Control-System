"""R3 stock_level_report - white-box: concolic testing.

Start from one concrete input, record the path it takes, negate the last
decision on that path, solve for a new input and repeat (see
docs/research/R3_stock_level_report.md for each iteration).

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


class TestStockLevelReportConcolic(unittest.TestCase):

    # Concolic: iteration 0, expected "in stock"
    def test_iteration_0_seed_in_stock(self):
        self.assertEqual("in stock", status_for(20, 5, 50))

    # Concolic: iteration 1, expected "overstocked"
    def test_iteration_1_negate_s3_overstocked(self):
        self.assertEqual("overstocked", status_for(51, 5, 50))

    # Concolic: iteration 2, expected "low"
    def test_iteration_2_negate_s2_low(self):
        self.assertEqual("low", status_for(4, 5, 50))

    # Concolic: iteration 3, expected "out"
    def test_iteration_3_negate_s1_out(self):
        self.assertEqual("out", status_for(0, 5, 50))

    # Concolic: iteration 4, expected ValueError
    def test_iteration_4_negate_d2_unknown_category(self):
        with self.assertRaisesRegex(ValueError, "does not exist"):
            stock_level_report(make_store(), category="Garden")

    # Concolic: iteration 5, expected ValueError
    def test_iteration_5_negate_d1_unknown_group(self):
        with self.assertRaisesRegex(ValueError, "cannot group by"):
            stock_level_report(make_store(), group_by="supplier")

    # Concolic: iteration 6, expected []
    def test_iteration_6_negate_d3_archived(self):
        store = Store()
        store.products["TLS-0001"] = make_product("TLS-0001", 20,
                                                  status="archived")
        self.assertEqual([], stock_level_report(store))

    # Concolic: iteration 7, expected []
    def test_iteration_7_negate_d3_other_category(self):
        store = Store()
        store.categories["Tools"] = Category("Tools")
        store.categories["Paint"] = Category("Paint")
        store.products["TLS-0001"] = make_product("TLS-0001", 20)
        self.assertEqual([], stock_level_report(store, category="Paint"))

    # Concolic: iteration 8, expected one line for WH1 with 20 in stock
    def test_iteration_8_negate_d4_by_warehouse(self):
        store = Store()
        store.products["TLS-0001"] = make_product(
            "TLS-0001", 20, stock_by_warehouse={"WH1": 20})
        self.assertEqual(
            [{"warehouse": "WH1", "sku": "TLS-0001", "name": "TLS-0001",
              "quantity": 20, "status": "in stock"}],
            stock_level_report(store, "warehouse"))

    # Concolic: iteration 9, expected []
    def test_iteration_9_negate_warehouse_loop(self):
        store = Store()
        store.products["TLS-0001"] = make_product("TLS-0001", 20)
        self.assertEqual([], stock_level_report(store, "warehouse"))

    # Concolic: iteration 10, expected []
    def test_iteration_10_negate_products_loop(self):
        self.assertEqual([], stock_level_report(Store()))


if __name__ == "__main__":
    unittest.main()
