import unittest
from ab1409.test.s8_fixtures import make_store
from stock_control.models import ProductSupplier
from stock_control.purchasing.selection import select_best_supplier


class TestS8Conditions(unittest.TestCase):
    """Test class for s8 conditions."""
    def test_unrelated_product_supplier_link_is_skipped(self):
        """Test that unrelated product supplier link is skipped."""
        store = make_store()

        baseline = select_best_supplier(store, "P1", 1)["supplier"].supplier_id

        store.product_suppliers.append(ProductSupplier("P2", "A", 1, 1))
        result = select_best_supplier(store, "P1", 1)

        self.assertEqual(baseline, "A")
        self.assertEqual(result["supplier"].supplier_id, baseline)

    def test_supplier_with_fewer_than_three_deliveries_uses_default_reliability(self):
        """Test that suppliers with fewer than three deliveries use default reliability."""
        store = make_store()

        for supplier in store.suppliers.values():
            supplier.deliveries_total = 2
            supplier.deliveries_on_time = 1
            supplier.rejected_goods = 0

        result = select_best_supplier(store, "P1", 1)

        self.assertEqual(result["rating_score"], 0.5)


if __name__ == "__main__":
    unittest.main()
