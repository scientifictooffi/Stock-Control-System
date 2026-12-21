import unittest
from ab1409.test.s8_fixtures import make_store
from stock_control.purchasing.selection import select_best_supplier


class TestS8Branches(unittest.TestCase):
    """Test class for s8 branches."""
    def test_missing_product_branch(self):
        """Test that missing product branch."""
        with self.assertRaises(KeyError):
            select_best_supplier(make_store(), "bad", 1)

    def test_no_candidate_branch(self):
        """Test that no candidate branch."""
        store = make_store()
        store.product_suppliers.clear()
        with self.assertRaises(ValueError):
            select_best_supplier(store, "P1", 1)
