import unittest
from ab1409.test.s6_fixtures import make_product, make_store
from stock_control.purchasing.alerts import generate_alerts

class TestS6ConcolicRepresentatives(unittest.TestCase):
    """Test class for s6 concolic representatives."""
    def test_flip_at_zero_boundary(self):
        """Test that flip at zero boundary."""
        self.assertEqual(generate_alerts(make_store([make_product(quantity=0)]))[0]["priority"], "urgent")
        self.assertEqual(generate_alerts(make_store([make_product(quantity=1)]))[0]["priority"], "high")

    def test_flip_at_safety_boundary(self):
        """Test that flip at safety boundary."""
        self.assertEqual(generate_alerts(make_store([make_product(quantity=4)]))[0]["priority"], "high")
        self.assertEqual(generate_alerts(make_store([make_product(quantity=5)]))[0]["priority"], "medium")

    def test_flip_at_reorder_boundary(self):
        """Test that flip at reorder boundary."""
        self.assertEqual(generate_alerts(make_store([make_product(quantity=9)]))[0]["priority"], "medium")
        self.assertEqual(generate_alerts(make_store([make_product(quantity=10)])), [])
