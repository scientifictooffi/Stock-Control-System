"""M8 process_return - white-box: condition testing.

D1 product unknown, D2 warehouse unknown,
D3 quantity check and D4 bought check, each C1 or C2 or C3 with
C1 = not an int, C2 = a bool, C3 = not above 0,
D5 quantity > bought,
D6 C4 or C5 with C4 = condition not text, C5 = not good or damaged,
D7 sale date not valid, D8 return date not valid,
D9 days < 0, D10 days > 30, D11 condition is good.
C1 C2 C3: F F F accepted; F F T, F T F, F T T, T F F, T F T refused;
T T - cannot happen (a bool is always an int).
C4 C5: T - refused, F T refused, F F accepted.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m8_fixtures import give_back, make_store, stock


class TestProcessReturnConditionTesting(unittest.TestCase):

    def refused(self, **kwargs):
        with self.assertRaises(ValueError):
            give_back(make_store(), **kwargs)

    # D3 whole number above zero
    def test_d3_whole_number_above_zero(self):
        store = make_store()
        give_back(store, quantity=2)
        self.assertEqual(stock(store), 17)

    def test_d3_int_zero(self):
        self.refused(quantity=0)

    # D3 bool true, rejected
    def test_d3_bool_true(self):
        self.refused(quantity=True)

    def test_d3_bool_false(self):
        self.refused(quantity=False)

    # D3 positive float, rejected
    def test_d3_positive_float(self):
        self.refused(quantity=1.0)

    # D3 negative float, rejected
    def test_d3_negative_float(self):
        self.refused(quantity=-1.0)

    def test_d4_same_table_for_bought(self):
        self.refused(sold=0)
        self.refused(sold=True)
        self.refused(sold=2.0)

    # D5 is true and false
    def test_d5_true_and_false(self):
        self.refused(quantity=3, sold=2)
        store = make_store()
        give_back(store, quantity=2, sold=2)
        self.assertEqual(stock(store), 17)

    def test_d6_t_not_text(self):
        self.refused(condition=["good"])

    def test_d6_ft_text_not_allowed(self):
        self.refused(condition="faulty")

    # D6 conditions FF, allowed
    def test_d6_ff_allowed(self):
        store = make_store()
        give_back(store, condition="DAMAGED")
        self.assertEqual(stock(store), 15)

    def test_d9_d10_both_sides(self):
        self.refused(sale_date="2026-12-14")
        self.refused(sale_date="2026-11-12")
        store = make_store()
        give_back(store, sale_date="2026-11-13")
        self.assertEqual(stock(store), 16)

    # D11 good and damaged
    def test_d11_good_and_damaged(self):
        good = make_store()
        give_back(good, condition="good")
        damaged = make_store()
        give_back(damaged, condition="damaged")
        self.assertEqual((stock(good), stock(damaged)), (16, 15))

    # D1 D2 D7 D8 true, rejected
    def test_d1_d2_d7_d8_true(self):
        with self.assertRaises(KeyError):
            give_back(make_store(), sku="NOPE")
        self.refused(warehouse="EAST")
        self.refused(sale_date="today")
        self.refused(return_date="today")


if __name__ == "__main__":
    unittest.main()
