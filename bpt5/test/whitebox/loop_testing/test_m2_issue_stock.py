"""M2 issue_stock - white-box: loop testing.

The loop takes stock from the batches, oldest use-by date first, and
stops when nothing is left to issue. The store has n = 6 batches of 1
item and 7 items in stock, so issuing k items runs the loop k times.
It is tested with 0 (no batches), 1, 2, m, n-1, n and n+1 passes; with
n+1 the last item has no batch.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m2_fixtures import (
    TODAY, add_hold, make_store as m2_store)
from stock_control.models import Batch, Product, Warehouse
from stock_control.movements.issuing import issue_stock
from stock_control.store import Store

N = 6
SKU = "PIP-0001"


def make_store(batches=N):
    store = Store()
    store.warehouses["MAIN"] = Warehouse("MAIN", "Main warehouse")
    store.products[SKU] = Product(SKU, "Copper pipe", "Plumbing", 9.99,
                                  quantity=N + 1,
                                  stock_by_warehouse={"MAIN": N + 1})
    for n in range(batches):
        store.batches.append(Batch(f"B{n + 1:04d}", SKU, "MAIN", 1,
                                   "2026-11-01", f"2026-12-{n + 10:02d}"))
    return store


class TestIssueStockLoop(unittest.TestCase):

    def passes(self, k):
        store = make_store()
        self.assertEqual(issue_stock(store, SKU, k, "MAIN", "2026-11-11"), k)
        used = [b.batch_id for b in store.batches if b.quantity == 0]
        self.assertEqual(used, [f"B{n + 1:04d}" for n in range(min(k, N))])
        reason = store.movements[-1].reason
        self.assertEqual("no batch:1" in reason, k > N)
        self.assertEqual(store.products[SKU].stock_by_warehouse["MAIN"],
                         N + 1 - k)

    def test_skip_loop(self):
        store = make_store(batches=0)
        issue_stock(store, SKU, 2, "MAIN", "2026-11-11")
        self.assertEqual(store.movements[-1].reason,
                         "issued from no batch:2")

    # Loop runs once
    def test_one_pass(self):
        self.passes(1)

    # Loop runs twice
    def test_two_passes(self):
        self.passes(2)

    def test_m_passes(self):
        self.passes(3)

    # Loop runs n-1 times
    def test_n_minus_one_passes(self):
        self.passes(N - 1)

    # Loop runs n times
    def test_n_passes(self):
        self.passes(N)

    def test_n_plus_one_passes(self):
        self.passes(N + 1)


class TestHoldLoop(unittest.TestCase):
    """Hold loop with 10 in stock, ask for 4, each hold is 1 item.

    n = 6 holds still leaves 4 free, so n + 1 = 7 holds is refused.
    """

    def issue_with_holds(self, holds):
        store = m2_store()
        for _ in range(holds):
            add_hold(store, 1)
        return issue_stock(store, SKU, 4, "MAIN", TODAY)

    # 0, 1, 2 and m = 3 passes are accepted
    def test_zero_one_two_m_passes(self):
        for holds in (0, 1, 2, 3):
            with self.subTest(holds=holds):
                self.assertEqual(self.issue_with_holds(holds), 4)

    def test_n_minus_one_and_n_passes(self):
        for holds in (5, 6):
            with self.subTest(holds=holds):
                self.assertEqual(self.issue_with_holds(holds), 4)

    # Reject n + 1 passes
    def test_n_plus_one_passes(self):
        with self.assertRaises(ValueError):
            self.issue_with_holds(7)


if __name__ == "__main__":
    unittest.main()
