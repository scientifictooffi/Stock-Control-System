import unittest
from ab1409.test.s8_fixtures import make_store
from stock_control.purchasing.selection import select_best_supplier


class TestS8Selection(unittest.TestCase):
    """Test class for s8 selection."""
    def test_selects_best_active_supplier(self):
        """Test that selects best active supplier."""
        result = select_best_supplier(make_store(), "P1", 5)
        self.assertEqual(result["supplier"].supplier_id, "A")
        self.assertIn("rating_score", result)

    def test_suspended_supplier_is_excluded(self):
        """Test that suspended supplier is excluded."""
        result = select_best_supplier(make_store(), "P1", 1)
        self.assertNotEqual(result["supplier"].supplier_id, "C")

    def test_unknown_product_raises_key_error(self):
        """Test that unknown product raises key error."""
        with self.assertRaises(KeyError):
            select_best_supplier(make_store(), "missing", 1)

    def test_invalid_quantities_raise_value_error(self):
        """Test that invalid quantities raise value error."""
        for value in (0, -1, 1.5, True, "2"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                select_best_supplier(make_store(), "P1", value)

    def test_no_active_supplier_raises_value_error(self):
        """Test that no active supplier raises value error."""
        store = make_store()
        store.product_suppliers = store.product_suppliers[2:]
        with self.assertRaises(ValueError):
            select_best_supplier(store, "P1", 1)

    def test_preferred_breaks_exact_tie(self):
        """Test that preferred breaks exact tie."""
        store = make_store()
        for supplier in store.suppliers.values():
            supplier.deliveries_on_time = 10
            supplier.deliveries_total = 10
            supplier.rejected_goods = 0
        for link in store.product_suppliers[:2]:
            link.price, link.lead_time_days = 10, 5
        result = select_best_supplier(store, "P1", 1)
        self.assertEqual(result["supplier"].supplier_id, "B")


if __name__ == "__main__":
    unittest.main()
