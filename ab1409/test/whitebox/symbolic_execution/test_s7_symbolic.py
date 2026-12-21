
import unittest
from ab1409.test.s7_fixtures import make_product, make_store
from stock_control.purchasing.reorder import suggest_reorder


class TestS7SymbolicConditions(unittest.TestCase):
    """Test class for s7 symbolic conditions."""
    def test_sc1_no_history(self):
        """Test that sc1 no history."""
        self.assertIsNone(suggest_reorder(make_store(), "S7-001", None))

    def test_sc2_above_reorder_point(self):
        """Test that sc2 above reorder point."""
        self.assertIsNone(suggest_reorder(
            make_store(make_product(quantity=16)), "S7-001", 2, 5))

    def test_sc3_at_reorder_point(self):
        """Test that sc3 at reorder point."""
        self.assertIsNotNone(suggest_reorder(
            make_store(make_product(quantity=15)), "S7-001", 2, 5))

    def test_sc4_pack_does_not_fit(self):
        """Test that sc4 pack does not fit."""
        self.assertIsNone(suggest_reorder(
            make_store(make_product(quantity=95)), "S7-001", 20))


if __name__ == "__main__":
    unittest.main()
