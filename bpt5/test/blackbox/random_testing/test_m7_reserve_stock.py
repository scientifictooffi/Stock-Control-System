"""M7 reserve_stock - black-box: random testing (seeded, 500 runs).

Tools: unittest, coverage.py.
"""
import random
import unittest
from datetime import date, timedelta
from bpt5.test.m7_fixtures import CHAIR, snapshot
from stock_control.models import Product, Reservation
from stock_control.movements.reservations import reserve_stock
from stock_control.store import Store

SEED = 7095
RUNS = 500
TODAY = date(2026, 12, 10)
STATUSES = ["active", "active", "active", "cancelled", "expired"]
BAD = [0, -2, 1.5, "3", None, True]


def random_store(rng):
    store = Store()
    stock = rng.randint(0, 30)
    store.products[CHAIR] = Product(CHAIR, "Chair", "Furniture", 45.0,
                                    quantity=stock,
                                    stock_by_warehouse={"MAIN": stock})
    for n in range(1, rng.randint(0, 6) + 1):
        rid = f"RS{n:04d}"
        expires = (TODAY + timedelta(days=rng.randint(-5, 10))).isoformat()
        store.reservations[rid] = Reservation(
            rid, CHAIR, rng.randint(1, 6), "Ann", "2026-12-01", expires,
            rng.choice(STATUSES))
    return store


def active_and_live(reservation):
    return (reservation.status == "active"
            and date.fromisoformat(reservation.expires_date) > TODAY)


class TestReserveStockRandom(unittest.TestCase):

    def check_create(self, store, rng):
        quantity = rng.randint(1, 20)
        days = rng.randint(1, 14)
        if rng.random() < 0.1:
            quantity = rng.choice(BAD)
        if rng.random() < 0.05:
            days = rng.choice(BAD)
        held = sum(r.quantity for r in store.reservations.values()
                   if active_and_live(r))
        free = store.products[CHAIR].quantity - held
        before = snapshot(store)
        valid = all(type(v) is int and v > 0 for v in (quantity, days))
        if not valid or quantity > free:
            with self.assertRaises(ValueError):
                reserve_stock(store, CHAIR, quantity, "Eve",
                              TODAY.isoformat(), days)
            self.assertEqual(store, before)
            return "refused"
        result = reserve_stock(store, CHAIR, quantity, "Eve",
                               TODAY.isoformat(), days)
        self.assertEqual(result.expires_date,
                         (TODAY + timedelta(days=days)).isoformat())
        live = sum(r.quantity for r in store.reservations.values()
                   if active_and_live(r))
        self.assertLessEqual(live, store.products[CHAIR].quantity)
        for r in store.reservations.values():
            if r.status == "active":
                self.assertGreater(date.fromisoformat(r.expires_date), TODAY)
        return "created"

    def check_cancel(self, store, rng):
        rid = rng.choice(list(store.reservations) + ["RS0099"])
        before = snapshot(store)
        target = store.reservations.get(rid)
        if target is None:
            with self.assertRaises(KeyError):
                reserve_stock(store, None, None, None, TODAY.isoformat(),
                              action="cancel", reservation_id=rid)
            return "refused"
        if not active_and_live(target):
            with self.assertRaises(ValueError):
                reserve_stock(store, None, None, None, TODAY.isoformat(),
                              action="cancel", reservation_id=rid)
            self.assertEqual(store, before)
            return "refused"
        reserve_stock(store, None, None, None, TODAY.isoformat(),
                      action="cancel", reservation_id=rid)
        self.assertEqual(store.reservations[rid].status, "cancelled")
        return "cancelled"

    # Random holds follow the rules
    def test_random_holds_follow_the_rules(self):
        rng = random.Random(SEED)
        counts = {"created": 0, "cancelled": 0, "refused": 0}
        for run in range(RUNS):
            store = random_store(rng)
            with self.subTest(run=run):
                if rng.random() < 0.7:
                    counts[self.check_create(store, rng)] += 1
                else:
                    counts[self.check_cancel(store, rng)] += 1
        self.assertGreater(counts["created"], 50)
        self.assertGreater(counts["cancelled"], 30)
        self.assertGreater(counts["refused"], 50)


if __name__ == "__main__":
    unittest.main()
