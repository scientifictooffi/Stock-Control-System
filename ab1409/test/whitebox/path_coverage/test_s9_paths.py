import unittest
from ab1409.test.s9_fixtures import make_store
from stock_control.purchasing.performance import rate_supplier


class TestS9Paths(unittest.TestCase):
    """Test class for s9 paths."""
    def test_rated_path(self):
        """Test that rated path."""
        self.assertEqual(rate_supplier(make_store(), "SUP1")["rating"], "A")

    def test_not_rated_path(self):
        """Test that not rated path."""
        self.assertEqual(rate_supplier(make_store(), "SUP5")["rating"],
                         "not rated yet")

    def test_invalid_path(self):
        """Test that invalid path."""
        store = make_store()
        store.suppliers["SUP1"].deliveries_on_time = 11
        with self.assertRaises(ValueError):
            rate_supplier(store, "SUP1")
