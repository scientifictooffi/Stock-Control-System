import unittest
from ab1409.test.s456_fixtures import make_store, PO_ID, SKU_A, DATE
from stock_control.purchasing.receiving import receive_against_po


class TestS5Conditions(unittest.TestCase):
    """Test class for s5 conditions."""
    def test_blank_warehouse_condition(self):
        """Test that blank warehouse condition."""
        store = make_store(status="sent")
        with self.assertRaises(ValueError):
            receive_against_po(store, PO_ID, {SKU_A: 1}, " ", DATE)

    def test_missing_product_condition(self):
        """Test that missing product condition."""
        store = make_store(status="sent")
        store.products.pop(SKU_A)
        with self.assertRaises(KeyError):
            receive_against_po(store, PO_ID, {SKU_A: 1}, "MAIN", DATE)


if __name__ == "__main__":
    unittest.main()
