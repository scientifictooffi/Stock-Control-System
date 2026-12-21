import unittest
from ab1409.test.s3_fixtures import (
    ACME, BRICK_SKU, DELTA, PIPE_SKU, SUSPENDED_ID, TAP_SKU, TODAY,
    UNKNOWN_ID, make_store)
from stock_control.purchasing.orders import create_purchase_order


class TestCreatePurchaseOrderStatementCoverage(unittest.TestCase):

    """Test class for create purchase order statement coverage."""
    def setUp(self):
        self.store = make_store()

    def test_statement_raise_unknown_supplier(self):
        """Test that statement raise unknown supplier."""
        with self.assertRaises(KeyError):
            create_purchase_order(
                self.store, UNKNOWN_ID, [(PIPE_SKU, 5)], TODAY)

    def test_statement_raise_supplier_not_active(self):
        """Test that statement raise supplier not active."""
        with self.assertRaises(ValueError):
            create_purchase_order(
                self.store, SUSPENDED_ID, [(BRICK_SKU, 5)], TODAY)

    def test_statement_raise_no_items(self):
        """Test that statement raise no items."""
        with self.assertRaises(ValueError):
            create_purchase_order(self.store, DELTA, [], TODAY)

    def test_statement_raise_bad_date(self):
        """Test that statement raise bad date."""
        with self.assertRaises(ValueError):
            create_purchase_order(
                self.store, DELTA, [(PIPE_SKU, 1)], "2026-02-30")

    def test_statement_raise_item_not_a_pair(self):
        """Test that statement raise item not a pair."""
        with self.assertRaises(ValueError):
            create_purchase_order(self.store, DELTA, [PIPE_SKU], TODAY)

    def test_statement_raise_item_not_sold(self):
        """Test that statement raise item not sold."""
        with self.assertRaises(ValueError):
            create_purchase_order(
                self.store, ACME, [(BRICK_SKU, 5)], TODAY)

    def test_statement_raise_quantity(self):
        """Test that statement raise quantity."""
        with self.assertRaises(ValueError):
            create_purchase_order(
                self.store, DELTA, [(PIPE_SKU, 0)], TODAY)

    def test_statement_raise_duplicate_item(self):
        """Test that statement raise duplicate item."""
        with self.assertRaises(ValueError):
            create_purchase_order(
                self.store, DELTA, [(PIPE_SKU, 1), (PIPE_SKU, 1)], TODAY)

    def test_statement_raise_below_minimum(self):
        """Test that statement raise below minimum."""
        with self.assertRaises(ValueError):
            create_purchase_order(
                self.store, ACME, [(PIPE_SKU, 1)], TODAY)

    def test_statements_success_path(self):
        """Test that statements success path."""
        order = create_purchase_order(
            self.store, ACME, [(PIPE_SKU, 6), (TAP_SKU, 2)], TODAY)
        self.assertEqual(order.po_id, "PO0001")
        self.assertEqual(order.total_ex_vat, 71.00)
        self.assertEqual(order.total_inc_vat, 85.20)
        self.assertEqual(self.store.purchase_orders["PO0001"], order)


if __name__ == "__main__":
    unittest.main()
