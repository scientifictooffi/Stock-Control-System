"""M9 get_movements - black-box: random testing (seeded, 500 runs).

Tools: unittest, coverage.py.
"""
import random
import unittest
from datetime import date, timedelta
from bpt5.test.m9_fixtures import snapshot
from stock_control.models import Movement, Warehouse
from stock_control.movements.history import get_movements
from stock_control.store import Store

SEED = 7095
RUNS = 500
FIRST = date(2026, 11, 1)
SKUS = ["A-0001", "A-0002", "A-0003"]
WAREHOUSES = ["MAIN", "NORTH"]
TYPES = ["receive", "issue", "adjust", "IN"]


def random_store(rng):
    store = Store()
    store.warehouses = {w: Warehouse(w, w) for w in WAREHOUSES}
    for n in range(rng.randint(0, 12)):
        day = "" if rng.random() < 0.1 else (
            FIRST + timedelta(days=rng.randint(0, 40))).isoformat()
        store.movements.append(Movement(
            f"MV{n + 1:04d}", rng.choice(SKUS), rng.choice(TYPES),
            rng.randint(1, 9), rng.choice(WAREHOUSES), day))
    return store


def maybe(rng, values):
    return rng.choice(values) if rng.random() < 0.4 else None


def random_day(rng):
    if rng.random() < 0.6:
        return None
    return (FIRST + timedelta(days=rng.randint(-5, 45))).isoformat()


class TestGetMovementsRandom(unittest.TestCase):

    def expected(self, store, sku, warehouse, kind, start, end):
        out = []
        for m in store.movements:
            if sku and m.sku != sku:
                continue
            if warehouse and m.warehouse != warehouse:
                continue
            if kind and m.movement_type.lower() != kind.lower():
                continue
            if (start or end) and not m.date:
                continue
            if start and m.date < start:
                continue
            if end and m.date > end:
                continue
            out.append(m)
        out.sort(key=lambda m: (m.date or "0000", m.movement_id),
                 reverse=True)
        return [m.movement_id for m in out]

    # Random filters follow the rules
    def test_random_filters_follow_the_rules(self):
        rng = random.Random(SEED)
        found = empty = refused = 0
        for run in range(RUNS):
            store = random_store(rng)
            sku = maybe(rng, SKUS)
            warehouse = maybe(rng, WAREHOUSES + ["EAST"])
            kind = maybe(rng, TYPES + ["in", " Issue "])
            start, end = random_day(rng), random_day(rng)
            before = snapshot(store)
            filters = dict(sku=sku, warehouse=warehouse, movement_type=kind,
                           start_date=start, end_date=end)
            with self.subTest(run=run, filters=filters):
                if warehouse == "EAST" or (start and end and start > end):
                    with self.assertRaises(ValueError):
                        get_movements(store, **filters)
                    refused += 1
                else:
                    kind_clean = kind.strip() if kind else None
                    want = self.expected(store, sku, warehouse, kind_clean,
                                         start, end)
                    if not want:
                        with self.assertRaises(LookupError):
                            get_movements(store, **filters)
                        empty += 1
                    else:
                        got = get_movements(store, **filters)
                        self.assertEqual([m.movement_id for m in got], want)
                        found += 1
                self.assertEqual(store, before)
        self.assertGreater(found, 100)
        self.assertGreater(empty, 50)
        self.assertGreater(refused, 30)


if __name__ == "__main__":
    unittest.main()
