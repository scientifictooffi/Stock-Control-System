import unittest
from ab1409.test.s456_fixtures import make_store, PO_ID, SKU_A, DATE
from stock_control.purchasing.receiving import receive_against_po


class TestS5CategoryPartition(unittest.TestCase):
    """Test class for s5 category partition."""
    def test_sent_known_sku_valid_quantity(self):
        """Test that sent known sku valid quantity."""
        self.assertEqual(receive_against_po(make_store(status="sent"), PO_ID, {SKU_A: 2}, "MAIN", DATE).status, "partially_received")

    def test_empty_received_map_rejected(self):
        """Test that empty received map rejected."""
        with self.assertRaises(ValueError):
            receive_against_po(make_store(status="sent"), PO_ID, {}, "MAIN", DATE)

    def test_unknown_warehouse_rejected(self):
        """Test that unknown warehouse rejected."""
        with self.assertRaises(KeyError):
            receive_against_po(make_store(status="sent"), PO_ID, {SKU_A: 1}, "UNKNOWN", DATE)

    def test_invalid_date_rejected(self):
        """Test that invalid date rejected."""
        with self.assertRaises(ValueError):
            receive_against_po(make_store(status="sent"), PO_ID, {SKU_A: 1}, "MAIN", "not-a-date")
