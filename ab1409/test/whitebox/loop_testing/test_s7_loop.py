import unittest

from stock_control.models import ProductSupplier
from ab1409.test.s7_fixtures import make_store
from stock_control.purchasing.reorder import suggest_reorder


class TestS7Loop(unittest.TestCase):
    """Test iteration through supplier links during reorder suggestions."""

    def test_matching_link_after_unrelated_links_is_found(self):
        store = make_store()
        store.product_suppliers.insert(
            0, ProductSupplier("OTHER-1", "OTHER", 3.0, 2, 5)
        )
        store.product_suppliers.insert(
            1, ProductSupplier("OTHER-2", "OTHER2", 4.0, 3, 5)
        )

        result = suggest_reorder(store, "S7-001", 2)

        self.assertIsNotNone(result)
        self.assertEqual(result["supplier_id"], "SUP0001")

    def test_no_matching_supplier_link_returns_none(self):
        store = make_store()
        store.product_suppliers.clear()

        self.assertIsNone(suggest_reorder(store, "S7-001", 2))

    def test_matching_link_after_wrong_supplier_is_found(self):
        store = make_store()
        store.product_suppliers.insert(
            0, ProductSupplier("S7-001", "WRONG", 3.0, 2, 5)
        )

        result = suggest_reorder(store, "S7-001", 2)

        self.assertEqual(result["supplier_id"], "SUP0001")


if __name__ == "__main__":
    unittest.main()
