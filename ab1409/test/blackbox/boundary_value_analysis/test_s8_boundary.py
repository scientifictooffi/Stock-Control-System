import unittest
from ab1409.test.s8_fixtures import make_store
from stock_control.purchasing.selection import select_best_supplier


class TestS8Boundaries(unittest.TestCase):
    """Test class for s8 boundaries."""
    def test_one_is_valid(self):
        """Test that one is valid."""
        self.assertIsNotNone(select_best_supplier(make_store(), "P1", 1))

    def test_zero_and_boolean_are_invalid(self):
        """Test that zero and boolean are invalid."""
        for value in (0, True):
            with self.assertRaises(ValueError):
                select_best_supplier(make_store(), "P1", value)
