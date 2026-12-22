"""M7 reserve_stock - white-box: loop testing.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m7_fixtures import CHAIR, hold
from stock_control.models import Batch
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


class TestExpiredBatchLoop(unittest.TestCase):
    """20 chairs, ask for 14, expired batches of 1 chair each.
    n = 6 expired batches still leaves 14 free, so n + 1 is refused."""

    def hold_with(self, expired):
        store = make_store()
        store.batches = [Batch(f"B{i}", CHAIR, "MAIN", 1, "2026-11-01",
                               "2026-12-01") for i in range(expired)]
        return hold(store, quantity=14)

    # 0, 1, 2 and m = 3 passes
    def test_zero_one_two_m_passes(self):
        for expired in (0, 1, 2, 3):
            with self.subTest(expired=expired):
                self.assertEqual(self.hold_with(expired).quantity, 14)

    def test_n_minus_one_and_n_passes(self):
        self.assertEqual(self.hold_with(5).quantity, 14)
        self.assertEqual(self.hold_with(6).quantity, 14)

    # Reject n + 1 passes
    def test_n_plus_one_passes(self):
        with self.assertRaises(ValueError):
            self.hold_with(7)


if __name__ == "__main__":
    unittest.main()
