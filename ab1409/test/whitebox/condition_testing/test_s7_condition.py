import unittest
from ab1409.test.s7_fixtures import make_store, make_product
from stock_control.purchasing.reorder import suggest_reorder


class TestS7Conditions(unittest.TestCase):
    """Test class for s7 conditions."""
    def test_invalid_lead_time_condition(self):
        """Test that invalid lead time condition."""
        store = make_store(lead_time_days=0)
        with self.assertRaises(ValueError):
            suggest_reorder(store, "S7-001", 2)

    def test_invalid_pack_size_condition(self):
        """Test that invalid pack size condition."""
        store = make_store(pack_size=0)
        with self.assertRaises(ValueError):
            suggest_reorder(store, "S7-001", 2)

    def test_invalid_max_level_returns_none(self):
        """Test that invalid max level returns none."""
        product = make_product(max_level=0)
        self.assertIsNone(suggest_reorder(make_store(product), "S7-001", 2))


if __name__ == "__main__":
    unittest.main()
