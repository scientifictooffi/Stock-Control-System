import unittest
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

    def test_iteration_1_negate_d6_after_n_days(self):
        self.assertEqual([], run(make_store("2026-12-10"))["expiring"])

    def test_iteration_2_negate_d5_already_passed(self):
        self.assertEqual("B1", run(make_store("2026-11-27"))
                         ["expired"][0]["batch_id"])

    def test_iteration_3_negate_d3_empty_batch(self):
        result = run(make_store("2026-11-27", quantity=0))
        self.assertEqual([], result["expired"])

    def test_iteration_4_negate_l1_entry_no_batches(self):
        self.assertEqual([], run(make_store(batch=False))["expiring"])

    def test_iteration_5_negate_d4_bad_use_by(self):
        with self.assertRaises(ValueError):
            run(make_store("tomorrow"))

    def test_iteration_6_negate_d2_bad_today(self):
        with self.assertRaises(ValueError):
            run(make_store(), today="Monday")

    def test_iteration_7_negate_d1_bad_days(self):
        with self.assertRaises(ValueError):
            run(make_store(), days=0)


if __name__ == "__main__":
    unittest.main()
