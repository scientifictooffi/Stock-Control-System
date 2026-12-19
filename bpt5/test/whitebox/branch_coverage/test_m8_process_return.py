"""M8 process_return - white-box: branch coverage.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m8_fixtures import give_back, make_store, stock


class TestProcessReturnBranchCoverage(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    def test_branch_d1_true(self):
        with self.assertRaises(KeyError):
            give_back(self.store, sku=None)

    # Reject branch D2 true
    def test_branch_d2_true(self):
        with self.assertRaises(ValueError):
            give_back(self.store, warehouse=None)

    # Reject branch D3 true
    def test_branch_d3_true(self):
        with self.assertRaises(ValueError):
            give_back(self.store, quantity="1")

    def test_branch_d4_true(self):
        with self.assertRaises(ValueError):
            give_back(self.store, sold=1.0)

    # Reject branch D5 true
    def test_branch_d5_true(self):
        with self.assertRaises(ValueError):
            give_back(self.store, quantity=2, sold=1)

    # Reject branch D6 true
    def test_branch_d6_true(self):
        with self.assertRaises(ValueError):
            give_back(self.store, condition=7)

    # Reject branch D7 true
    def test_branch_d7_true(self):
        with self.assertRaises(ValueError):
            give_back(self.store, sale_date="soon")

    def test_branch_d8_true(self):
        with self.assertRaises(ValueError):
            give_back(self.store, return_date=None)

    def test_branch_d9_true(self):
        with self.assertRaises(ValueError):
            give_back(self.store, sale_date="2026-12-14")

    # Reject branch D10 true
    def test_branch_d10_true(self):
        with self.assertRaises(ValueError):
            give_back(self.store, sale_date="2026-11-12")

    # Branch D11 true
    def test_branch_d11_true(self):
        give_back(self.store, condition="good")
        self.assertEqual(stock(self.store), 16)

    def test_branch_d11_false(self):
        give_back(self.store, condition="damaged")
        self.assertEqual(stock(self.store), 15)


if __name__ == "__main__":
    unittest.main()
