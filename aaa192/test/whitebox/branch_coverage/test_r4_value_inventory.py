"""R4 value_inventory - white-box: branch coverage.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r4_fixtures import hammer_store, make_store
from stock_control.models import Batch
from stock_control.reporting.valuation import value_inventory


class TestValueInventoryBranchCoverage(unittest.TestCase):

    # method not in METHODS: True -> ValueError
    def test_method_refused(self):
        with self.assertRaises(ValueError):
            value_inventory(make_store(1), "FIFO")

    # quantity <= 0: True -> 0
    def test_zero_stock(self):
        self.assertEqual(0, value_inventory(make_store(0))["total"])

    # fifo: True, cost is None: False -> 70
    def test_fifo_batch_cost(self):
        self.assertEqual(70, value_inventory(hammer_store(), "fifo")["total"])

    # fifo: False, cost is None: True, received is None: True -> 50
    def test_average_no_batch_cost(self):
        store = make_store(10, 5.0, [(10, "2026-11-01", None, None)])
        self.assertEqual(50, value_inventory(store, "average")["total"])

    # sku matches: False, total_units == 0: True -> 50
    def test_average_other_product_batch(self):
        store = make_store(10, 5.0)
        store.batches.append(Batch("B0001", "TLS-0002", "WH1", 4,
                                   "2026-11-01", cost=9.0))
        self.assertEqual(50, value_inventory(store, "average")["total"])

    # received is None: False -> 60
    def test_average_received_quantity(self):
        self.assertEqual(60, value_inventory(hammer_store(), "average")
                         ["total"])


if __name__ == "__main__":
    unittest.main()
