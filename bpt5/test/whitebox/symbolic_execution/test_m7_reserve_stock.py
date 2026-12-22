"""M7 reserve_stock - white-box: symbolic execution (11 leaves).

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m7_fixtures import expired_store as m7_expired_store
from stock_control.movements.reservations import _whole_above_zero
from stock_control.models import Product, Reservation
from stock_control.movements.reservations import reserve_stock
from stock_control.store import Store


def make_store(holds=()):
    store = Store()
    store.products["CHR-0001"] = Product("CHR-0001", "Chair", "Furniture",
                                         45.0, quantity=10)
    for n, (quantity, expires, status) in enumerate(holds, 1):
        rid = f"RS{n:04d}"
        store.reservations[rid] = Reservation(
            rid, "CHR-0001", quantity, "Ann", "2026-12-01", expires, status)
    return store


def create(store, quantity=2, customer="Eve", hold_days=7,
           today="2026-12-10", sku="CHR-0001", action="create"):
    return reserve_stock(store, sku, quantity, customer, today, hold_days,
                         action)


def cancel(store, rid="RS0001"):
    return reserve_stock(store, None, None, None, "2026-12-10",
                         action="cancel", reservation_id=rid)


class TestReserveStockSymbolicExecution(unittest.TestCase):

    def test_leaf_l1_pc_bad_action(self):
        with self.assertRaises(ValueError):
            create(make_store(), action=None)

    def test_leaf_l2_pc_bad_today(self):
        with self.assertRaises(ValueError):
            create(make_store(), today=None)

    # Leaf 3, unknown reservation, rejected
    def test_leaf_l3_pc_unknown_reservation(self):
        with self.assertRaises(KeyError):
            cancel(make_store())

    def test_leaf_l4_pc_cannot_cancel(self):
        with self.assertRaises(ValueError):
            cancel(make_store([(2, "2026-12-10", "active")]))

    # Leaf 5, cancelled
    def test_leaf_l5_pc_cancelled(self):
        store = make_store([(2, "2026-12-11", "active")])
        self.assertEqual("cancelled", cancel(store).status)

    # Leaf 6, unknown product, rejected
    def test_leaf_l6_pc_unknown_product(self):
        with self.assertRaises(KeyError):
            create(make_store(), sku="NOPE")

    # Leaf 7, bad quantity, rejected
    def test_leaf_l7_pc_bad_quantity(self):
        with self.assertRaises(ValueError):
            create(make_store(), quantity=-1)

    # Leaf 8, bad customer, rejected
    def test_leaf_l8_pc_bad_customer(self):
        with self.assertRaises(ValueError):
            create(make_store(), customer="")

    def test_leaf_l9_pc_bad_hold_days(self):
        with self.assertRaises(ValueError):
            create(make_store(), hold_days=True)

    # Leaf 10, not enough free, rejected
    def test_leaf_l10_pc_not_enough_free(self):
        with self.assertRaises(ValueError):
            create(make_store([(9, "2026-12-11", "active")]), quantity=2)

    # Leaf 11, created
    def test_leaf_l11_pc_created(self):
        store = make_store([(9, "2026-12-10", "active"),
                            (5, "2026-12-11", "cancelled")])
        reservation = create(store, quantity=10)
        self.assertEqual(("RS0003", "2026-12-17"),
                         (reservation.reservation_id,
                          reservation.expires_date))
        self.assertEqual("expired", store.reservations["RS0001"].status)


class TestReserveSymbolicExpired(unittest.TestCase):

    # PC is QTY > S - held - expired, 7 > 10 - 0 - 4
    def test_leaf_l10_expired_stock(self):
        with self.assertRaises(ValueError):
            reserve_stock(m7_expired_store(), "CHR-0001", 7, "Eve",
                          "2026-12-10", 7)

    def test_leaf_l11_fits_good_stock(self):
        hold_ = reserve_stock(m7_expired_store(), "CHR-0001", 6, "Eve",
                              "2026-12-10", 7)
        self.assertEqual(hold_.quantity, 6)


class TestWholeAboveZeroSymbolic(unittest.TestCase):

    def check(self, value, expected):
        self.assertIs(_whole_above_zero(value), expected)

    # Leaf L1, not an int
    def test_leaf_l1_not_int(self):
        self.check(2.5, False)

    def test_leaf_l2_bool(self):
        self.check(True, False)

    # Leaf L3, whole number above 0
    def test_leaf_l3_above_zero(self):
        self.check(1, True)

    def test_leaf_l4_zero_or_below(self):
        self.check(0, False)
        self.check(-1, False)


if __name__ == "__main__":
    unittest.main()
