"""M6 check_expiry - black-box: random testing (seeded).

Tools: unittest, coverage.py.
"""
import random
import unittest
from datetime import date, timedelta
from bpt5.test.m6_fixtures import snapshot
from stock_control.models import Batch, Product, Warehouse
from stock_control.movements.batches import check_expiry
from stock_control.store import Store

SEED = 7095
RUNS = 400
TODAY = date(2026, 11, 30)
SKUS = ["A-0001", "A-0002", "A-0003"]
BAD_DAYS = [0, -3, 2.5, "7", None, True]


def random_store(rng):
    store = Store()
    store.warehouses = {"MAIN": Warehouse("MAIN", "Main")}
    for sku in SKUS:
        store.products[sku] = Product(sku, sku, "Food", 1.0)
    for n in range(rng.randint(0, 8)):
        sku = rng.choice(SKUS)
        quantity = rng.choice([0, rng.randint(1, 20)])
        use_by = None
        if rng.random() < 0.85:
            use_by = (TODAY + timedelta(days=rng.randint(-20, 40))).isoformat()
        store.batches.append(Batch(f"B{n}", sku, "MAIN", quantity,
                                   "2026-11-01", use_by))
        product = store.products[sku]
        product.quantity += quantity
        product.stock_by_warehouse["MAIN"] = (
            product.stock_by_warehouse.get("MAIN", 0) + quantity)
    return store


class TestCheckExpiryRandom(unittest.TestCase):

    def expected(self, store, days):
        expiring, expired, removed = [], [], {}
        for batch in store.batches:
            if batch.quantity <= 0 or batch.use_by_date is None:
                continue
            left = (date.fromisoformat(batch.use_by_date) - TODAY).days
            if left < 0:
                expired.append(batch.batch_id)
                removed[batch.sku] = removed.get(batch.sku, 0) + batch.quantity
            elif left <= days:
                expiring.append(batch.batch_id)
        return sorted(expiring), sorted(expired), removed

    # Random batches follow the rules
    def test_random_batches_follow_the_rules(self):
        rng = random.Random(SEED)
        shown = marked = refused = 0
        for run in range(RUNS):
            store = random_store(rng)
            days = rng.randint(1, 30)
            if rng.random() < 0.1:
                days = rng.choice(BAD_DAYS)
            before = snapshot(store)
            with self.subTest(run=run, days=days):
                if not (type(days) is int and days > 0):
                    with self.assertRaises(ValueError):
                        check_expiry(store, TODAY.isoformat(), days)
                    self.assertEqual(store, before)
                    refused += 1
                    continue
                expiring, expired, removed = self.expected(store, days)
                result = check_expiry(store, TODAY.isoformat(), days)
                got = sorted(x["batch_id"] for x in result["expiring"])
                self.assertEqual(got, expiring)
                self.assertEqual(
                    sorted(x["batch_id"] for x in result["expired"]), expired)
                for sku in SKUS:
                    old = before.products[sku]
                    new = store.products[sku]
                    gone = removed.get(sku, 0)
                    self.assertEqual(new.quantity, old.quantity - gone)
                    self.assertGreaterEqual(
                        new.stock_by_warehouse.get("MAIN", 0), 0)
                for batch in store.batches:
                    if batch.batch_id in expired:
                        self.assertEqual(batch.quantity, 0)
                shown += len(expiring)
                marked += len(expired)
        self.assertGreater(shown, 100)
        self.assertGreater(marked, 100)
        self.assertGreater(refused, 10)


if __name__ == "__main__":
    unittest.main()
