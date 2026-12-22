"""M6 check_expiry - white-box: concolic testing (9 iterations).

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m6_fixtures import transit_store as m6_transit_store
from stock_control.models import Batch, Product, Warehouse
from stock_control.movements.batches import check_expiry
from stock_control.store import Store


def make_store(use_by="2026-12-03", quantity=10, batch=True):
    store = Store()
    store.warehouses["MAIN"] = Warehouse("MAIN", "Main warehouse")
    store.products["MLK-0001"] = Product(
        "MLK-0001", "Milk", "Dairy", 1.2, quantity=10,
        stock_by_warehouse={"MAIN": 10})
    if batch:
        store.batches.append(Batch("B1", "MLK-0001", "MAIN", quantity,
                                   "2026-11-01", use_by))
    return store


def run(store, days=7, today="2026-11-30"):
    return check_expiry(store, today, days)


class TestCheckExpiryConcolic(unittest.TestCase):

    def test_iteration_0_seed_input(self):
        self.assertEqual(3, run(make_store())["expiring"][0]["days_left"])

    # Iteration 1, negate D6 after n days
    def test_iteration_1_negate_d6_after_n_days(self):
        self.assertEqual([], run(make_store("2026-12-10"))["expiring"])

    def test_iteration_2_negate_d5_already_passed(self):
        self.assertEqual("B1", run(make_store("2026-11-27"))
                         ["expired"][0]["batch_id"])

    def test_iteration_3_negate_d3_empty_batch(self):
        result = run(make_store("2026-11-27", quantity=0))
        self.assertEqual([], result["expired"])

    # Iteration 4, negate l1 entry no batches
    def test_iteration_4_negate_l1_entry_no_batches(self):
        self.assertEqual([], run(make_store(batch=False))["expiring"])

    # Reject iteration 5, negate D4 bad use by
    def test_iteration_5_negate_d4_bad_use_by(self):
        with self.assertRaises(ValueError):
            run(make_store("tomorrow"))

    # Reject iteration 6, negate D2 bad today
    def test_iteration_6_negate_d2_bad_today(self):
        with self.assertRaises(ValueError):
            run(make_store(), today="Monday")

    # Reject iteration 7, negate D1 bad days
    def test_iteration_7_negate_d1_bad_days(self):
        with self.assertRaises(ValueError):
            run(make_store(), days=0)


class TestCheckExpiryInTransitConcolic(unittest.TestCase):

    # Iteration 8, negate D3 so the batch is in transit
    def test_iteration_8_negate_d3_in_transit(self):
        store = m6_transit_store()
        before = store.batches[0].quantity
        result = check_expiry(store, "2026-11-30", 7)
        self.assertEqual(result["expired"], [])
        self.assertEqual(result["expiring"], [])
        self.assertEqual(store.batches[0].quantity, before)


if __name__ == "__main__":
    unittest.main()
