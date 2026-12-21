import unittest
from ab1409.test.s9_fixtures import make_store
from stock_control.purchasing.performance import rate_supplier


class TestS9Boundary(unittest.TestCase):
    """Test class for s9 boundary."""
    def test_two_deliveries_not_rated(self):
        """Test that two deliveries not rated."""
        self.assertEqual(rate_supplier(make_store(), "SUP5")["rating"],
                         "not rated yet")

    def test_three_deliveries_is_rated(self):
        """Test that three deliveries is rated."""
        store = make_store()
        supplier = store.suppliers["SUP5"]
        supplier.deliveries_total = 3
        supplier.deliveries_on_time = 3
        self.assertEqual(rate_supplier(store, "SUP5")["rating"], "A")
