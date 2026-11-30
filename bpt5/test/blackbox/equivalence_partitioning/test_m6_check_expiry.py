import unittest
from bpt5.test.m6_fixtures import (
    BREAD, MILK, TODAY, ids, make_store, snapshot)
from stock_control.movements.batches import check_expiry
from stock_control.movements.issuing import issue_stock


class TestCheckExpiryEquivalencePartitioning(unittest.TestCase):

    def setUp(self):
        self.store = make_store()
        self.before = snapshot(self.store)

    def check(self, days=30, today=TODAY):
        return check_expiry(self.store, today, days)

    def assert_refused(self, days=30, today=TODAY):
        with self.assertRaises(ValueError):
            self.check(days, today)
        self.assertEqual(self.store, self.before)

    def test_batches_expiring_within_n_days_are_shown(self):
        self.assertEqual(ids(self.check(7)["expiring"]), ["B2", "B3"])

    def test_batch_after_n_days_is_not_shown(self):
        self.assertNotIn("B4", ids(self.check(30)["expiring"]))

    def test_days_left_is_reported(self):
        lines = self.check(7)["expiring"]
        self.assertEqual([x["days_left"] for x in lines], [0, 7])

    def test_expired_batch_is_marked(self):
        result = self.check()
        self.assertEqual(ids(result["expired"]), ["B1"])
        self.assertEqual(result["expired"][0]["status"], "expired")
        self.assertEqual(result["expired"][0]["days_left"], -2)

    def test_expired_stock_is_removed_from_sale(self):
        self.check()
        milk = self.store.products[MILK]
        self.assertEqual(milk.stock_by_warehouse["MAIN"], 20)
        self.assertEqual(milk.quantity, 30)
        self.assertEqual(self.store.batches[0].quantity, 0)

    def test_expired_items_cannot_be_sold(self):
        self.check()
        with self.assertRaises(ValueError):
            issue_stock(self.store, MILK, 21, "MAIN", TODAY)
        issue_stock(self.store, MILK, 20, "MAIN", TODAY)
        self.assertEqual(self.store.products[MILK].stock_by_warehouse["MAIN"],
                         0)

    def test_expiry_is_saved_in_history(self):
        self.check()
        movement = self.store.movements[-1]
        self.assertEqual(
            (movement.sku, movement.movement_type, movement.quantity,
             movement.warehouse, movement.date),
            (MILK, "expired", 10, "MAIN", TODAY))

    def test_batch_without_use_by_never_expires(self):
        result = self.check(1000)
        shown = ids(result["expiring"]) + ids(result["expired"])
        self.assertNotIn("B5", shown)
        self.assertEqual(self.store.products[BREAD].quantity, 5)

    def test_empty_batch_is_ignored(self):
        self.assertNotIn("B6", ids(self.check()["expired"]))

    def test_running_twice_removes_stock_once(self):
        self.check()
        self.assertEqual(self.check()["expired"], [])
        self.assertEqual(self.store.products[MILK].quantity, 30)

    def test_days_zero(self):
        self.assert_refused(0)

    def test_days_negative(self):
        self.assert_refused(-5)

    def test_days_float(self):
        self.assert_refused(7.5)

    def test_days_text(self):
        self.assert_refused("7")

    def test_days_bool(self):
        self.assert_refused(True)

    def test_today_not_a_date(self):
        self.assert_refused(today="30/11/2026")

    def test_use_by_not_a_date(self):
        self.store.batches[2].use_by_date = "next week"
        self.before = snapshot(self.store)
        self.assert_refused()


if __name__ == "__main__":
    unittest.main()
