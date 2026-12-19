"""R3 stock_level_report - white-box: loop testing (0, 1, 2 and many).

Loop 1: over the products. Loop 2 (group_by "warehouse"): over the
warehouses of one product.
R1 login and R2 check_permission have no loops.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r3_fixtures import make_product
from stock_control.reporting.reports import stock_level_report
from stock_control.store import Store


def store_with(count, warehouses=None):
    """Store with count products, each with 10 in the given warehouses."""
    store = Store()
    for number in range(1, count + 1):
        stock = {name: 10 for name in (warehouses or [])}
        store.products[f"TLS-{number:04d}"] = make_product(
            f"TLS-{number:04d}", 10 * len(stock) or 10,
            stock_by_warehouse=stock)
    return store


class TestStockLevelReportLoopTesting(unittest.TestCase):

    # products loop: 0 -> 0 lines, 1 -> 1, 2 -> 2, many (10) -> 10
    def test_products_loop(self):
        for count in (0, 1, 2, 10):
            self.assertEqual(count, len(stock_level_report(store_with(count))))

    # products loop, many: lines come out sorted by SKU
    def test_products_loop_sorted(self):
        store = store_with(3)
        store.products = dict(reversed(list(store.products.items())))
        self.assertEqual(["TLS-0001", "TLS-0002", "TLS-0003"],
                         [line["sku"] for line in stock_level_report(store)])

    # warehouse loop: 0 -> 0 lines, 1 -> 1, 2 -> 2, many (5) -> 5
    def test_warehouse_loop(self):
        for count in (0, 1, 2, 5):
            names = [f"WH{number}" for number in range(1, count + 1)]
            lines = stock_level_report(store_with(1, names), "warehouse")
            self.assertEqual(names, [line["warehouse"] for line in lines])

    # both loops: 2 products x 2 warehouses -> 4 lines
    def test_both_loops(self):
        lines = stock_level_report(store_with(2, ["WH1", "WH2"]),
                                   "warehouse")
        self.assertEqual(4, len(lines))


if __name__ == "__main__":
    unittest.main()
