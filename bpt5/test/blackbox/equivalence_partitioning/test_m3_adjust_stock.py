"""M3 adjust_stock - black-box: equivalence partitioning.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m3_fixtures import (
    DEAR_SKU, MAIN_QTY, SKU, TODAY, UNKNOWN_SKU, make_store, snapshot)
from bpt5.test.m3_fixtures import batch_left, batch_store
from stock_control.movements.adjustments import adjust_stock


class TestAdjustStockEquivalencePartitioning(unittest.TestCase):

    def setUp(self):
        self.store = make_store()
        self.before = snapshot(self.store)

    def assert_refused(self, error, *args):
        with self.assertRaises(error):
            adjust_stock(self.store, *args)
        self.assertEqual(self.store, self.before)

    # All rules pass
    def test_valid_class_all_rules_pass(self):
        self.assertEqual(
            adjust_stock(self.store, SKU, -2, "damaged", "MAIN", TODAY),
            MAIN_QTY - 2)
        self.assertEqual(self.store.products[SKU].quantity, MAIN_QTY - 2)

    def test_valid_class_lost(self):
        self.assertEqual(
            adjust_stock(self.store, SKU, -1, "lost", "MAIN", TODAY),
            MAIN_QTY - 1)

    def test_valid_class_count_error_adds_stock(self):
        self.assertEqual(
            adjust_stock(self.store, SKU, 3, "count error", "MAIN", TODAY),
            MAIN_QTY + 3)

    # Big change approved
    def test_valid_class_big_change_approved(self):
        self.assertEqual(
            adjust_stock(self.store, SKU, -20, "lost", "MAIN", TODAY, "kim"),
            MAIN_QTY - 20)

    # Saved in history
    def test_valid_class_saved_in_history(self):
        adjust_stock(self.store, SKU, -20, "damaged", "MAIN", TODAY, "kim",
                     "alex")
        movement = self.store.movements[-1]
        self.assertEqual(
            (movement.sku, movement.movement_type, movement.quantity,
             movement.warehouse, movement.date, movement.user,
             movement.reason),
            (SKU, "adjust", -20, "MAIN", TODAY, "alex",
             "damaged, approved by kim"))

    def test_unknown_product(self):
        self.assert_refused(KeyError, UNKNOWN_SKU, -1, "lost", "MAIN", TODAY)

    # Reject invalid reason stolen
    def test_invalid_reason_stolen(self):
        self.assert_refused(ValueError, SKU, -1, "stolen", "MAIN", TODAY)

    # Reject empty reason
    def test_empty_reason(self):
        self.assert_refused(ValueError, SKU, -1, "", "MAIN", TODAY)

    def test_change_zero(self):
        self.assert_refused(ValueError, SKU, 0, "lost", "MAIN", TODAY)

    def test_change_not_whole_number(self):
        self.assert_refused(ValueError, SKU, -1.5, "lost", "MAIN", TODAY)

    def test_change_not_int(self):
        self.assert_refused(ValueError, SKU, True, "count error", "MAIN",
                            TODAY)

    # Reject unknown warehouse
    def test_unknown_warehouse(self):
        self.assert_refused(ValueError, SKU, -1, "lost", "EAST", TODAY)

    def test_stock_below_zero(self):
        self.assert_refused(ValueError, SKU, -51, "lost", "MAIN", TODAY,
                            "kim")

    # Reject big change not approved
    def test_big_change_not_approved(self):
        self.assert_refused(ValueError, SKU, -20, "lost", "MAIN", TODAY)

    # Reject big value not approved
    def test_big_value_not_approved(self):
        self.assert_refused(ValueError, DEAR_SKU, -3, "damaged", "MAIN",
                            TODAY)

    # Reject approver not manager
    def test_approver_not_manager(self):
        self.assert_refused(ValueError, SKU, -20, "lost", "MAIN", TODAY,
                            "sam")

    # Reject approver inactive
    def test_approver_inactive(self):
        self.assert_refused(ValueError, SKU, -20, "lost", "MAIN", TODAY,
                            "lee")

    # Reject unknown approver
    def test_unknown_approver(self):
        self.assert_refused(ValueError, SKU, -20, "lost", "MAIN", TODAY,
                            "bob")


class TestAdjustBatchClasses(unittest.TestCase):
    def setUp(self):
        self.store = batch_store()

    # Accept, a write-off comes out of the oldest batch first
    def test_valid_class_write_off_takes_from_batch(self):
        adjust_stock(self.store, SKU, -5, "damaged", "MAIN", TODAY)
        self.assertEqual(batch_left(self.store), {"B1": 15, "B2": 30})

    def test_valid_class_found_stock_leaves_batches(self):
        adjust_stock(self.store, SKU, 5, "count error", "MAIN", TODAY)
        self.assertEqual(batch_left(self.store), {"B1": 20, "B2": 30})

    # Accept, writing off everything empties every batch
    def test_valid_class_write_off_all(self):
        adjust_stock(self.store, SKU, -MAIN_QTY, "lost", "MAIN", TODAY,
                     "kim")
        self.assertEqual(batch_left(self.store), {"B1": 0, "B2": 0})


if __name__ == "__main__":
    unittest.main()
