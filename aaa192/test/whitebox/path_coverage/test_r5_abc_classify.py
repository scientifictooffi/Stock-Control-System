"""R5 abc_classify - white-box: path coverage.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r5_fixtures import (TOOLS_SALES, classes, make_store,
                                     tools_store)
from stock_control.reporting.analysis import abc_classify


class TestAbcClassifyPathCoverage(unittest.TestCase):

    # Path: limit paths, expected ValueError
    def test_limit_paths(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, a_limit=True)
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, a_limit=50, b_limit=60)

    # Path: sales path, expected ValueError
    def test_sales_path(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), {"NUT-0001": -2})

    # Path: empty store path, expected []
    def test_empty_store_path(self):
        self.assertEqual([], abc_classify(make_store(), {}))

    # Path: one product paths, expected [("DRL-0001", "A")], [("DRL-0001",
    # "C")]
    def test_one_product_paths(self):
        one = make_store([("DRL-0001", 70.0)])
        self.assertEqual([("DRL-0001", "A")],
                         classes(one, {"DRL-0001": 1}))
        self.assertEqual([("DRL-0001", "C")], classes(one, {}))

    # Path: all class paths, expected ["A", "B", "C", "C"]
    def test_all_class_paths(self):
        self.assertEqual(["A", "B", "C", "C"],
                         [c for _, c in classes(tools_store(), TOOLS_SALES)])


if __name__ == "__main__":
    unittest.main()
