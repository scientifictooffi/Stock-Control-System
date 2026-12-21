import unittest
from ab1409.test.s7_fixtures import make_store
from stock_control.purchasing.reorder import suggest_reorder


class TestS7Statements(unittest.TestCase):
    """Test class for s7 statements."""
    def test_calculation_path(self):
        """Test that calculation path."""
        self.assertEqual(suggest_reorder(make_store(), "S7-001", 2, 5)
                         ["reorder_point"], 15)

    def test_no_history_early_return(self):
        """Test that no history early return."""
        self.assertIsNone(suggest_reorder(make_store(), "S7-001", None))


if __name__ == "__main__":
    unittest.main()
