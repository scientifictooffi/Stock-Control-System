import unittest
from ab1409.test.s7_fixtures import make_product, make_store
from stock_control.purchasing.reorder import suggest_reorder


class TestS7CategoryPartition(unittest.TestCase):
    """Test class for s7 category partition."""
    def test_no_history_partition(self):
        """Test that no history partition."""
        self.assertIsNone(suggest_reorder(make_store(), "S7-001", None))

    def test_low_stock_with_history_partition(self):
        """Test that low stock with history partition."""
        self.assertIsNotNone(suggest_reorder(make_store(), "S7-001", 2))

    def test_stock_above_trigger_partition(self):
        """Test that stock above trigger partition."""
        self.assertIsNone(suggest_reorder(
            make_store(make_product(quantity=16)), "S7-001", 2))

    def test_missing_supplier_partition(self):
        """Test that missing supplier partition."""
        store = make_store()
        store.product_suppliers.clear()
        self.assertIsNone(suggest_reorder(store, "S7-001", 2))


if __name__ == "__main__":
    unittest.main()
