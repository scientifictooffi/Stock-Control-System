"""M6 check_expiry - white-box: symbolic execution (9 leaves).

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m6_fixtures import transit_store as m6_transit_store
from stock_control.models import Batch, Product, Warehouse
from stock_control.movements.batches import check_expiry
from stock_control.store import Store


def make_store(use_by="2026-12-03", quantity=10, stock=10, batch=True):
    store = Store()
    store.warehouses["MAIN"] = Warehouse("MAIN", "Main warehouse")
    store.products["MLK-0001"] = Product(
        "MLK-0001", "Milk", "Dairy", 1.2, quantity=stock,
        stock_by_warehouse={"MAIN": stock})
    if batch:
        store.batches.append(Batch("B1", "MLK-0001", "MAIN", quantity,
                                   "2026-11-01", use_by))
    return store


def run(store, days=7, today="2026-11-30"):
    return check_expiry(store, today, days)


class TestCheckExpirySymbolicExecution(unittest.TestCase):

    # Leaf 1, days not valid, rejected
    def test_leaf_l1_pc_days_not_valid(self):
        with self.assertRaises(ValueError):
            run(make_store(), days=False)

    # Leaf 2, today not valid, rejected
    def test_leaf_l2_pc_today_not_valid(self):
        with self.assertRaises(ValueError):
            run(make_store(), today=None)

    def test_leaf_l3_pc_batch_skipped(self):
        result = run(make_store(use_by=None))
        self.assertEqual([], result["expiring"])

    # Leaf 4, use by not valid, rejected
    def test_leaf_l4_pc_use_by_not_valid(self):
        with self.assertRaises(ValueError):
            run(make_store(use_by="2026-11-31"))

    def test_leaf_l5_pc_expired_stock_covers(self):
        store = make_store(use_by="2026-11-29", stock=12)
        self.assertEqual("expired", run(store)["expired"][0]["status"])
        self.assertEqual(2, store.products["MLK-0001"].quantity)

    def test_leaf_l6_pc_expired_stock_short(self):
        store = make_store(use_by="2026-11-29", stock=3)
        run(store)
        self.assertEqual(0, store.products["MLK-0001"].quantity)
        self.assertEqual(3, store.movements[-1].quantity)

    def test_leaf_l7_pc_expiring(self):
        self.assertEqual(7, run(make_store(use_by="2026-12-07"))
                         ["expiring"][0]["days_left"])

    # Leaf 8, not shown
    def test_leaf_l8_pc_not_shown(self):
        result = run(make_store(use_by="2026-12-08"))
        self.assertEqual(([], []), (result["expiring"], result["expired"]))

    # Leaf 9, no batches
    def test_leaf_l9_pc_no_batches(self):
        result = run(make_store(batch=False))
        self.assertEqual(([], []), (result["expiring"], result["expired"]))


class TestCheckExpiryInTransitSymbolic(unittest.TestCase):

    # Leaf L3, WH not in WAREHOUSES so skipped
    def test_leaf_l3_in_transit(self):
        store = m6_transit_store()
        before = store.batches[0].quantity
        result = check_expiry(store, "2026-11-30", 7)
        self.assertEqual(result["expired"], [])
        self.assertEqual(result["expiring"], [])
        self.assertEqual(store.batches[0].quantity, before)


if __name__ == "__main__":
    unittest.main()
