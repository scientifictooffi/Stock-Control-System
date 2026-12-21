import unittest
from ab1409.test.s7_fixtures import make_product, make_store
from stock_control.purchasing.reorder import suggest_reorder


class TestS7Branches(unittest.TestCase):
    """Test class for s7 branches."""
    def test_history_branch(self):
        """Test that history branch."""
        self.assertIsNone(suggest_reorder(make_store(), "S7-001", None))
        self.assertIsNotNone(suggest_reorder(make_store(), "S7-001", 2))

    def test_stock_threshold_branch(self):
        """Test that stock threshold branch."""
        self.assertIsNotNone(suggest_reorder(
            make_store(make_product(quantity=10)), "S7-001", 2))
        self.assertIsNone(suggest_reorder(
            make_store(make_product(quantity=16)), "S7-001", 2))

    def test_pack_capacity_branch(self):
        """Test that pack capacity branch."""
        self.assertIsNotNone(suggest_reorder(
            make_store(make_product(quantity=90)), "S7-001", 20))
        self.assertIsNone(suggest_reorder(
            make_store(make_product(quantity=95)), "S7-001", 20))


if __name__ == "__main__":
    unittest.main()
