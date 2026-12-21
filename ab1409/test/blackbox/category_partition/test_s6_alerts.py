import unittest
from ab1409.test.s6_fixtures import make_product, make_store
from stock_control.purchasing.alerts import generate_alerts


class TestS6GenerateAlerts(unittest.TestCase):
    """Test class for s6 generate alerts."""
    def test_out_of_stock_is_urgent(self):
        """Test that out of stock is urgent."""
        store = make_store([make_product(quantity=0)])
        self.assertEqual(generate_alerts(store)[0]["priority"], "urgent")

    def test_below_safety_level_is_high(self):
        """Test that below safety level is high."""
        store = make_store([make_product(quantity=4, min_level=5)])
        self.assertEqual(generate_alerts(store)[0]["priority"], "high")

    def test_below_reorder_level_is_medium(self):
        """Test that below reorder level is medium."""
        store = make_store([make_product(quantity=7, min_level=5, reorder_level=10)])
        self.assertEqual(generate_alerts(store)[0]["priority"], "medium")

    def test_at_reorder_level_has_no_alert(self):
        """Test that at reorder level has no alert."""
        store = make_store([make_product(quantity=10, min_level=5, reorder_level=10)])
        self.assertEqual(generate_alerts(store), [])

    def test_archived_product_is_ignored(self):
        """Test that archived product is ignored."""
        store = make_store([make_product(quantity=0, status="archived")])
        self.assertEqual(generate_alerts(store), [])

    def test_multiple_products_return_separate_alerts(self):
        """Test that multiple products return separate alerts."""
        store = make_store([
            make_product("ABC-0001", 0),
            make_product("ABC-0002", 3, 5, 10),
            make_product("ABC-0003", 7, 5, 10),
            make_product("ABC-0004", 12, 5, 10),
        ])
        alerts = generate_alerts(store)
        self.assertEqual([a["priority"] for a in alerts], ["urgent", "high", "medium"])

    def test_generation_does_not_modify_store(self):
        """Test that generation does not modify store."""
        product = make_product(quantity=0)
        store = make_store([product])
        before = (product.quantity, product.status, len(store.movements))
        generate_alerts(store)
        self.assertEqual((product.quantity, product.status, len(store.movements)), before)


if __name__ == "__main__":
    unittest.main()
