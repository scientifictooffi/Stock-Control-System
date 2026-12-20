"""M7 reserve_stock - white-box: loop testing.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m7_fixtures import CHAIR, hold
from stock_control.models import Product, Reservation
from stock_control.store import Store

N = 6


def make_store(live=0, ended=0):
    store = Store()
    store.products[CHAIR] = Product(CHAIR, "Chair", "Furniture", 45.0,
                                    quantity=20)
    for n in range(live + ended):
        rid = f"RS{n + 1:04d}"
        expires = "2026-12-20" if n < live else "2026-12-05"
        store.reservations[rid] = Reservation(
            rid, CHAIR, 1, "Ann", "2026-12-01", expires)
    return store


class TestReserveStockLoopL1(unittest.TestCase):

    def passes(self, k):
        store = make_store(live=k)
        self.assertEqual(hold(store, quantity=20 - k).quantity, 20 - k)
        with self.assertRaises(ValueError):
            hold(store, quantity=1)

    # Loop is skipped
    def test_skip_loop(self):
        self.passes(0)

    # Loop runs once
    def test_one_pass(self):
        self.passes(1)

    def test_two_passes(self):
        self.passes(2)

    def test_m_passes(self):
        self.passes(3)

    def test_n_minus_one_passes(self):
        self.passes(N - 1)

    def test_n_passes(self):
        self.passes(N)

    # Loop runs n+1 times
    def test_n_plus_one_passes(self):
        self.passes(N + 1)


class TestReserveStockLoopL2(unittest.TestCase):

    def passes(self, k):
        store = make_store(live=1, ended=k)
        hold(store, quantity=19)
        statuses = [r.status for r in store.reservations.values()]
        self.assertEqual(statuses.count("expired"), k)
        self.assertEqual(statuses.count("active"), 2)

    # Loop is skipped
    def test_skip_loop(self):
        self.passes(0)

    def test_one_pass(self):
        self.passes(1)

    # Loop runs twice
    def test_two_passes(self):
        self.passes(2)

    # Loop runs m times
    def test_m_passes(self):
        self.passes(3)

    # Loop runs n-1 times
    def test_n_minus_one_passes(self):
        self.passes(N - 1)

    def test_n_passes(self):
        self.passes(N)

    # Loop runs n+1 times
    def test_n_plus_one_passes(self):
        self.passes(N + 1)


if __name__ == "__main__":
    unittest.main()
