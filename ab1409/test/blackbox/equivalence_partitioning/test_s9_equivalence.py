import unittest
from ab1409.test.s9_fixtures import make_store
from stock_control.purchasing.performance import rate_supplier


class TestS9Equivalence(unittest.TestCase):
    """Test class for s9 equivalence."""
    def test_sufficient_history_partition(self):
        """Test that sufficient history partition."""
        self.assertIn(rate_supplier(make_store(), "SUP1")["rating"],
                      ("A", "B", "C", "D"))

    def test_insufficient_history_partition(self):
        """Test that insufficient history partition."""
        self.assertEqual(rate_supplier(make_store(), "SUP5")["rating"],
                         "not rated yet")

    def test_missing_supplier_partition(self):
        """Test that missing supplier partition."""
        with self.assertRaises(KeyError):
            rate_supplier(make_store(), "UNKNOWN")
