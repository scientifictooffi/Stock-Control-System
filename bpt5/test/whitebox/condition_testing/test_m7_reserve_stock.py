"""M7 reserve_stock - white-box: condition testing.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m7_fixtures import (
    CHAIR, TABLE, TODAY, cancel, hold, simple_store)
from bpt5.test.m7_fixtures import expired_store
from stock_control.models import Product, Reservation
from stock_control.movements.reservations import reserve_stock


def two_product_store(sku, status):
    store = simple_store(10)
    store.products[TABLE] = Product(TABLE, "Table", "Furniture", 120.0,
                                    quantity=10)
    store.reservations["RS0001"] = Reservation(
        "RS0001", sku, 10, "Ann", "2026-12-01", "2026-12-20", status)
    return store


class TestReserveStockConditionTesting(unittest.TestCase):

    def test_d5_tt_not_active_and_ended(self):
        store = simple_store(10, [(2, "2026-12-01", "cancelled")])
        with self.assertRaises(ValueError):
            cancel(store, "RS0001")

    def test_d5_tf_not_active_still_live(self):
        store = simple_store(10, [(2, "2026-12-20", "expired")])
        with self.assertRaises(ValueError):
            cancel(store, "RS0001")

    # D5 conditions FT, active but ended, rejected
    def test_d5_ft_active_but_ended(self):
        store = simple_store(10, [(2, "2026-12-10", "active")])
        with self.assertRaises(ValueError):
            cancel(store, "RS0001")

    def test_d5_ff_active_and_live(self):
        store = simple_store(10, [(2, "2026-12-11", "active")])
        self.assertEqual(cancel(store, "RS0001").status, "cancelled")

    # D7 whole number above zero
    def test_d7_whole_number_above_zero(self):
        self.assertEqual(hold(simple_store(), quantity=3).quantity, 3)

    # D7 int not bool zero, rejected
    def test_d7_int_not_bool_zero(self):
        with self.assertRaises(ValueError):
            hold(simple_store(), quantity=0)

    # D7 bool true, rejected
    def test_d7_bool_true(self):
        with self.assertRaises(ValueError):
            hold(simple_store(), quantity=True)

    # D7 bool false, rejected
    def test_d7_bool_false(self):
        with self.assertRaises(ValueError):
            hold(simple_store(), quantity=False)

    # D7 positive float, rejected
    def test_d7_positive_float(self):
        with self.assertRaises(ValueError):
            hold(simple_store(), quantity=3.0)

    # D7 negative float, rejected
    def test_d7_negative_float(self):
        with self.assertRaises(ValueError):
            hold(simple_store(), quantity=-3.0)

    # D8 conditions T, not text, rejected
    def test_d8_t_not_text(self):
        with self.assertRaises(ValueError):
            hold(simple_store(), customer=["Eve"])

    def test_d8_ft_blank_text(self):
        with self.assertRaises(ValueError):
            hold(simple_store(), customer="\t")

    def test_d8_ff_named(self):
        self.assertEqual(hold(simple_store(), customer="Eve").customer,
                         "Eve")

    # D9 is true and false
    def test_d9_true_and_false(self):
        with self.assertRaises(ValueError):
            hold(simple_store(), hold_days=-1)
        self.assertEqual(hold(simple_store(), hold_days=1).expires_date,
                         "2026-12-11")

    def test_d10_tt_other_product_not_active(self):
        store = two_product_store(TABLE, "cancelled")
        self.assertEqual(hold(store, quantity=10).quantity, 10)

    # D10 conditions TF, other product active
    def test_d10_tf_other_product_active(self):
        store = two_product_store(TABLE, "active")
        self.assertEqual(hold(store, quantity=10).quantity, 10)

    # D10 conditions FT, same product not active
    def test_d10_ft_same_product_not_active(self):
        store = two_product_store(CHAIR, "cancelled")
        self.assertEqual(hold(store, quantity=10).quantity, 10)

    def test_d10_ff_same_product_active(self):
        store = two_product_store(CHAIR, "active")
        with self.assertRaises(ValueError):
            hold(store, quantity=1)

    def test_d11_true_and_false(self):
        ended = simple_store(10, [(10, "2026-12-10", "active")])
        self.assertEqual(hold(ended, quantity=10).quantity, 10)
        live = simple_store(10, [(10, "2026-12-11", "active")])
        with self.assertRaises(ValueError):
            hold(live, quantity=1)

    # D12 is true and false
    def test_d12_true_and_false(self):
        store = simple_store(10, [(4, "2026-12-20", "active")])
        with self.assertRaises(ValueError):
            hold(store, quantity=7)
        self.assertEqual(hold(store, quantity=6).quantity, 6)

    # D1 D3 D4 D6 true, rejected
    def test_d1_d3_d4_d6_true(self):
        store = simple_store()
        with self.assertRaises(ValueError):
            reserve_stock(store, CHAIR, 1, "Eve", TODAY, action="x")
        with self.assertRaises(KeyError):
            cancel(store, "RS0001")
        with self.assertRaises(KeyError):
            hold(store, "NOPE")


class TestExpiredBatchCondition(unittest.TestCase):
    """same product and quantity > 0 and has a use-by date and use-by
    before today"""

    def free_after(self, change):
        store = expired_store()
        change(store.batches[0])
        return reserve_stock(store, CHAIR, 10, "Eve", TODAY, 7)

    # Other product (F, -, -, -), not counted
    def test_other_product(self):
        self.assertEqual(self.free_after(
            lambda b: setattr(b, "sku", TABLE)).quantity, 10)

    def test_empty_batch_t_f(self):
        store = expired_store()
        store.batches[0].quantity = 0
        store.products[CHAIR].quantity = 6
        self.assertEqual(hold(store, quantity=6).quantity, 6)

    # No use-by date (T, T, F, -), not counted
    def test_no_use_by_t_t_f(self):
        self.assertEqual(self.free_after(
            lambda b: setattr(b, "use_by_date", None)).quantity, 10)

    def test_use_by_later_t_t_t_f(self):
        self.assertEqual(self.free_after(
            lambda b: setattr(b, "use_by_date", "2026-12-31")).quantity, 10)

    # All true, the expired batch is counted
    def test_all_true(self):
        with self.assertRaises(ValueError):
            self.free_after(lambda b: None)


if __name__ == "__main__":
    unittest.main()
