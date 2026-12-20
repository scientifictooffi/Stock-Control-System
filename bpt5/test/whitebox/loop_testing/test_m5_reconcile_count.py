"""M5 reconcile_count - white-box: loop testing.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m5_fixtures import TODAY, UNKNOWN_SKU, product
from stock_control.models import Warehouse
from stock_control.movements.stocktake import reconcile_count
from stock_control.store import Store


N = 5
SKUS = ["A-%04d" % i for i in range(1, N + 2)]


def make_store(size=N):
    store = Store()
    store.warehouses["MAIN"] = Warehouse("MAIN", "Main warehouse")
    for sku in SKUS[:size]:
        store.products[sku] = product(sku, {"MAIN": 10})
    return store


class TestReconcileCountLoopsL1L2(unittest.TestCase):

    def passes(self, k):
        counted = {sku: 10 for sku in SKUS[:k]}
        result = reconcile_count(make_store(), counted, "MAIN", TODAY)
        self.assertEqual(len(result["lines"]), k)
        self.assertEqual(len(result["not_counted"]), N - k)
        return result

    def test_skip_loop(self):
        self.passes(0)

    # Loop runs once
    def test_one_pass(self):
        self.passes(1)

    def test_two_passes(self):
        self.passes(2)

    def test_m_passes(self):
        self.passes(3)

    # Loop runs n-1 times
    def test_n_minus_one_passes(self):
        self.passes(N - 1)

    # Loop runs n times
    def test_n_passes(self):
        self.assertEqual(self.passes(N)["recount"], [])

    # Reject n plus one passes
    def test_n_plus_one_passes_is_refused(self):
        counted = {sku: 10 for sku in SKUS[:N]}
        counted[UNKNOWN_SKU] = 10
        with self.assertRaises(KeyError):
            reconcile_count(make_store(), counted, "MAIN", TODAY)

    def test_l1_stops_at_first_bad_item(self):
        counted = {SKUS[0]: 10, SKUS[1]: -1, UNKNOWN_SKU: 1}
        with self.assertRaises(ValueError):
            reconcile_count(make_store(), counted, "MAIN", TODAY)


class TestReconcileCountLoopL3(unittest.TestCase):

    def passes(self, size):
        result = reconcile_count(make_store(size), {}, "MAIN", TODAY)
        self.assertEqual(result["not_counted"], SKUS[:size])

    # Loop is skipped
    def test_skip_loop(self):
        self.passes(0)

    # Loop runs once
    def test_one_pass(self):
        self.passes(1)

    # Loop runs twice
    def test_two_passes(self):
        self.passes(2)

    # Loop runs m times
    def test_m_passes(self):
        self.passes(3)

    def test_n_minus_one_passes(self):
        self.passes(N - 1)

    # Loop runs n times
    def test_n_passes(self):
        self.passes(N)

    def test_n_plus_one_passes(self):
        self.passes(N + 1)


if __name__ == "__main__":
    unittest.main()
