"""R4 value_inventory - white-box: symbolic execution.

One test per leaf in docs/research/R4_valuation.md.
"""
import unittest

from aaa192.test.r4_fixtures import hammer_store, make_store
from stock_control.models import Batch
from stock_control.reporting.valuation import (
    _average_value, _batch_cost, _fifo_value, value_inventory)
from stock_control.store import Store


class TestValueInventorySymbolicExecution(unittest.TestCase):

    # V1: wrong method -> ValueError
    def test_leaf_v1(self):
        with self.assertRaises(ValueError):
            value_inventory(Store(), "lifo")

    # V2: no products -> empty
    def test_leaf_v2(self):
        self.assertEqual([], value_inventory(Store())["lines"])

    # V3: zero stock -> 0
    def test_leaf_v3(self):
        self.assertEqual(0, value_inventory(make_store(0))["total"])

    # V4: fifo -> 70
    def test_leaf_v4(self):
        self.assertEqual(70, value_inventory(hammer_store(), "fifo")["total"])

    # V5: average -> 60
    def test_leaf_v5(self):
        self.assertEqual(60, value_inventory(hammer_store(), "average")
                         ["total"])

    # C1: no cost -> 5, C2: cost 7 -> 7
    def test_leaf_c1_and_c2(self):
        store = make_store(10, 5.0)
        product = store.products["TLS-0001"]
        self.assertEqual(5.0, _batch_cost(
            Batch("B1", "TLS-0001", "WH1", 1, "2026-11-01"), product))
        self.assertEqual(7.0, _batch_cost(
            Batch("B2", "TLS-0001", "WH1", 1, "2026-11-01", cost=7.0),
            product))

    # F1: stock covered by batches -> 70
    def test_leaf_f1(self):
        store = hammer_store()
        self.assertEqual(70, _fifo_value(store, store.products["TLS-0001"]))

    # F2: stock left over -> 95
    def test_leaf_f2(self):
        store = make_store(15, 5.0, [(10, "2026-11-20", 7.0, 10)])
        self.assertEqual(95, _fifo_value(store, store.products["TLS-0001"]))

    # A1: no batches -> 50
    def test_leaf_a1(self):
        store = make_store(10, 5.0)
        self.assertEqual(50, _average_value(store,
                                            store.products["TLS-0001"]))

    # A2: batches -> 60
    def test_leaf_a2(self):
        store = hammer_store()
        self.assertEqual(60, _average_value(store,
                                            store.products["TLS-0001"]))


if __name__ == "__main__":
    unittest.main()
