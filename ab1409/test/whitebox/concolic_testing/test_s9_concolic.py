import unittest

from ab1409.test.s9_fixtures import make_store
from stock_control.purchasing.performance import rate_supplier


class TestS9Concolic(unittest.TestCase):
    """Boundary-flipping tests for supplier performance ratings."""

    def test_delivery_count_boundary(self):
        """Test that delivery count boundary."""
        store = make_store()
        self.assertEqual(rate_supplier(store, "SUP5")["rating"],
                         "not rated yet")
        store.suppliers["SUP5"].deliveries_total = 3
        store.suppliers["SUP5"].deliveries_on_time = 3
        self.assertEqual(rate_supplier(store, "SUP5")["rating"], "A")

    def test_grade_boundaries(self):
        """Test that grade boundaries."""
        store = make_store()
        supplier = store.suppliers["SUP1"]
        supplier.deliveries_total = 10
        supplier.deliveries_on_time = 9
        supplier.rejected_goods = 0
        self.assertEqual(rate_supplier(store, "SUP1")["rating"], "A")

        supplier.deliveries_on_time = 7
        supplier.rejected_goods = 3
        self.assertEqual(rate_supplier(store, "SUP1")["rating"], "C")

    def test_invalid_count_boundary(self):
        """Test that invalid count boundary."""
        store = make_store()
        store.suppliers["SUP1"].deliveries_on_time = 11
        with self.assertRaises(ValueError):
            rate_supplier(store, "SUP1")


if __name__ == "__main__":
    unittest.main()
