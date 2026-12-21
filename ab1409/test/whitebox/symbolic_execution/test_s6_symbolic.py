import unittest
from ab1409.test.s6_fixtures import make_product, make_store
from stock_control.purchasing.alerts import generate_alerts

class TestS6SymbolicPathRepresentatives(unittest.TestCase):
    """Test class for s6 symbolic path representatives."""
    def test_pc_quantity_le_zero(self):
        """Test that pc quantity le zero."""
        self.assertEqual(generate_alerts(make_store([make_product(quantity=0)]))[0]["priority"], "urgent")
    def test_pc_zero_lt_quantity_lt_minimum(self):
        """Test that pc zero lt quantity lt minimum."""
        self.assertEqual(generate_alerts(make_store([make_product(quantity=4)]))[0]["priority"], "high")
    def test_pc_minimum_le_quantity_lt_reorder(self):
        """Test that pc minimum le quantity lt reorder."""
        self.assertEqual(generate_alerts(make_store([make_product(quantity=5)]))[0]["priority"], "medium")
    def test_pc_quantity_ge_reorder(self):
        """Test that pc quantity ge reorder."""
        self.assertEqual(generate_alerts(make_store([make_product(quantity=10)])), [])
    def test_pc_archived(self):
        """Test that pc archived."""
        self.assertEqual(generate_alerts(make_store([make_product(quantity=0, status="archived")])), [])
