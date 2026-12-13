import unittest
from ab1409.test.s9_fixtures import make_store
from stock_control.purchasing.performance import rate_supplier


class TestS9Equivalence(unittest.TestCase):
    def test_sufficient_history_partition(self):
        self.assertIn(rate_supplier(make_store(), "SUP1")["rating"],
                      ("A", "B", "C", "D"))

    def test_insufficient_history_partition(self):
        self.assertEqual(rate_supplier(make_store(), "SUP5")["rating"],
                         "not rated yet")

    def test_missing_supplier_partition(self):
        with self.assertRaises(KeyError):
            rate_supplier(make_store(), "UNKNOWN")
