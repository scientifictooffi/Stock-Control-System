"""R5 abc_classify - black-box: category partition.

Spec r5_abc_classify.tsl, 7 frames in r5_abc_classify.frames.txt.
"""
import unittest

from aaa192.test.r5_fixtures import (TOOLS_SALES, classes, make_store,
                                     tools_store)
from stock_control.reporting.analysis import abc_classify


class TestAbcClassifyCategoryPartition(unittest.TestCase):

    def test_frame_1(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, b_limit=-5)

    def test_frame_2(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, a_limit=90, b_limit=20)

    def test_frame_3(self):
        self.assertEqual({"C"}, {c for _, c in classes(tools_store(), {})})

    def test_frame_4(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), {"TAP-0001": -3})

    def test_frame_5(self):
        self.assertEqual([], abc_classify(make_store(), TOOLS_SALES))

    def test_frame_6(self):
        self.assertEqual(["A", "B", "C", "C"],
                         [c for _, c in classes(tools_store(), TOOLS_SALES)])

    def test_frame_7(self):
        self.assertEqual(["A", "A", "C", "C"],
                         [c for _, c in classes(tools_store(), TOOLS_SALES,
                                                a_limit=90, b_limit=5)])


if __name__ == "__main__":
    unittest.main()
