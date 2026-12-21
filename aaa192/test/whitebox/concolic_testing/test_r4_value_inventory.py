"""R4 value_inventory - white-box: concolic testing.

One test per iteration It1-It9 in docs/research/R4_valuation.md.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r4_fixtures import hammer_store, make_store
from stock_control.models import Batch
from stock_control.reporting.valuation import value_inventory
from stock_control.store import Store


class TestValueInventoryConcolic(unittest.TestCase):

    # It1: "lifo" -> ValueError
    def test_it1_wrong_method(self):
        with self.assertRaises(ValueError):
            value_inventory(Store(), "lifo")

    # It2: empty store -> 0
    def test_it2_empty_store(self):
        self.assertEqual(0, value_inventory(Store(), "average")["total"])

    # It3: zero stock -> 0
    def test_it3_zero_stock(self):
        self.assertEqual(0, value_inventory(make_store(0))["total"])

    # It4: average, no batches -> 50
    def test_it4_average_no_batches(self):
        self.assertEqual(50, value_inventory(make_store(10))["total"])

    # It5: average, batches -> 60
    def test_it5_average_with_batches(self):
        self.assertEqual(60, value_inventory(hammer_store())["total"])

    # It6: no received, no cost -> 50
    def test_it6_no_received_no_cost(self):
        store = make_store(10, 5.0, [(10, "2026-11-01", None, None)])
        self.assertEqual(50, value_inventory(store)["total"])

    # It7: fifo -> 70
    def test_it7_fifo(self):
        self.assertEqual(70, value_inventory(hammer_store(), "fifo")["total"])

    # It8: fifo, stock left over -> 95
    def test_it8_fifo_stock_left_over(self):
        store = make_store(15, 5.0, [(10, "2026-11-20", 7.0, 10)])
        self.assertEqual(95, value_inventory(store, "fifo")["total"])

    # It9: batch of another product -> 50
    def test_it9_batch_for_another_product(self):
        store = make_store(10, 5.0)
        store.batches.append(Batch("B0001", "TLS-0002", "WH1", 4,
                                   "2026-11-01", cost=9.0))
        self.assertEqual(50, value_inventory(store)["total"])


if __name__ == "__main__":
    unittest.main()
