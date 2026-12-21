"""R4 value_inventory - white-box: path coverage.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r4_fixtures import hammer_store, make_store
from stock_control.reporting.valuation import value_inventory
from stock_control.store import Store


class TestValueInventoryPathCoverage(unittest.TestCase):

    # P1: wrong method -> ValueError
    def test_p1_wrong_method(self):
        with self.assertRaises(ValueError):
            value_inventory(Store(), "")

    # P2: no products -> empty
    def test_p2_no_products(self):
        self.assertEqual({"method": "average", "lines": [], "total": 0},
                         value_inventory(Store()))

    # P3: zero stock -> 0
    def test_p3_zero_stock(self):
        self.assertEqual(0, value_inventory(make_store(0))["total"])

    # P4: fifo, stock covered by batches -> 70
    def test_p4_fifo_covered_by_batches(self):
        self.assertEqual(70, value_inventory(hammer_store(), "fifo")["total"])

    # P5: fifo, stock left over -> 10 x 7 + 5 x 5 = 95
    def test_p5_fifo_stock_left_over(self):
        store = make_store(15, 5.0, [(10, "2026-11-20", 7.0, 10)])
        self.assertEqual(95, value_inventory(store, "fifo")["total"])

    # P6: average, no batches -> 50
    def test_p6_average_no_batches(self):
        self.assertEqual(50, value_inventory(make_store(10), "average")
                         ["total"])

    # P7: average with batches -> 60
    def test_p7_average_with_batches(self):
        self.assertEqual(60, value_inventory(hammer_store(), "average")
                         ["total"])


if __name__ == "__main__":
    unittest.main()
