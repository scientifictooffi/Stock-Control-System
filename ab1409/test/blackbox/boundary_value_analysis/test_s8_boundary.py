import unittest
from ab1409.test.s8_fixtures import make_store
from stock_control.purchasing.selection import select_best_supplier


class TestS8Boundaries(unittest.TestCase):
    def test_one_is_valid(self):
        self.assertIsNotNone(select_best_supplier(make_store(), "P1", 1))

    def test_zero_and_boolean_are_invalid(self):
        for value in (0, True):
            with self.assertRaises(ValueError):
                select_best_supplier(make_store(), "P1", value)
