"""M4 transfer_stock - white-box: loop testing.

transfer_stock has no loop of its own: the product, warehouse and
transfer checks are dictionary lookups. What can grow is the number of
transfers and movements already saved (the new transfer and movement ids
come after them), so each is tested with 0, 1, 2, m, n-1, n and n+1
(n = 6), like P6, P7 and P9.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m4_fixtures import MAIN_QTY, SKU, make_store, stock
from stock_control.models import Movement, Transfer
from stock_control.movements.transfers import transfer_stock

N = 6


def store_with_history(count):
    store = make_store()
    for n in range(count):
        store.transfers[f"TR{n + 1:04d}"] = Transfer(
            f"TR{n + 1:04d}", SKU, 1, "MAIN", "NORTH", "received")
        store.movements.append(Movement(f"MV{n + 1:04d}", SKU,
                                        "transfer out", 1, "MAIN",
                                        "2026-11-20"))
    return store


class TestTransferStockHistorySize(unittest.TestCase):

    def history(self, count):
        store = store_with_history(count)
        transfer = transfer_stock(store, SKU, 5, "MAIN", "NORTH")
        self.assertEqual(transfer.transfer_id, f"TR{count + 1:04d}")
        self.assertEqual(transfer.status, "pending")
        self.assertEqual(len(store.transfers), count + 1)
        self.assertEqual(store.movements[-1].movement_id,
                         f"MV{count + 1:04d}")
        self.assertEqual(stock(store, "MAIN"), MAIN_QTY - 5)

    # No history
    def test_no_history(self):
        self.history(0)

    def test_one_saved(self):
        self.history(1)

    # Two saved
    def test_two_saved(self):
        self.history(2)

    def test_m_saved(self):
        self.history(3)

    # N minus one saved
    def test_n_minus_one_saved(self):
        self.history(N - 1)

    def test_n_saved(self):
        self.history(N)

    # N plus one saved
    def test_n_plus_one_saved(self):
        self.history(N + 1)


if __name__ == "__main__":
    unittest.main()
