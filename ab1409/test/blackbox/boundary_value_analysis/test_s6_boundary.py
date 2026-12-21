import unittest
from ab1409.test.s6_fixtures import make_product, make_store
from stock_control.purchasing.alerts import generate_alerts

class TestS6Boundaries(unittest.TestCase):
    """Test class for s6 boundaries."""
    def priority(self, quantity, minimum=5, reorder=10):
        alerts = generate_alerts(make_store([make_product(quantity=quantity, min_level=minimum, reorder_level=reorder)]))
        return alerts[0]["priority"] if alerts else None

    def test_zero_is_urgent(self):
        """Test that zero is urgent."""
        self.assertEqual(self.priority(0), "urgent")
    def test_one_is_high_when_below_minimum(self):
        """Test that one is high when below minimum."""
        self.assertEqual(self.priority(1), "high")
    def test_one_below_minimum_is_high(self):
        """Test that one below minimum is high."""
        self.assertEqual(self.priority(4), "high")
    def test_exact_minimum_is_medium(self):
        """Test that exact minimum is medium."""
        self.assertEqual(self.priority(5), "medium")
    def test_one_below_reorder_is_medium(self):
        """Test that one below reorder is medium."""
        self.assertEqual(self.priority(9), "medium")
    def test_exact_reorder_has_no_alert(self):
        """Test that exact reorder has no alert."""
        self.assertIsNone(self.priority(10))
