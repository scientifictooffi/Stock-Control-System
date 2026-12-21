import unittest
from ab1409.test.s8_fixtures import make_store
from stock_control.purchasing.selection import select_best_supplier


class TestS8Symbolic(unittest.TestCase):
    """Test class for s8 symbolic."""
    def test_quantity_path_condition(self):
        """Test that quantity path condition."""
        with self.assertRaises(ValueError):
            select_best_supplier(make_store(), "P1", 0)
        self.assertIsNotNone(select_best_supplier(make_store(), "P1", 1))

    def test_supplier_status_path_condition(self):
        """Test that supplier status path condition."""
        result = select_best_supplier(make_store(), "P1", 1)
        self.assertEqual(result["supplier"].status, "active")
