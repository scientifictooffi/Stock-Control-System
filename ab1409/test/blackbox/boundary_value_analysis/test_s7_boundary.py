
import unittest
from ab1409.test.s7_fixtures import make_product, make_store
from stock_control.purchasing.reorder import suggest_reorder


class TestS7Boundaries(unittest.TestCase):
    """Test class for s7 boundaries."""
    def test_exact_reorder_point_triggers(self):
        """Test that exact reorder point triggers."""
        self.assertIsNotNone(suggest_reorder(
            make_store(make_product(quantity=15)), "S7-001", 2, 5))

    def test_one_above_reorder_point_does_not_trigger(self):
        """Test that one above reorder point does not trigger."""
        self.assertIsNone(suggest_reorder(
            make_store(make_product(quantity=16)), "S7-001", 2, 5))

    def test_exactly_one_pack_capacity(self):
        """Test that exactly one pack capacity."""
        result = suggest_reorder(
            make_store(make_product(quantity=90), pack_size=10),
            "S7-001", 20)
        self.assertEqual(result["suggested_quantity"], 10)

    def test_capacity_below_one_pack(self):
        """Test that capacity below one pack."""
        self.assertIsNone(suggest_reorder(
            make_store(make_product(quantity=91), pack_size=10),
            "S7-001", 20))


if __name__ == "__main__":
    unittest.main()
