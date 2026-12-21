import unittest

from ab1409.test.s7_fixtures import make_product, make_store
from stock_control.purchasing.reorder import suggest_reorder


class TestS7Concolic(unittest.TestCase):
    """Boundary-flipping tests for reorder suggestions."""

    def test_sales_history_boundary(self):
        """Test that sales history boundary."""
        self.assertIsNone(suggest_reorder(make_store(), "S7-001", None))
        self.assertIsNotNone(suggest_reorder(make_store(), "S7-001", 2))

    def test_stock_reorder_boundary(self):
        """Test that stock reorder boundary."""
        below = make_store(make_product(quantity=10))
        at = make_store(make_product(quantity=16))
        self.assertIsNotNone(suggest_reorder(below, "S7-001", 2))
        self.assertIsNone(suggest_reorder(at, "S7-001", 2))

    def test_capacity_boundary(self):
        """Test that capacity boundary."""
        store = make_store(make_product(quantity=99))
        self.assertIsNone(suggest_reorder(store, "S7-001", 2))


if __name__ == "__main__":
    unittest.main()

