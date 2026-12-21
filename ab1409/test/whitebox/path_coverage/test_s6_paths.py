import unittest
from ab1409.test.s6_fixtures import make_product, make_store
from stock_control.purchasing.alerts import generate_alerts

class TestS6Paths(unittest.TestCase):
    """Test class for s6 paths."""
    def test_urgent_path(self):
        """Test that urgent path."""
        self.assertEqual(generate_alerts(make_store([make_product(quantity=0)]))[0]["priority"], "urgent")
    def test_high_path(self):
        """Test that high path."""
        self.assertEqual(generate_alerts(make_store([make_product(quantity=2)]))[0]["priority"], "high")
    def test_medium_path(self):
        """Test that medium path."""
        self.assertEqual(generate_alerts(make_store([make_product(quantity=7)]))[0]["priority"], "medium")
    def test_no_alert_path(self):
        """Test that no alert path."""
        self.assertEqual(generate_alerts(make_store([make_product(quantity=10)])), [])
    def test_archived_skip_path(self):
        """Test that archived skip path."""
        self.assertEqual(generate_alerts(make_store([make_product(quantity=0, status="archived")])), [])
