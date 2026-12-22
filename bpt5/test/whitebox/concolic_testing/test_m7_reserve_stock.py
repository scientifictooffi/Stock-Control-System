"""M7 reserve_stock - white-box: concolic testing (15 iterations).

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m7_fixtures import expired_store as m7_expired_store
from stock_control.movements.reservations import _whole_above_zero
from stock_control.models import Product, Reservation
from stock_control.movements.reservations import reserve_stock
from stock_control.store import Store


def make_store(expires="2026-12-12", status="active"):
    store = Store()
    store.products["CHR-0001"] = Product("CHR-0001", "Chair", "Furniture",
                                         45.0, quantity=10)
    if expires is not None:
        store.reservations["RS0001"] = Reservation(
            "RS0001", "CHR-0001", 3, "Ann", "2026-12-05", expires, status)
    return store


def create(store, quantity=2, customer="Eve", hold_days=7,
           today="2026-12-10", sku="CHR-0001", action="create"):
    return reserve_stock(store, sku, quantity, customer, today, hold_days,
                         action)


def cancel(store, rid="RS0001"):
    return reserve_stock(store, None, None, None, "2026-12-10",
                         action="cancel", reservation_id=rid)


class TestReserveStockConcolic(unittest.TestCase):

    # Iteration 0, seed input
    def test_iteration_0_seed_input(self):
        self.assertEqual("RS0002", create(make_store()).reservation_id)

    # Reject iteration 1, negate D12 not enough
    def test_iteration_1_negate_d12_not_enough(self):
        with self.assertRaises(ValueError):
            create(make_store(), quantity=8)

    # Iteration 2, negate D11 hold ended
    def test_iteration_2_negate_d11_hold_ended(self):
        store = make_store("2026-12-09")
        create(store, quantity=8)
        self.assertEqual("expired", store.reservations["RS0001"].status)

    # Iteration 3, negate D10 hold not active
    def test_iteration_3_negate_d10_hold_not_active(self):
        self.assertEqual(10, create(make_store(status="cancelled"),
                                    quantity=10).quantity)

    # Iteration 4, negate l1 entry no holds
    def test_iteration_4_negate_l1_entry_no_holds(self):
        self.assertEqual("RS0001", create(make_store(None)).reservation_id)

    def test_iteration_5_negate_d9_bad_hold_days(self):
        with self.assertRaises(ValueError):
            create(make_store(), hold_days=0)

    # Reject iteration 6, negate D8 bad customer
    def test_iteration_6_negate_d8_bad_customer(self):
        with self.assertRaises(ValueError):
            create(make_store(), customer="  ")

    # Reject iteration 7, negate D7 bad quantity
    def test_iteration_7_negate_d7_bad_quantity(self):
        with self.assertRaises(ValueError):
            create(make_store(), quantity=0)

    def test_iteration_8_negate_d6_unknown_product(self):
        with self.assertRaises(KeyError):
            create(make_store(), sku="NOPE")

    # Iteration 9, negate D3 cancel
    def test_iteration_9_negate_d3_cancel(self):
        self.assertEqual("cancelled", cancel(make_store()).status)

    def test_iteration_10_negate_d5_cannot_cancel(self):
        with self.assertRaises(ValueError):
            cancel(make_store(status="cancelled"))

    def test_iteration_11_negate_d4_unknown_reservation(self):
        with self.assertRaises(KeyError):
            cancel(make_store(), "RS0009")

    def test_iteration_12_negate_d2_bad_today(self):
        with self.assertRaises(ValueError):
            create(make_store(), today="Thursday")

    def test_iteration_13_negate_d1_bad_action(self):
        with self.assertRaises(ValueError):
            create(make_store(), action="delete")


class TestReserveConcolicExpired(unittest.TestCase):

    # Iteration 14, negate D13 so 4 chairs are expired
    def test_iteration_14_negate_d13_expired_batch(self):
        with self.assertRaises(ValueError):
            reserve_stock(m7_expired_store(), "CHR-0001", 10, "Eve",
                          "2026-12-10", 7)


class TestWholeAboveZeroConcolic(unittest.TestCase):

    def check(self, value, expected):
        self.assertIs(_whole_above_zero(value), expected)

    # Iteration 0, seed input
    def test_iteration_0_seed(self):
        self.check(3, True)

    def test_iteration_1_negate_d3_zero(self):
        self.check(0, False)

    # Iteration 2, negate D2 so the value is a bool
    def test_iteration_2_negate_d2_bool(self):
        self.check(True, False)

    # Iteration 3, negate D1 so the value is not an int
    def test_iteration_3_negate_d1_text(self):
        self.check("3", False)


if __name__ == "__main__":
    unittest.main()
