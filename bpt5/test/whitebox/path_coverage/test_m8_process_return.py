"""M8 process_return - white-box: path coverage (12 paths).

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m8_fixtures import (
    DRILL, UNKNOWN_SKU, give_back, make_store, snapshot)


class TestProcessReturnPathCoverage(unittest.TestCase):

    def refused(self, error, words, **kwargs):
        store = make_store()
        before = snapshot(store)
        with self.assertRaises(error) as ctx:
            give_back(store, **kwargs)
        self.assertIn(words, str(ctx.exception))
        self.assertEqual(store, before)

    def test_path_1_unknown_product(self):
        self.refused(KeyError, "does not exist", sku=UNKNOWN_SKU)

    # Reject path 2, unknown warehouse
    def test_path_2_unknown_warehouse(self):
        self.refused(ValueError, "warehouse", warehouse="SOUTH")

    def test_path_3_bad_quantity(self):
        self.refused(ValueError, "quantity must", quantity=-4)

    # Reject path 4, bad bought
    def test_path_4_bad_bought(self):
        self.refused(ValueError, "quantity bought", sold=False)

    def test_path_5_more_than_bought(self):
        self.refused(ValueError, "only 1 were bought", quantity=2, sold=1)

    # Reject path 6, bad condition
    def test_path_6_bad_condition(self):
        self.refused(ValueError, "good or damaged", condition="")

    # Reject path 7, bad sale date
    def test_path_7_bad_sale_date(self):
        self.refused(ValueError, "sale date", sale_date="2026-02-30")

    # Reject path 8, bad return date
    def test_path_8_bad_return_date(self):
        self.refused(ValueError, "return date", return_date="13/12/2026")

    # Reject path 9, before sale
    def test_path_9_before_sale(self):
        self.refused(ValueError, "before the sale", sale_date="2027-01-01")

    # Reject path 10, after 30 days
    def test_path_10_after_30_days(self):
        self.refused(ValueError, "within 30 days", sale_date="2026-11-01")

    def test_path_11_good(self):
        store = make_store()
        movement = give_back(store, quantity=2, sold=2)
        self.assertEqual((movement.movement_type, movement.quantity),
                         ("IN", 2))
        self.assertEqual(store.products[DRILL].quantity, 22)

    def test_path_12_damaged(self):
        store = make_store()
        movement = give_back(store, condition="damaged")
        self.assertEqual(movement.movement_type, "return damaged")
        self.assertEqual(store.products[DRILL].quantity, 20)


if __name__ == "__main__":
    unittest.main()
