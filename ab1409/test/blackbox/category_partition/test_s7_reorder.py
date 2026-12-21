
import unittest
from ab1409.test.s7_fixtures import make_product, make_store
from stock_control.purchasing.reorder import suggest_reorder


class TestS7SuggestReorder(unittest.TestCase):
    """Test class for s7 suggest reorder."""
    def test_no_sales_history_returns_none(self):
        """Test that no sales history returns none."""
        self.assertIsNone(suggest_reorder(make_store(), "S7-001", None))

    def test_reorder_point_and_quantity(self):
        """Test that reorder point and quantity."""
        result = suggest_reorder(make_store(), "S7-001", 2, 5)
        self.assertEqual(result["reorder_point"], 15)
        self.assertEqual(result["suggested_quantity"], 90)

    def test_stock_above_reorder_point_returns_none(self):
        """Test that stock above reorder point returns none."""
        store = make_store(make_product(quantity=16))
        self.assertIsNone(suggest_reorder(store, "S7-001", 2, 5))

    def test_stock_at_reorder_point_triggers(self):
        """Test that stock at reorder point triggers."""
        store = make_store(make_product(quantity=15))
        self.assertIsNotNone(suggest_reorder(store, "S7-001", 2, 5))

    def test_order_quantity_is_pack_multiple(self):
        """Test that order quantity is pack multiple."""
        store = make_store(make_product(quantity=13), pack_size=12)
        result = suggest_reorder(store, "S7-001", 3)
        self.assertEqual(result["suggested_quantity"] % 12, 0)

    def test_order_never_exceeds_maximum(self):
        """Test that order never exceeds maximum."""
        store = make_store(make_product(quantity=83), pack_size=12)
        result = suggest_reorder(store, "S7-001", 20)
        self.assertEqual(result["suggested_quantity"], 12)
        self.assertLessEqual(83 + result["suggested_quantity"], 100)

    def test_no_complete_pack_fits(self):
        """Test that no complete pack fits."""
        store = make_store(make_product(quantity=95), pack_size=10)
        self.assertIsNone(suggest_reorder(store, "S7-001", 20))

    def test_missing_product_raises_key_error(self):
        """Test that missing product raises key error."""
        with self.assertRaises(KeyError):
            suggest_reorder(make_store(), "UNKNOWN", 2)

    def test_missing_preferred_link_returns_none(self):
        """Test that missing preferred link returns none."""
        store = make_store()
        store.product_suppliers.clear()
        self.assertIsNone(suggest_reorder(store, "S7-001", 2))

    def test_archived_product_returns_none(self):
        """Test that archived product returns none."""
        product = make_product(status="archived")
        self.assertIsNone(suggest_reorder(make_store(product), product.sku, 2))

    def test_invalid_daily_sales_rejected(self):
        """Test that invalid daily sales rejected."""
        for value in (-1, True, float("inf"), "2"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                suggest_reorder(make_store(), "S7-001", value)

    def test_invalid_safety_stock_rejected(self):
        """Test that invalid safety stock rejected."""
        for value in (-1, 1.5, True):
            with self.subTest(value=value), self.assertRaises(ValueError):
                suggest_reorder(make_store(), "S7-001", 2, value)

    def test_zero_sales_is_valid(self):
        """Test that zero sales is valid."""
        self.assertIsNotNone(suggest_reorder(
            make_store(), "S7-001", 0, 10
        ))

    def test_result_identifies_product_and_supplier(self):
        """Test that result identifies product and supplier."""
        result = suggest_reorder(make_store(), "S7-001", 2)
        self.assertEqual(result["sku"], "S7-001")
        self.assertEqual(result["supplier_id"], "SUP0001")

    def test_does_not_mutate_store(self):
        """Test that does not mutate store."""
        store = make_store()
        product = store.products["S7-001"]
        before = (
            product.quantity,
            product.max_level,
            len(store.product_suppliers),
        )
        suggest_reorder(store, "S7-001", 2)
        after = (
            product.quantity,
            product.max_level,
            len(store.product_suppliers),
        )
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
