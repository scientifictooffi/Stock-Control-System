"""M8 process_return - black-box: random testing (seeded, 500 runs).

Tools: unittest, coverage.py.
"""
import random
import unittest
from datetime import date, timedelta
from bpt5.test.m8_fixtures import DRILL, give_back, make_store, snapshot

SEED = 7095
RUNS = 500
TODAY = date(2026, 12, 13)
BAD = [0, -3, 2.5, "2", None, True]
CONDITIONS = ["good", "damaged", "Good", " DAMAGED ", "used", ""]


class TestProcessReturnRandom(unittest.TestCase):

    # Random returns follow the rules
    def test_random_returns_follow_the_rules(self):
        rng = random.Random(SEED)
        good = damaged = refused = 0
        for run in range(RUNS):
            sold = rng.randint(1, 10)
            quantity = rng.randint(1, 12)
            if rng.random() < 0.08:
                quantity = rng.choice(BAD)
            days = rng.randint(-5, 40)
            condition = rng.choice(CONDITIONS)
            warehouse = rng.choice(["MAIN", "MAIN", "NORTH", "EAST"])
            sale = (TODAY - timedelta(days=days)).isoformat()
            store = make_store()
            before = snapshot(store)
            ok = (type(quantity) is int and 0 < quantity <= sold
                  and 0 <= days <= 30 and warehouse != "EAST"
                  and condition.strip().lower() in ("good", "damaged"))
            with self.subTest(run=run):
                if not ok:
                    with self.assertRaises(ValueError):
                        give_back(store, quantity, sold, sale,
                                  TODAY.isoformat(), condition, warehouse)
                    self.assertEqual(store, before)
                    refused += 1
                    continue
                movement = give_back(store, quantity, sold, sale,
                                     TODAY.isoformat(), condition, warehouse)
                old = before.products[DRILL]
                new = store.products[DRILL]
                if condition.strip().lower() == "good":
                    self.assertEqual(new.quantity, old.quantity + quantity)
                    self.assertEqual(
                        new.stock_by_warehouse[warehouse],
                        old.stock_by_warehouse[warehouse] + quantity)
                    self.assertEqual(movement.movement_type, "IN")
                    good += 1
                else:
                    self.assertEqual(new, old)
                    self.assertEqual(movement.movement_type,
                                     "return damaged")
                    damaged += 1
        self.assertGreater(good, 20)
        self.assertGreater(damaged, 20)
        self.assertGreater(refused, 100)


if __name__ == "__main__":
    unittest.main()
