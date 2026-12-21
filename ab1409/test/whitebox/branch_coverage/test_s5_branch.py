import unittest
from ab1409.test.s456_fixtures import make_store, PO_ID, SKU_A, DATE
from stock_control.purchasing.receiving import receive_against_po


class TestS5BranchCoverage(unittest.TestCase):
    """Test class for s5 branch coverage."""
    def test_partial_and_complete_branches(self):
        """Test that partial and complete branches."""
        self.assertEqual(receive_against_po(make_store(status="sent"), PO_ID, {SKU_A: 2}, "MAIN", DATE).status, "partially_received")
        self.assertEqual(receive_against_po(make_store(status="sent"), PO_ID, {SKU_A: 10}, "MAIN", DATE).status, "received")

    def test_valid_and_invalid_tolerance_branches(self):
        """Test that valid and invalid tolerance branches."""
        store = make_store(status="sent")
        store.purchase_orders[PO_ID].lines[0].quantity = 20
        self.assertEqual(receive_against_po(store, PO_ID, {SKU_A: 21}, "MAIN", DATE).status, "received")
        store = make_store(status="sent")
        store.purchase_orders[PO_ID].lines[0].quantity = 20
        with self.assertRaises(ValueError):
            receive_against_po(store, PO_ID, {SKU_A: 22}, "MAIN", DATE)
