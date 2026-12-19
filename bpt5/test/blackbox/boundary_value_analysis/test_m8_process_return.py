"""M8 process_return - black-box: boundary value analysis.

Tools: unittest, coverage.py.
"""
import unittest
from datetime import date, timedelta
from bpt5.test.m8_fixtures import give_back, make_store, stock


def returned_after(days):
    sale = (date(2026, 12, 13) - timedelta(days=days)).isoformat()
    store = make_store()
    give_back(store, sale_date=sale)
    return stock(store)


class TestProcessReturnBoundaryValues(unittest.TestCase):

    def refused_after(self, days):
        with self.assertRaises(ValueError):
            returned_after(days)

    def test_minus_one_day_is_refused(self):
        self.refused_after(-1)

    # Accept zero days
    def test_zero_days_is_accepted(self):
        self.assertEqual(returned_after(0), 16)

    # Accept one day
    def test_one_day_is_accepted(self):
        self.assertEqual(returned_after(1), 16)

    # Accept 29 days
    def test_29_days_is_accepted(self):
        self.assertEqual(returned_after(29), 16)

    def test_30_days_is_accepted(self):
        self.assertEqual(returned_after(30), 16)

    def test_31_days_is_refused(self):
        self.refused_after(31)

    # Random low days
    def test_random_low_days_is_refused(self):
        self.refused_after(-45)

    # Accept mid range days
    def test_mid_range_days_is_accepted(self):
        self.assertEqual(returned_after(15), 16)

    def test_random_high_days_is_refused(self):
        self.refused_after(400)

    # Reject quantity zero
    def test_quantity_zero_is_refused(self):
        with self.assertRaises(ValueError):
            give_back(make_store(), quantity=0, sold=5)

    # Accept quantity one
    def test_quantity_one_is_accepted(self):
        store = make_store()
        give_back(store, quantity=1, sold=5)
        self.assertEqual(stock(store), 16)

    # Accept quantity one below bought
    def test_quantity_one_below_bought_is_accepted(self):
        store = make_store()
        give_back(store, quantity=4, sold=5)
        self.assertEqual(stock(store), 19)

    def test_quantity_equal_to_bought_is_accepted(self):
        store = make_store()
        give_back(store, quantity=5, sold=5)
        self.assertEqual(stock(store), 20)

    def test_quantity_one_above_bought_is_refused(self):
        with self.assertRaises(ValueError):
            give_back(make_store(), quantity=6, sold=5)

    def test_random_high_quantity_is_refused(self):
        with self.assertRaises(ValueError):
            give_back(make_store(), quantity=900, sold=5)

    # Random low quantity
    def test_random_low_quantity_is_refused(self):
        with self.assertRaises(ValueError):
            give_back(make_store(), quantity=-20, sold=5)

    def test_mid_range_quantity_is_accepted(self):
        store = make_store()
        give_back(store, quantity=3, sold=5)
        self.assertEqual(stock(store), 18)

    # Reject bought zero
    def test_bought_zero_is_refused(self):
        with self.assertRaises(ValueError):
            give_back(make_store(), quantity=1, sold=0)

    # Accept bought one
    def test_bought_one_is_accepted(self):
        store = make_store()
        give_back(store, quantity=1, sold=1)
        self.assertEqual(stock(store), 16)


if __name__ == "__main__":
    unittest.main()
