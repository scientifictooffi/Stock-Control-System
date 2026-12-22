"""M3 adjust_stock - white-box: loop testing.

adjust_stock has no loop of its own: the product, warehouse and user
checks are dictionary lookups. What can grow is the number of other
products in the store and the number of movements already saved, so
each is tested with 0, 1, 2, m, n-1, n and n+1 (n = 6), like P6, P7
and P9.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m3_fixtures import MAIN_QTY, SKU, TODAY, make_store
from stock_control.models import Batch
from stock_control.models import Movement, Product
from stock_control.movements.adjustments import adjust_stock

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
        store.movements.append(Movement(f"MV{n + 1:04d}", SKU, "issue", 1,
                                        "MAIN", "2026-11-01"))
    return store


class TestAdjustStockStoreSize(unittest.TestCase):

    def other_products(self, count):
        store = store_with_products(count)
        self.assertEqual(adjust_stock(store, SKU, -2, "damaged", "MAIN",
                                      TODAY), MAIN_QTY - 2)
        for n in range(count):
            self.assertEqual(store.products[f"EXT-{n:04d}"].quantity, 1)

    def test_no_other_products(self):
        self.other_products(0)

    # One other product
    def test_one_other_product(self):
        self.other_products(1)

    # Two other products
    def test_two_other_products(self):
        self.other_products(2)

    def test_m_other_products(self):
        self.other_products(3)

    def test_n_minus_one_other_products(self):
        self.other_products(N - 1)

    # N other products
    def test_n_other_products(self):
        self.other_products(N)

    def test_n_plus_one_other_products(self):
        self.other_products(N + 1)


class TestAdjustStockMovementHistory(unittest.TestCase):

    def saved(self, count):
        store = store_with_movements(count)
        adjust_stock(store, SKU, -2, "lost", "MAIN", TODAY)
        self.assertEqual(len(store.movements), count + 1)
        self.assertEqual(store.movements[-1].movement_id,
                         f"MV{count + 1:04d}")

    # No movements
    def test_no_movements(self):
        self.saved(0)

    # One movement
    def test_one_movement(self):
        self.saved(1)

    # Two movements
    def test_two_movements(self):
        self.saved(2)

    def test_m_movements(self):
        self.saved(3)

    def test_n_minus_one_movements(self):
        self.saved(N - 1)

    # N movements
    def test_n_movements(self):
        self.saved(N)

    # N plus one movements
    def test_n_plus_one_movements(self):
        self.saved(N + 1)


class TestWriteOffBatchLoop(unittest.TestCase):
    """n = 6 batches of 1 item and 7 in stock; writing off k items runs
    the batch loop k times. n + 1 leaves the last item with no batch."""

    def left(self, k):
        store = make_store()
        store.products[SKU].quantity = 7
        store.products[SKU].stock_by_warehouse["MAIN"] = 7
        store.batches = [Batch(f"B{i}", SKU, "MAIN", 1, "2026-11-01", None)
                         for i in range(1, 7)]
        adjust_stock(store, SKU, -k, "lost", "MAIN", TODAY, "kim")
        return sum(b.quantity for b in store.batches)

    # 0 passes when there are no batches
    def test_zero_passes(self):
        store = make_store()
        adjust_stock(store, SKU, -3, "lost", "MAIN", TODAY)
        self.assertEqual(store.batches, [])

    def test_one_two_m_passes(self):
        for k in (1, 2, 3):
            with self.subTest(k=k):
                self.assertEqual(self.left(k), 6 - k)

    # n - 1, n and n + 1 passes
    def test_n_minus_one_n_and_n_plus_one(self):
        self.assertEqual(self.left(5), 1)
        self.assertEqual(self.left(6), 0)
        self.assertEqual(self.left(7), 0)


if __name__ == "__main__":
    unittest.main()
