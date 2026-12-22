"""M7 reserve_stock - black-box: equivalence partitioning.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m7_fixtures import (
    CHAIR, TABLE, TODAY, UNKNOWN_SKU, cancel, hold, make_store, snapshot)
from bpt5.test.m7_fixtures import expired_store
from stock_control.movements.reservations import reserve_stock


class TestReserveStockEquivalencePartitioning(unittest.TestCase):

    def setUp(self):
        self.store = make_store()
        self.before = snapshot(self.store)

    def assert_refused(self, error, call):
        with self.assertRaises(error):
            call()
        self.assertEqual(self.store, self.before)

    # Hold is created
    def test_hold_is_created(self):
        reservation = hold(self.store, quantity=2, customer="Eve")
        self.assertEqual(
            (reservation.reservation_id, reservation.sku,
             reservation.quantity, reservation.customer,
             reservation.created_date, reservation.status),
            ("RS0005", CHAIR, 2, "Eve", TODAY, "active"))
        self.assertIs(self.store.reservations["RS0005"], reservation)

    def test_free_stock_is_stock_minus_held(self):
        hold(self.store, quantity=7)
        with self.assertRaises(ValueError):
            hold(self.store, quantity=1)

    # Hold does not change stock
    def test_hold_does_not_change_stock(self):
        hold(self.store, quantity=2)
        self.assertEqual(self.store.products[CHAIR].quantity, 10)

    def test_hold_ends_after_x_days(self):
        self.assertEqual(hold(self.store, hold_days=3).expires_date,
                         "2026-12-13")

    # Default hold is seven days
    def test_default_hold_is_seven_days(self):
        reservation = reserve_stock(self.store, CHAIR, 1, "Eve", TODAY)
        self.assertEqual(reservation.expires_date, "2026-12-17")

    def test_ended_hold_no_longer_counts(self):
        hold(self.store, quantity=7)
        self.assertEqual(self.store.reservations["RS0002"].status, "expired")

    # Cancelled hold does not count
    def test_cancelled_hold_does_not_count(self):
        self.assertEqual(hold(self.store, quantity=7).quantity, 7)

    def test_other_products_holds_do_not_count(self):
        self.assertEqual(hold(self.store, TABLE, 3).quantity, 3)

    def test_customer_name_is_trimmed(self):
        self.assertEqual(hold(self.store, customer="  Eve ").customer, "Eve")

    def test_cancel_frees_the_stock(self):
        cancel(self.store, "RS0001")
        self.assertEqual(self.store.reservations["RS0001"].status,
                         "cancelled")
        self.assertEqual(hold(self.store, quantity=10).quantity, 10)

    def test_not_enough_free(self):
        self.assert_refused(ValueError, lambda: hold(self.store, quantity=8))

    # Reject unknown product
    def test_unknown_product(self):
        self.assert_refused(KeyError, lambda: hold(self.store, UNKNOWN_SKU))

    def test_quantity_zero(self):
        self.assert_refused(ValueError, lambda: hold(self.store, quantity=0))

    # Reject quantity negative
    def test_quantity_negative(self):
        self.assert_refused(ValueError, lambda: hold(self.store, quantity=-2))

    # Reject quantity float
    def test_quantity_float(self):
        self.assert_refused(ValueError,
                            lambda: hold(self.store, quantity=1.5))

    # Reject quantity bool
    def test_quantity_bool(self):
        self.assert_refused(ValueError,
                            lambda: hold(self.store, quantity=True))

    # Reject customer blank
    def test_customer_blank(self):
        self.assert_refused(ValueError,
                            lambda: hold(self.store, customer="   "))

    # Reject customer not text
    def test_customer_not_text(self):
        self.assert_refused(ValueError, lambda: hold(self.store, customer=5))

    # Reject hold days zero
    def test_hold_days_zero(self):
        self.assert_refused(ValueError, lambda: hold(self.store, hold_days=0))

    def test_hold_days_not_whole(self):
        self.assert_refused(ValueError,
                            lambda: hold(self.store, hold_days=2.5))

    # Reject today not a date
    def test_today_not_a_date(self):
        self.assert_refused(ValueError,
                            lambda: hold(self.store, today="10/12/2026"))

    # Reject unknown action
    def test_unknown_action(self):
        self.assert_refused(ValueError, lambda: reserve_stock(
            self.store, CHAIR, 1, "Eve", TODAY, action="extend"))

    def test_cancel_unknown_hold(self):
        self.assert_refused(KeyError, lambda: cancel(self.store, "RS0099"))

    # Reject cancel already cancelled
    def test_cancel_already_cancelled(self):
        self.assert_refused(ValueError, lambda: cancel(self.store, "RS0003"))

    # Reject cancel already ended
    def test_cancel_already_ended(self):
        self.assert_refused(ValueError, lambda: cancel(self.store, "RS0002"))


class TestExpiredStockClasses(unittest.TestCase):

    # Accept a hold that fits in the stock that is not expired
    def test_valid_class_hold_fits_good_stock(self):
        self.assertEqual(hold(expired_store(), quantity=6).quantity, 6)

    # Reject a hold that needs expired stock (M6)
    def test_invalid_class_hold_needs_expired_stock(self):
        store = expired_store()
        before = snapshot(store)
        with self.assertRaises(ValueError):
            hold(store, quantity=7)
        self.assertEqual(store, before)

    def test_invalid_class_only_expired_stock(self):
        with self.assertRaises(ValueError):
            hold(expired_store(expired=10), quantity=1)


if __name__ == "__main__":
    unittest.main()
