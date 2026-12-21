"""R4 value_inventory - white-box: loop testing (0, 1, 2 and many)."""
import unittest

from aaa192.test.r4_fixtures import make_store
from stock_control.models import Product
from stock_control.reporting.valuation import value_inventory
from stock_control.store import Store

ONE = [(10, "2026-11-01", 4.0, 10)]
TWO = [(10, "2026-11-01", 4.0, 10), (10, "2026-11-10", 6.0, 10)]
MANY = [(10, "2026-11-01", 4.0, 10), (10, "2026-11-10", 6.0, 10),
        (10, "2026-11-20", 8.0, 10)]


class TestValueInventoryLoopTesting(unittest.TestCase):

    # products loop: 0 -> 0 lines, 1 -> 1, many -> 3
    def test_products_loop(self):
        self.assertEqual([], value_inventory(Store())["lines"])
        store = make_store(2, 5.0)
        self.assertEqual(1, len(value_inventory(store)["lines"]))
        store.products["TLS-0002"] = Product("TLS-0002", "Saw", "Tools", 20.0)
        store.products["TLS-0003"] = Product("TLS-0003", "Drill", "Tools",
                                             50.0)
        self.assertEqual(3, len(value_inventory(store)["lines"]))

    # fifo loop: 0 -> 50, 1 -> 40, many -> 10 x 8 + 5 x 6 = 110
    def test_fifo_loop(self):
        self.assertEqual(50, value_inventory(make_store(10), "fifo")["total"])
        self.assertEqual(40, value_inventory(make_store(10, 5.0, ONE), "fifo")
                         ["total"])
        self.assertEqual(110, value_inventory(make_store(15, 5.0, MANY),
                                              "fifo")["total"])

    # average loop: 0 -> 50, 1 -> 40, many -> 15 x 6 = 90
    def test_average_loop(self):
        self.assertEqual(50, value_inventory(make_store(10))["total"])
        self.assertEqual(40, value_inventory(make_store(10, 5.0, ONE))
                         ["total"])
        self.assertEqual(90, value_inventory(make_store(15, 5.0, MANY))
                         ["total"])

    # products loop, two passes: 2 products -> 2 lines
    def test_products_loop_two_passes(self):
        store = make_store(2, 5.0)
        store.products["TLS-0002"] = Product("TLS-0002", "Saw", "Tools", 20.0)
        self.assertEqual(2, len(value_inventory(store)["lines"]))

    # fifo loop, two passes: 10 x 6 + 5 x 4 = 80
    def test_fifo_loop_two_passes(self):
        self.assertEqual(80, value_inventory(make_store(15, 5.0, TWO), "fifo")
                         ["total"])

    # average loop, two passes: 15 x 5 = 75
    def test_average_loop_two_passes(self):
        self.assertEqual(75, value_inventory(make_store(15, 5.0, TWO))
                         ["total"])


if __name__ == "__main__":
    unittest.main()
