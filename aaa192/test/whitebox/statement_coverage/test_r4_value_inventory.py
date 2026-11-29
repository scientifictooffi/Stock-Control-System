"""R4 value_inventory - white-box: statement coverage."""
import unittest

from aaa192.test.r4_fixtures import hammer_store, make_store
from stock_control.reporting.valuation import value_inventory


class TestValueInventoryStatementCoverage(unittest.TestCase):

    # wrong method -> ValueError
    def test_wrong_method(self):
        with self.assertRaises(ValueError):
            value_inventory(make_store(1), "lifo")

    # fifo, stock left after batch -> 60; zero stock -> 0
    def test_zero_stock_and_fifo(self):
        store = make_store(12, 5.0, [(10, "2026-11-01", None, None)])
        self.assertEqual(60, value_inventory(store, "fifo")["total"])
        self.assertEqual(0, value_inventory(make_store(0), "fifo")["total"])

    # average, one batch without received quantity -> 60
    def test_average_with_batches(self):
        store = hammer_store()
        store.batches[1].received_quantity = None
        self.assertEqual(60, value_inventory(store, "average")["total"])

    # average, no batches -> 50
    def test_average_without_batches(self):
        self.assertEqual(50, value_inventory(make_store(10))["total"])


if __name__ == "__main__":
    unittest.main()
