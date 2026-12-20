"""M6 check_expiry - white-box: loop testing.

Tools: unittest, coverage.py.
"""
import unittest
from datetime import date, timedelta
from stock_control.models import Batch, Product, Warehouse
from stock_control.movements.batches import check_expiry
from stock_control.store import Store

N = 6
TODAY = date(2026, 11, 30)


def make_store(expiring=0, expired=0):
    store = Store()
    store.warehouses["MAIN"] = Warehouse("MAIN", "Main warehouse")
    total = (expiring + expired) * 5
    store.products["MLK-0001"] = Product(
        "MLK-0001", "Milk", "Dairy", 1.2, quantity=total,
        stock_by_warehouse={"MAIN": total})
    for n in range(expiring):
        use_by = (TODAY + timedelta(days=n + 1)).isoformat()
        store.batches.append(Batch(f"E{n}", "MLK-0001", "MAIN", 5,
                                   "2026-11-01", use_by))
    for n in range(expired):
        use_by = (TODAY - timedelta(days=n + 1)).isoformat()
        store.batches.append(Batch(f"X{n}", "MLK-0001", "MAIN", 5,
                                   "2026-11-01", use_by))
    return store


class TestCheckExpiryLoopL1(unittest.TestCase):

    def passes(self, k):
        result = check_expiry(make_store(expiring=k), TODAY.isoformat(), 30)
        self.assertEqual(len(result["expiring"]), k)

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

    # Loop runs n-1 times
    def test_n_minus_one_passes(self):
        self.passes(N - 1)

    # Loop runs n times
    def test_n_passes(self):
        self.passes(N)

    def test_n_plus_one_passes(self):
        self.passes(N + 1)


class TestCheckExpiryLoopL2(unittest.TestCase):

    def passes(self, k):
        store = make_store(expiring=1, expired=k)
        result = check_expiry(store, TODAY.isoformat(), 30)
        self.assertEqual(len(result["expired"]), k)
        self.assertEqual(store.products["MLK-0001"].quantity, 5)
        self.assertEqual(
            len([m for m in store.movements if m.movement_type == "expired"]),
            k)

    def test_skip_loop(self):
        self.passes(0)

    # Loop runs once
    def test_one_pass(self):
        self.passes(1)

    # Loop runs twice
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


if __name__ == "__main__":
    unittest.main()
