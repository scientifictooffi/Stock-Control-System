"""M5 reconcile_count - black-box: random testing (seeded).

Tools: unittest, coverage.py.
"""
import random
import unittest
from bpt5.test.m5_fixtures import TODAY, UNKNOWN_SKU, product, snapshot
from stock_control.models import Warehouse
from stock_control.movements.stocktake import reconcile_count
from stock_control.store import Store

SEED = 7095
RUNS = 500
SKUS = ["A-%04d" % n for n in range(1, 7)]
BAD_QUANTITIES = [-1, -20, 2.5, "7", None, True]


def random_store(rng):
    store = Store()
    store.warehouses = {"MAIN": Warehouse("MAIN", "Main"),
                        "NORTH": Warehouse("NORTH", "North")}
    for sku in SKUS:
        stock = {}
        if rng.random() < 0.8:
            stock["MAIN"] = rng.randint(0, 200)
        if rng.random() < 0.4:
            stock["NORTH"] = rng.randint(0, 200)
        store.products[sku] = product(sku, stock)
    return store


def random_count(rng, store):
    counted = {}
    for sku in rng.sample(SKUS, rng.randint(0, len(SKUS))):
        system = store.products[sku].stock_by_warehouse.get("MAIN", 0)
        counted[sku] = max(0, system + rng.randint(-6, 6))
    if rng.random() < 0.08:
        counted[UNKNOWN_SKU] = 1
    if counted and rng.random() < 0.08:
        counted[rng.choice(list(counted))] = rng.choice(BAD_QUANTITIES)
    return counted


def expected_error(store, counted, warehouse):
    if warehouse not in store.warehouses:
        return ValueError
    for sku, quantity in counted.items():
        if sku not in store.products:
            return KeyError
        if type(quantity) is not int or quantity < 0:
            return ValueError
    return None


class TestReconcileCountRandom(unittest.TestCase):

    def check_report(self, store, counted, result):
        self.assertEqual([line["sku"] for line in result["lines"]],
                         sorted(counted))
        for line in result["lines"]:
            system = store.products[line["sku"]].stock_by_warehouse.get(
                "MAIN", 0)
            difference = counted[line["sku"]] - system
            self.assertEqual(line["difference"], difference)
            if system == 0:
                ok = difference == 0
            else:
                ok = abs(difference) / system <= 0.02
            self.assertEqual(line["status"],
                             "accepted" if ok else "recount")
        self.assertEqual(result["recount"],
                         [x["sku"] for x in result["lines"]
                          if x["status"] == "recount"])
        expected_missing = [
            sku for sku in sorted(store.products)
            if "MAIN" in store.products[sku].stock_by_warehouse
            and sku not in counted]
        self.assertEqual(result["not_counted"], expected_missing)

    # Random counts follow the rules
    def test_random_counts_follow_the_rules(self):
        rng = random.Random(SEED)
        accepted = recount = refused = 0
        for run in range(RUNS):
            store = random_store(rng)
            counted = random_count(rng, store)
            warehouse = "MAIN" if rng.random() < 0.95 else "EAST"
            error = expected_error(store, counted, warehouse)
            before = snapshot(store)
            with self.subTest(run=run, counted=counted):
                if error is not None:
                    with self.assertRaises(error):
                        reconcile_count(store, counted, warehouse, TODAY)
                    refused += 1
                else:
                    result = reconcile_count(store, counted, warehouse,
                                             TODAY)
                    self.check_report(store, counted, result)
                    recount += len(result["recount"])
                    accepted += len(result["lines"]) - len(result["recount"])
                self.assertEqual(store, before)
        self.assertGreater(accepted, 100)
        self.assertGreater(recount, 100)
        self.assertGreater(refused, 20)


if __name__ == "__main__":
    unittest.main()
