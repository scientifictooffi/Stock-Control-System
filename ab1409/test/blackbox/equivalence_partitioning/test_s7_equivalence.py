import unittest
from ab1409.test.s7_fixtures import make_product, make_store
from stock_control.purchasing.reorder import suggest_reorder


class TestS7Equivalence(unittest.TestCase):
    def test_no_history(self):
        self.assertIsNone(suggest_reorder(make_store(), "S7-001", None))

    def test_valid_history_and_low_stock(self):
        self.assertIsNotNone(suggest_reorder(make_store(), "S7-001", 2))

    def test_valid_history_and_sufficient_stock(self):
        self.assertIsNone(suggest_reorder(
            make_store(make_product(quantity=30)), "S7-001", 2))

    def test_invalid_negative_sales(self):
        with self.assertRaises(ValueError):
            suggest_reorder(make_store(), "S7-001", -1)


if __name__ == "__main__":
    unittest.main()
