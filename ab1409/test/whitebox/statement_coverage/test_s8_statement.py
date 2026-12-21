import unittest
from ab1409.test.s8_fixtures import make_store
from stock_control.purchasing.selection import select_best_supplier


class TestS8Statements(unittest.TestCase):
    """Test class for s8 statements."""
    def test_all_score_components_returned(self):
        """Test that all score components returned."""
        result = select_best_supplier(make_store(), "P1", 1)
        self.assertTrue({"price_score", "delivery_score", "rating_score"}
                        .issubset(result))
