"""M9 get_movements - white-box: loop testing.

The loop goes over every saved movement. It is tested with 0, 1, 2, m,
n-1, n and n+1 passes (n = 6), with and without a filter that keeps
only every second movement.

Tools: unittest, coverage.py.
"""
import unittest
from datetime import date, timedelta
from stock_control.models import Movement, Warehouse
from stock_control.movements.history import get_movements
from stock_control.store import Store

N = 6


def make_store(count):
    store = Store()
    store.warehouses["MAIN"] = Warehouse("MAIN", "Main warehouse")
    for n in range(count):
        sku = "DRL-0001" if n % 2 == 0 else "SAW-0001"
        day = (date(2026, 12, 1) + timedelta(days=n)).isoformat()
        store.movements.append(Movement(f"MV{n + 1:04d}", sku, "issue", 1,
                                        "MAIN", day))
    return store


class TestGetMovementsLoop(unittest.TestCase):

    def passes(self, k):
        store = make_store(k)
        if k == 0:
            with self.assertRaises(LookupError):
                get_movements(store)
            return
        found = get_movements(store)
        self.assertEqual([m.movement_id for m in found],
                         [f"MV{n:04d}" for n in range(k, 0, -1)])
        drills = get_movements(store, sku="DRL-0001")
        self.assertEqual(len(drills), (k + 1) // 2)

    def test_skip_loop(self):
        self.passes(0)

    # Loop runs once
    def test_one_pass(self):
        self.passes(1)

    def test_two_passes(self):
        self.passes(2)

    # Loop runs m times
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


if __name__ == "__main__":
    unittest.main()
