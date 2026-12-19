"""M8 process_return - black-box: equivalence partitioning.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m8_fixtures import (
    DRILL, TODAY, UNKNOWN_SKU, give_back, make_store, snapshot, stock)


class TestProcessReturnEquivalencePartitioning(unittest.TestCase):

    def setUp(self):
        self.store = make_store()
        self.before = snapshot(self.store)

    def assert_refused(self, error, **kwargs):
        with self.assertRaises(error):
            give_back(self.store, **kwargs)
        self.assertEqual(self.store, self.before)

    def test_good_items_go_back_into_stock(self):
        give_back(self.store, quantity=2, sold=3)
        self.assertEqual(stock(self.store), 17)
        self.assertEqual(self.store.products[DRILL].quantity, 22)

    # Good return is saved as stock in
    def test_good_return_is_saved_as_stock_in(self):
        movement = give_back(self.store, quantity=2, sold=3)
        self.assertEqual(
            (movement.sku, movement.movement_type, movement.quantity,
             movement.warehouse, movement.date, movement.user),
            (DRILL, "IN", 2, "MAIN", TODAY, "counter"))
        self.assertIs(self.store.movements[-1], movement)

    # Damaged items are kept aside
    def test_damaged_items_are_kept_aside(self):
        movement = give_back(self.store, condition="damaged")
        self.assertEqual(movement.movement_type, "return damaged")
        self.assertIn("kept aside", movement.reason)
        self.assertEqual(stock(self.store), 15)
        self.assertEqual(self.store.products[DRILL].quantity, 20)

    def test_return_within_30_days(self):
        movement = give_back(self.store, sale_date="2026-11-20")
        self.assertIn("23 days", movement.reason)

    # Return on the day of sale
    def test_return_on_the_day_of_sale(self):
        self.assertEqual(give_back(self.store, sale_date=TODAY).quantity, 1)

    # Return to other warehouse
    def test_return_to_other_warehouse(self):
        give_back(self.store, warehouse="NORTH")
        self.assertEqual(stock(self.store, "NORTH"), 6)

    def test_condition_ignores_case_and_spaces(self):
        give_back(self.store, condition=" Good ")
        self.assertEqual(stock(self.store), 16)

    # Reject after 30, days
    def test_after_30_days(self):
        self.assert_refused(ValueError, sale_date="2026-11-01")

    # Reject more than was bought
    def test_more_than_was_bought(self):
        self.assert_refused(ValueError, quantity=3, sold=2)

    def test_return_before_sale(self):
        self.assert_refused(ValueError, sale_date="2026-12-20")

    # Reject unknown product
    def test_unknown_product(self):
        self.assert_refused(KeyError, sku=UNKNOWN_SKU)

    def test_unknown_warehouse(self):
        self.assert_refused(ValueError, warehouse="EAST")

    def test_quantity_zero(self):
        self.assert_refused(ValueError, quantity=0)

    def test_quantity_not_whole(self):
        self.assert_refused(ValueError, quantity=1.5)

    def test_quantity_bool(self):
        self.assert_refused(ValueError, quantity=True)

    # Reject sold quantity negative
    def test_sold_quantity_negative(self):
        self.assert_refused(ValueError, sold=-2)

    # Reject condition unknown
    def test_condition_unknown(self):
        self.assert_refused(ValueError, condition="used")

    # Reject condition not text
    def test_condition_not_text(self):
        self.assert_refused(ValueError, condition=None)

    # Reject sale date not a date
    def test_sale_date_not_a_date(self):
        self.assert_refused(ValueError, sale_date="1st December")

    # Reject return date not a date
    def test_return_date_not_a_date(self):
        self.assert_refused(ValueError, return_date="2026/12/13")


if __name__ == "__main__":
    unittest.main()
