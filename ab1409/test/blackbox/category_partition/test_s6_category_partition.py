import unittest
from ab1409.test.s6_fixtures import make_product, make_store
from stock_control.purchasing.alerts import generate_alerts

class TestS6CategoryPartition(unittest.TestCase):
    """Test class for s6 category partition."""
    def test_active_out_of_stock(self):
        """Test that active out of stock."""
        self.assertEqual(generate_alerts(make_store([make_product(quantity=0)]))[0]["priority"], "urgent")
    def test_active_below_safety(self):
        """Test that active below safety."""
        self.assertEqual(generate_alerts(make_store([make_product(quantity=1)]))[0]["priority"], "high")
    def test_active_below_reorder(self):
        """Test that active below reorder."""
        self.assertEqual(generate_alerts(make_store([make_product(quantity=6)]))[0]["priority"], "medium")
    def test_active_normal(self):
        """Test that active normal."""
        self.assertEqual(generate_alerts(make_store([make_product(quantity=10)])), [])
    def test_archived_out_of_stock(self):
        """Test that archived out of stock."""
        self.assertEqual(generate_alerts(make_store([make_product(quantity=0, status="archived")])), [])
