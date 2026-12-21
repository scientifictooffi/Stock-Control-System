import unittest
from ab1409.test.s7_fixtures import make_product, make_store
from stock_control.purchasing.reorder import suggest_reorder


class TestS7Paths(unittest.TestCase):
    """Test class for s7 paths."""
    def test_no_history_path(self):
        """Test that no history path."""
        self.assertIsNone(suggest_reorder(make_store(), "S7-001", None))

    def test_no_supplier_path(self):
        """Test that no supplier path."""
        product = make_product(preferred_supplier=None)
        self.assertIsNone(suggest_reorder(make_store(product), product.sku, 2))

    def test_stock_above_threshold_path(self):
        """Test that stock above threshold path."""
        self.assertIsNone(suggest_reorder(
            make_store(make_product(quantity=50)), "S7-001", 2))

    def test_valid_suggestion_path(self):
        """Test that valid suggestion path."""
        self.assertIsNotNone(suggest_reorder(make_store(), "S7-001", 2))


if __name__ == "__main__":
    unittest.main()
