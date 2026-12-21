"""R3 stock_level_report - black-box: boundary value analysis (BVA).

The boundaries are the edges of each status: quantity 0 and 1, just
below / at the minimum, at / just above the maximum, and a maximum of 0
(no maximum set). Levels used: min_level 5, max_level 50.
Random values: one below the minimum, one mid-range, one above the
maximum.

Tools: unittest, coverage.py.
"""
import random
import unittest

from aaa192.test.r3_fixtures import make_product
from stock_control.models import Category
from stock_control.reporting.reports import stock_level_report
from stock_control.store import Store


def status_for(quantity, min_level=5, max_level=50):
    store = Store()
    store.categories["Tools"] = Category("Tools")
    store.products["TLS-0001"] = make_product(
        "TLS-0001", quantity, min_level, max_level)
    return stock_level_report(store)[0]["status"]


class TestStockLevelReportBoundaryValues(unittest.TestCase):

    # BVA: quantity zero is out, expected "out"
    def test_quantity_zero_is_out(self):
        self.assertEqual("out", status_for(0))

    # BVA: quantity one is low, expected "low"
    def test_quantity_one_is_low(self):
        self.assertEqual("low", status_for(1))

    # BVA: just below minimum is low, expected "low"
    def test_just_below_minimum_is_low(self):
        self.assertEqual("low", status_for(4))

    # BVA: at minimum is in stock, expected "in stock"
    def test_at_minimum_is_in_stock(self):
        self.assertEqual("in stock", status_for(5))

    # BVA: at maximum is in stock, expected "in stock"
    def test_at_maximum_is_in_stock(self):
        self.assertEqual("in stock", status_for(50))

    # BVA: just above maximum is overstocked, expected "overstocked"
    def test_just_above_maximum_is_overstocked(self):
        self.assertEqual("overstocked", status_for(51))

    # BVA: no maximum never overstocked, expected "in stock"
    def test_no_maximum_never_overstocked(self):
        self.assertEqual("in stock", status_for(10000, max_level=0))

    # BVA: minimum zero quantity one in stock, expected "in stock"
    def test_minimum_zero_quantity_one_in_stock(self):
        self.assertEqual("in stock", status_for(1, min_level=0))

    # BVA: random low value below the minimum (2 to 3), expected "low"
    def test_random_low_quantity_is_low(self):
        self.assertEqual("low", status_for(random.Random(1).randint(2, 3)))

    # BVA: random mid-range value (6 to 49), expected "in stock"
    def test_random_mid_quantity_is_in_stock(self):
        self.assertEqual("in stock",
                         status_for(random.Random(2).randint(6, 49)))

    # BVA: random high value above the maximum (52 to 1000), expected
    # "overstocked"
    def test_random_high_quantity_is_overstocked(self):
        self.assertEqual("overstocked",
                         status_for(random.Random(3).randint(52, 1000)))


if __name__ == "__main__":
    unittest.main()
