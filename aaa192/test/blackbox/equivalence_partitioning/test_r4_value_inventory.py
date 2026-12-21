"""R4 value_inventory - black-box: equivalence partitioning.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r4_fixtures import hammer_store, make_store
from stock_control.reporting.valuation import value_inventory


class TestValueInventoryEquivalencePartitioning(unittest.TestCase):

    # fifo (valid) -> 70
    def test_fifo(self):
        self.assertEqual(70, value_inventory(hammer_store(), "fifo")["total"])

    # average (valid, default) -> 60
    def test_average(self):
        self.assertEqual(60, value_inventory(hammer_store(), "average")
                         ["total"])
        self.assertEqual(60, value_inventory(hammer_store())["total"])

    # other method (invalid) -> ValueError
    def test_other_method(self):
        with self.assertRaises(ValueError):
            value_inventory(hammer_store(), "lifo")

    # zero stock -> 0
    def test_zero_stock(self):
        result = value_inventory(make_store(0), "fifo")
        self.assertEqual(0, result["lines"][0]["value"])

    # stock > 0 -> 4 x 2.5 = 10
    def test_stock_more_than_zero(self):
        result = value_inventory(make_store(4, 2.5))
        self.assertEqual([{"sku": "TLS-0001", "name": "Hammer",
                           "quantity": 4, "value": 10.0}], result["lines"])
        self.assertEqual(10.0, result["total"])


if __name__ == "__main__":
    unittest.main()
