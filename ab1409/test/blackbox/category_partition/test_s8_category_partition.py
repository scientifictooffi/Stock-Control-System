import unittest
from ab1409.test.s8_fixtures import make_store
from stock_control.purchasing.selection import select_best_supplier


class TestS8Categories(unittest.TestCase):
    """Test class for s8 categories."""
    def test_mixed_supplier_statuses(self):
        """Test that mixed supplier statuses."""
        result = select_best_supplier(make_store(), "P1", 2)
        self.assertNotEqual(result["supplier"].supplier_id, "C")

    def test_no_links(self):
        """Test that no links."""
        store = make_store()
        store.product_suppliers.clear()
        with self.assertRaises(ValueError):
            select_best_supplier(store, "P1", 1)
