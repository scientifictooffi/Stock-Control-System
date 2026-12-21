import unittest

from ab1409.test.s8_fixtures import make_store
from stock_control.purchasing.selection import select_best_supplier


class TestS8Concolic(unittest.TestCase):
    """Boundary-flipping tests for supplier selection."""

    def test_quantity_boundary(self):
        """Test that quantity boundary."""
        store = make_store()
        with self.assertRaises(ValueError):
            select_best_supplier(store, "P1", 0)
        self.assertIsNotNone(select_best_supplier(store, "P1", 1))

    def test_missing_product_path(self):
        """Test that missing product path."""
        with self.assertRaises(KeyError):
            select_best_supplier(make_store(), "MISSING", 1)

    def test_no_candidate_path(self):
        """Test that no candidate path."""
        store = make_store()
        store.product_suppliers.clear()
        with self.assertRaises(ValueError):
            select_best_supplier(store, "P1", 1)


if __name__ == "__main__":
    unittest.main()
