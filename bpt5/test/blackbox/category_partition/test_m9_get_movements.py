"""M9 get_movements - black-box: category partition.

17 frames from m9_get_movements.tsl.

Tools: TSLgenerator, unittest, coverage.py.
"""
import unittest
from bpt5.test.m9_fixtures import DRILL, history, make_store, snapshot
from stock_control.movements.history import get_movements


class TestGetMovementsCategoryPartition(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    def refused(self, error, **filters):
        before = snapshot(self.store)
        with self.assertRaises(error):
            get_movements(self.store, **filters)
        self.assertEqual(self.store, before)

    # Reject frame 1, empty history
    def test_frame_01_empty_history_single(self):
        self.store.movements = []
        self.refused(LookupError)

    def test_frame_02_existing_warehouse_single(self):
        self.assertEqual(history(self.store, warehouse="NORTH"),
                         ["MV0006", "MV0004"])

    # Reject frame 3, unknown warehouse
    def test_frame_03_unknown_warehouse_error(self):
        self.refused(ValueError, warehouse="WEST")

    # Frame 4, type given
    def test_frame_04_type_given_single(self):
        self.assertEqual(history(self.store, movement_type="receive"),
                         ["MV0003", "MV0001"])

    # Reject frame 5, type blank
    def test_frame_05_type_blank_error(self):
        self.refused(ValueError, movement_type="")

    def test_frame_06_start_equal_to_end_single(self):
        self.assertEqual(history(self.store, start_date="2026-12-08",
                                 end_date="2026-12-08"), ["MV0005"])

    # Reject frame 7, start after end
    def test_frame_07_start_after_end_error(self):
        self.refused(ValueError, start_date="2026-12-09",
                     end_date="2026-12-08")

    # Reject frame 8, invalid date
    def test_frame_08_invalid_date_error(self):
        self.refused(ValueError, start_date="2026-12-32")

    # Reject frame 9, nothing matches
    def test_frame_09_nothing_matches_error(self):
        self.refused(LookupError, sku="NOPE-0000")

    def test_frame_10_no_product_no_dates(self):
        self.assertEqual(len(history(self.store)), 7)

    def test_frame_11_no_product_start_only(self):
        self.assertEqual(history(self.store, start_date="2026-12-06"),
                         ["MV0006", "MV0005"])

    # Frame 12, no product end only
    def test_frame_12_no_product_end_only(self):
        self.assertEqual(history(self.store, end_date="2026-12-02"),
                         ["MV0001"])

    def test_frame_13_no_product_start_before_end(self):
        self.assertEqual(history(self.store, start_date="2026-12-04",
                                 end_date="2026-12-09"),
                         ["MV0005", "MV0004"])

    # Frame 14, product no dates
    def test_frame_14_product_no_dates(self):
        self.assertEqual(history(self.store, sku=DRILL),
                         ["MV0005", "MV0004", "MV0002", "MV0001", "MV0007"])

    # Frame 15, product start only
    def test_frame_15_product_start_only(self):
        self.assertEqual(history(self.store, sku=DRILL,
                                 start_date="2026-12-05"),
                         ["MV0005", "MV0004"])

    def test_frame_16_product_end_only(self):
        self.assertEqual(history(self.store, sku=DRILL,
                                 end_date="2026-12-03"),
                         ["MV0002", "MV0001"])

    def test_frame_17_product_start_before_end(self):
        self.assertEqual(history(self.store, sku=DRILL,
                                 start_date="2026-12-02",
                                 end_date="2026-12-07"),
                         ["MV0004", "MV0002"])


if __name__ == "__main__":
    unittest.main()
