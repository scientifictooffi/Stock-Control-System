"""M1 receive_stock - white-box: loop testing.

receive_stock has no loop of its own: the product and warehouse checks
are dictionary lookups. What can grow is the number of batches and
movements already saved (the new batch and movement ids come after them),
so each is tested with 0, 1, 2, m, n-1, n and n+1 (n = 6), like P6, P7
and P9.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m1_fixtures import ACTIVE_SKU, START_QTY, TODAY, make_store
from stock_control.models import Batch, Movement
from stock_control.movements.receiving import receive_stock

N = 6


def store_with_history(count):
    store = make_store()
    for n in range(count):
        store.batches.append(Batch(f"B{n + 1:04d}", ACTIVE_SKU, "MAIN", 1,
                                   "2026-11-01", None))
        store.movements.append(Movement(f"MV{n + 1:04d}", ACTIVE_SKU,
                                        "receive", 1, "MAIN", "2026-11-01"))
    return store


class TestReceiveStockHistorySize(unittest.TestCase):

    def history(self, count):
        store = store_with_history(count)
        total = receive_stock(store, ACTIVE_SKU, 5, "MAIN", TODAY)
        self.assertEqual(total, START_QTY + 5)
        self.assertEqual(len(store.batches), count + 1)
        self.assertEqual(store.batches[-1].batch_id, f"B{count + 1:04d}")
        self.assertEqual(store.movements[-1].movement_id,
                         f"MV{count + 1:04d}")
        self.assertEqual(store.movements[-1].reason,
                         f"delivery B{count + 1:04d}")

    # No history
    def test_no_history(self):
        self.history(0)

    def test_one_saved(self):
        self.history(1)

    # Two saved
    def test_two_saved(self):
        self.history(2)

    # M saved
    def test_m_saved(self):
        self.history(3)

    def test_n_minus_one_saved(self):
        self.history(N - 1)

    # N saved
    def test_n_saved(self):
        self.history(N)

    def test_n_plus_one_saved(self):
        self.history(N + 1)


if __name__ == "__main__":
    unittest.main()
