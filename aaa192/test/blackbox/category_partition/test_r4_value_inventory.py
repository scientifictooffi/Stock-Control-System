"""R4 value_inventory - black-box: category partition.

Spec r4_value_inventory.tsl, 8 frames in r4_value_inventory.frames.txt.

Tools: TSLgenerator, unittest, coverage.py.
"""
import unittest

from aaa192.test.r4_fixtures import hammer_store, make_store
from stock_control.reporting.valuation import value_inventory


def no_batches():
    return make_store(10, 5.0)


def batches_without_cost():
    return make_store(10, 5.0, [(10, "2026-11-01", None, 10)])


class TestValueInventoryCategoryPartition(unittest.TestCase):

    # Frame 1: other method -> ValueError
    def test_frame_1(self):
        with self.assertRaises(ValueError):
            value_inventory(no_batches(), "other")

    # Frame 2: zero stock -> 0
    def test_frame_2(self):
        self.assertEqual(0, value_inventory(make_store(0))["total"])

    # Frame 3: fifo, no batches -> 50
    def test_frame_3(self):
        self.assertEqual(50, value_inventory(no_batches(), "fifo")["total"])

    # Frame 4: fifo, batches with cost -> 70
    def test_frame_4(self):
        self.assertEqual(70, value_inventory(hammer_store(), "fifo")["total"])

    # Frame 5: fifo, batch without cost -> 50
    def test_frame_5(self):
        self.assertEqual(50, value_inventory(batches_without_cost(), "fifo")
                         ["total"])

    # Frame 6: average, no batches -> 50
    def test_frame_6(self):
        self.assertEqual(50, value_inventory(no_batches(), "average")
                         ["total"])

    # Frame 7: average, batches with cost -> 60
    def test_frame_7(self):
        self.assertEqual(60, value_inventory(hammer_store(), "average")
                         ["total"])

    # Frame 8: average, batch without cost -> 50
    def test_frame_8(self):
        self.assertEqual(50, value_inventory(batches_without_cost(),
                                             "average")["total"])


if __name__ == "__main__":
    unittest.main()
