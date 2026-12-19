"""R5 abc_classify - black-box: category partition (CP).

Spec r5_abc_classify.tsl, 7 frames in r5_abc_classify.frames.txt.

Tools: TSLgenerator, unittest, coverage.py.
"""
import unittest

from aaa192.test.r5_fixtures import (TOOLS_SALES, classes, make_store,
                                     tools_store)
from stock_control.reporting.analysis import abc_classify


class TestAbcClassifyCategoryPartition(unittest.TestCase):

    # CP: frame 1, expected ValueError
    def test_frame_1(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, b_limit=-5)

    # CP: frame 2, expected ValueError
    def test_frame_2(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, a_limit=90, b_limit=20)

    # CP: frame 3, expected {"C"}
    def test_frame_3(self):
        self.assertEqual({"C"}, {c for _, c in classes(tools_store(), {})})

    # CP: frame 4, expected ValueError
    def test_frame_4(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), {"TAP-0001": -3})

    # CP: frame 5, expected []
    def test_frame_5(self):
        self.assertEqual([], abc_classify(make_store(), TOOLS_SALES))

    # CP: frame 6, expected ["A", "B", "C", "C"]
    def test_frame_6(self):
        self.assertEqual(["A", "B", "C", "C"],
                         [c for _, c in classes(tools_store(), TOOLS_SALES)])

    # CP: frame 7, expected ["A", "A", "C", "C"]
    def test_frame_7(self):
        self.assertEqual(["A", "A", "C", "C"],
                         [c for _, c in classes(tools_store(), TOOLS_SALES,
                                                a_limit=90, b_limit=5)])


if __name__ == "__main__":
    unittest.main()
