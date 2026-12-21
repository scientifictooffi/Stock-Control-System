import unittest
from ab1409.test.s9_fixtures import make_store
from stock_control.purchasing.performance import rate_supplier


class TestS9Symbolic(unittest.TestCase):
    """Test class for s9 symbolic."""
    def test_delivery_count_boundary(self):
        """Test that delivery count boundary."""
        store = make_store()
        self.assertEqual(rate_supplier(store, "SUP5")["rating"], "not rated yet")
        store.suppliers["SUP5"].deliveries_total = 3
        store.suppliers["SUP5"].deliveries_on_time = 3
        self.assertEqual(rate_supplier(store, "SUP5")["rating"], "A")

    def test_grade_boundary(self):
        """Test that grade boundary."""
        store = make_store()
        s = store.suppliers["SUP1"]
        s.deliveries_on_time, s.deliveries_total, s.rejected_goods = 8, 10, 2
        self.assertEqual(rate_supplier(store, "SUP1")["rating"], "B")
