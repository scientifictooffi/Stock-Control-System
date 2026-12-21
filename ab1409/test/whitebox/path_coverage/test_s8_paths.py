import unittest
from ab1409.test.s8_fixtures import make_store
from stock_control.purchasing.selection import select_best_supplier


class TestS8Paths(unittest.TestCase):
    """Test class for s8 paths."""
    def test_selection_path(self):
        """Test that selection path."""
        self.assertIn("supplier", select_best_supplier(make_store(), "P1", 1))

    def test_suspended_link_is_skipped(self):
        """Test that suspended link is skipped."""
        self.assertNotEqual(
            select_best_supplier(make_store(), "P1", 1)["supplier"].status,
            "suspended")
