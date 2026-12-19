"""M8 process_return - white-box: loop testing.

process_return has no loop of its own: the product and warehouse checks
are dictionary lookups. What can grow is the number of products in the
store and the number of movements already saved (the new movement id
comes after them), so each is tested with 0, 1, 2, m, n-1, n and n+1
(n = 6), like P6, P7 and P9.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m8_fixtures import DRILL, give_back, make_store
from stock_control.models import Movement, Product

N = 6


def store_with_products(count):
    store = make_store()
    for n in range(count):
        sku = f"EXT-{n:04d}"
        store.products[sku] = Product(sku, sku, "Tools", 1.0, quantity=1,
                                      stock_by_warehouse={"MAIN": 1})
    return store


def store_with_movements(count):
    store = make_store()
    for n in range(count):
        store.movements.append(Movement(f"MV{n + 1:04d}", DRILL, "issue", 1,
                                        "MAIN", "2026-12-01"))
    return store


class TestProcessReturnStoreSize(unittest.TestCase):

    def other_products(self, count):
        store = store_with_products(count)
        give_back(store)
        self.assertEqual(store.products[DRILL].quantity, 21)
        for n in range(count):
            self.assertEqual(store.products[f"EXT-{n:04d}"].quantity, 1)

    # No other products
    def test_no_other_products(self):
        self.other_products(0)

    def test_one_other_product(self):
        self.other_products(1)

    # Two other products
    def test_two_other_products(self):
        self.other_products(2)

    # M other products
    def test_m_other_products(self):
        self.other_products(3)

    # N minus one other products
    def test_n_minus_one_other_products(self):
        self.other_products(N - 1)

    # N other products
    def test_n_other_products(self):
        self.other_products(N)

    def test_n_plus_one_other_products(self):
        self.other_products(N + 1)


class TestProcessReturnHistorySize(unittest.TestCase):

    def saved_movements(self, count):
        store = store_with_movements(count)
        movement = give_back(store)
        self.assertEqual(movement.movement_id, f"MV{count + 1:04d}")
        self.assertEqual(len(store.movements), count + 1)

    def test_no_movements(self):
        self.saved_movements(0)

    # One movement
    def test_one_movement(self):
        self.saved_movements(1)

    # Two movements
    def test_two_movements(self):
        self.saved_movements(2)

    def test_m_movements(self):
        self.saved_movements(3)

    def test_n_minus_one_movements(self):
        self.saved_movements(N - 1)

    def test_n_movements(self):
        self.saved_movements(N)

    # N plus one movements
    def test_n_plus_one_movements(self):
        self.saved_movements(N + 1)


if __name__ == "__main__":
    unittest.main()
