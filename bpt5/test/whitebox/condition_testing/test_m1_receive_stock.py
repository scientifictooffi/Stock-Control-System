"""M1 receive_stock - white-box: condition testing.

D1 product is None. D2 product not active.
D3 C1 or C2 or C3: C1 = quantity not an int, C2 = quantity is a bool,
C3 = quantity <= 0. Rows (T, -, -), (F, T, -), (F, F, T), (F, F, F);
(T, T) cannot happen because a bool is always an int.
D4 warehouse unknown. D5 use-by date given. D6 use-by date < delivery date.
_parse_date: C4 or C5: C4 = not a date, C5 = not written as YYYY-MM-DD.
Rows (T, -), (F, T), (F, F).

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m1_fixtures import (
    ACTIVE_SKU, ARCHIVED_SKU, START_QTY, TODAY, UNKNOWN_SKU, make_store)
from stock_control.movements.receiving import receive_stock


class TestReceiveStockConditionTesting(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    def receive(self, sku=ACTIVE_SKU, quantity=5, warehouse="MAIN",
                day=TODAY, use_by=None):
        return receive_stock(self.store, sku, quantity, warehouse, day,
                             use_by)

    def test_d1_true_and_false(self):
        with self.assertRaises(KeyError):
            self.receive(sku=UNKNOWN_SKU)
        self.assertEqual(self.receive(), START_QTY + 5)

    # D2 is true, rejected
    def test_d2_true(self):
        with self.assertRaises(ValueError):
            self.receive(sku=ARCHIVED_SKU)

    # D3 conditions T, not int, rejected
    def test_d3_t_not_int(self):
        with self.assertRaises(ValueError):
            self.receive(quantity=1.0)

    def test_d3_ft_bool(self):
        with self.assertRaises(ValueError):
            self.receive(quantity=True)

    # D3 conditions FFT, not above zero, rejected
    def test_d3_fft_not_above_zero(self):
        for quantity in (0, -3):
            with self.assertRaises(ValueError):
                self.receive(quantity=quantity)

    def test_d3_fff_whole_above_zero(self):
        self.assertEqual(self.receive(quantity=1), START_QTY + 1)

    # D4 is true, rejected
    def test_d4_true(self):
        with self.assertRaises(ValueError):
            self.receive(warehouse="EAST")

    # D5 is false, D6 not checked
    def test_d5_false_d6_not_checked(self):
        self.receive()
        self.assertIsNone(self.store.batches[-1].use_by_date)

    def test_d5_true_d6_true(self):
        with self.assertRaises(ValueError):
            self.receive(use_by="2026-11-06")

    # D5 is true, D6 false
    def test_d5_true_d6_false(self):
        self.receive(use_by=TODAY)
        self.assertEqual(self.store.batches[-1].use_by_date, TODAY)

    def test_parse_t_not_a_date(self):
        with self.assertRaises(ValueError):
            self.receive(day="2026-02-30")

    # Reject parse ft not iso form
    def test_parse_ft_not_iso_form(self):
        with self.assertRaises(ValueError):
            self.receive(day="20261107")

    def test_parse_ff_valid(self):
        self.receive(day="2026-11-08")
        self.assertEqual(self.store.movements[-1].date, "2026-11-08")

    # Reject parse t no date given
    def test_parse_t_no_date_given(self):
        with self.assertRaises(ValueError):
            self.receive(day=None)


if __name__ == "__main__":
    unittest.main()
