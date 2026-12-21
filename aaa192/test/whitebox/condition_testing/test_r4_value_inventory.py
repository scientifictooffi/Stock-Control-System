"""R4 value_inventory - white-box: condition testing.

A = method not in METHODS, B = quantity <= 0, C = method == "fifo",
D = batch.cost is None, E = received is None, F = total_units == 0,
G = batch.sku == product.sku

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r4_fixtures import hammer_store, make_store
from stock_control.models import Batch
from stock_control.reporting.valuation import value_inventory


class TestValueInventoryConditionTesting(unittest.TestCase):

    # 1. A = T -> ValueError
    def test_a_true(self):
        with self.assertRaises(ValueError):
            value_inventory(make_store(1), "lifo")

    # 2. A = F, B = T -> 0
    def test_a_false_b_true(self):
        self.assertEqual(0, value_inventory(make_store(0))["total"])

    # 3. B = F, C = T, D = F, G = T -> 70
    def test_c_true_d_false(self):
        self.assertEqual(70, value_inventory(hammer_store(), "fifo")["total"])

    # 4. C = F, D = T, E = T, F = F -> 50
    def test_c_false_d_true_e_true(self):
        store = make_store(10, 5.0, [(10, "2026-11-01", None, None)])
        self.assertEqual(50, value_inventory(store, "average")["total"])

    # 5. E = F -> 60
    def test_e_false(self):
        self.assertEqual(60, value_inventory(hammer_store(), "average")
                         ["total"])

    # 6. F = T -> 50
    def test_f_true(self):
        self.assertEqual(50, value_inventory(make_store(10), "average")
                         ["total"])

    # 7. G = F -> 50
    def test_g_false(self):
        store = make_store(10, 5.0)
        store.batches.append(Batch("B0001", "TLS-0002", "WH1", 4,
                                   "2026-11-01", cost=9.0))
        for method in ("fifo", "average"):
            self.assertEqual(50, value_inventory(store, method)["total"])


if __name__ == "__main__":
    unittest.main()
