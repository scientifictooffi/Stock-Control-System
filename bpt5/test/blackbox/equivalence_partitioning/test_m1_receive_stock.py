"""M1 receive_stock - black-box: equivalence partitioning.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m1_fixtures import (
    ACTIVE_SKU, ARCHIVED_SKU, START_QTY, TODAY, UNKNOWN_SKU, make_store,
    snapshot)
from bpt5.test.m1_fixtures import ACTIVE_SKU as M1_SKU, make_store as m1_store
from stock_control.movements.issuing import issue_stock
from stock_control.reporting.valuation import value_inventory
from stock_control.movements.receiving import receive_stock


class TestReceiveStockValidClasses(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    # All rules pass
    def test_valid_class_all_rules_pass(self):
        result = receive_stock(self.store, ACTIVE_SKU, 10, "MAIN", TODAY)
        self.assertEqual(result, START_QTY + 10)

    def test_valid_class_future_use_by(self):
        result = receive_stock(
            self.store, ACTIVE_SKU, 10, "NORTH", TODAY, "2027-03-01")
        self.assertEqual(result, START_QTY + 10)
        self.assertEqual(self.store.batches[-1].use_by_date, "2027-03-01")

    # Saved in history
    def test_valid_class_saved_in_history(self):
        receive_stock(self.store, ACTIVE_SKU, 6, "NORTH", TODAY, user="alex")
        product = self.store.products[ACTIVE_SKU]
        self.assertEqual(product.stock_by_warehouse,
                         {"MAIN": START_QTY, "NORTH": 6})
        self.assertEqual(len(self.store.batches), 1)
        movement = self.store.movements[-1]
        self.assertEqual(
            (movement.sku, movement.movement_type, movement.quantity,
             movement.warehouse, movement.user),
            (ACTIVE_SKU, "receive", 6, "NORTH", "alex"))


class TestReceiveStockInvalidClasses(unittest.TestCase):

    def setUp(self):
        self.store = make_store()
        self.before = snapshot(self.store)

    def assert_refused(self, error, *args):
        with self.assertRaises(error):
            receive_stock(self.store, *args)
        self.assertEqual(self.store, self.before)

    def test_unknown_product(self):
        self.assert_refused(KeyError, UNKNOWN_SKU, 10, "MAIN", TODAY)

    # Reject archived product
    def test_archived_product(self):
        self.assert_refused(ValueError, ARCHIVED_SKU, 10, "MAIN", TODAY)

    # Reject quantity not positive
    def test_quantity_not_positive(self):
        self.assert_refused(ValueError, ACTIVE_SKU, -5, "MAIN", TODAY)

    def test_quantity_not_whole_number(self):
        self.assert_refused(ValueError, ACTIVE_SKU, 2.5, "MAIN", TODAY)

    # Reject unknown warehouse
    def test_unknown_warehouse(self):
        self.assert_refused(ValueError, ACTIVE_SKU, 10, "EAST", TODAY)

    def test_date_wrong_format(self):
        self.assert_refused(ValueError, ACTIVE_SKU, 10, "MAIN", "07/11/2026")

    # Reject date compact format
    def test_date_compact_format(self):
        self.assert_refused(ValueError, ACTIVE_SKU, 10, "MAIN", "20261107")

    # Reject use by in the past
    def test_use_by_in_the_past(self):
        self.assert_refused(
            ValueError, ACTIVE_SKU, 10, "MAIN", TODAY, "2026-10-01")

    def test_use_by_wrong_format(self):
        self.assert_refused(
            ValueError, ACTIVE_SKU, 10, "MAIN", TODAY, "next week")


class TestReceiveKeepsDeliveryCost(unittest.TestCase):

    # Accept, the batch keeps the cost and the amount that arrived
    def test_valid_class_batch_keeps_cost_and_amount(self):
        store = m1_store()
        receive_stock(store, M1_SKU, 10, "MAIN", "2026-11-07")
        batch = store.batches[-1]
        self.assertEqual((batch.cost, batch.received_quantity), (6.0, 10))

    def test_valid_class_fifo_and_average_can_differ(self):
        # 10 at 6 pounds, then the cost goes up to 8 and 10 more arrive
        store = m1_store()
        store.products[M1_SKU].quantity = 0
        store.products[M1_SKU].stock_by_warehouse = {}
        receive_stock(store, M1_SKU, 10, "MAIN", "2026-11-07")
        store.products[M1_SKU].cost = 8.0
        receive_stock(store, M1_SKU, 10, "MAIN", "2026-11-08")
        issue_stock(store, M1_SKU, 5, "MAIN", "2026-11-09")
        self.assertEqual(value_inventory(store, "fifo")["total"], 110.0)
        self.assertEqual(value_inventory(store, "average")["total"], 105.0)


if __name__ == "__main__":
    unittest.main()
