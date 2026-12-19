"""M9 get_movements - white-box: path coverage (14 basis paths).

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m9_fixtures import DRILL, history, make_store, snapshot
from stock_control.models import Movement
from stock_control.movements.history import get_movements


def one(movement_type="issue", day="2026-12-05", sku=DRILL, where="MAIN"):
    store = make_store()
    store.movements = [Movement("MV0001", sku, movement_type, 1, where, day)]
    return store


class TestGetMovementsPathCoverage(unittest.TestCase):

    def refused(self, error, words, store=None, **filters):
        store = store or make_store()
        before = snapshot(store)
        with self.assertRaises(error) as ctx:
            get_movements(store, **filters)
        self.assertIn(words, str(ctx.exception))
        self.assertEqual(store, before)

    # Reject path 1, unknown warehouse
    def test_path_1_unknown_warehouse(self):
        self.refused(ValueError, "warehouse", warehouse="EAST")

    def test_path_2_bad_type(self):
        self.refused(ValueError, "movement type", movement_type=["issue"])

    def test_path_3_bad_start(self):
        self.refused(ValueError, "start date", start_date="20261201")

    # Reject path 4, bad end
    def test_path_4_bad_end(self):
        self.refused(ValueError, "end date", end_date="2026-12-1")

    def test_path_5_start_after_end(self):
        self.refused(ValueError, "after end", start_date="2026-12-31",
                     end_date="2026-12-01")

    # Reject path 6, no movements
    def test_path_6_no_movements(self):
        store = make_store()
        store.movements = []
        self.refused(LookupError, "no movements", store)

    # Reject path 7, product left out
    def test_path_7_product_left_out(self):
        self.refused(LookupError, "no movements", one(), sku="SAW-0001")

    # Reject path 8, warehouse left out
    def test_path_8_warehouse_left_out(self):
        self.refused(LookupError, "no movements", one(), warehouse="NORTH")

    def test_path_9_type_left_out(self):
        self.refused(LookupError, "no movements", one(),
                     movement_type="receive")

    # Reject path 10, no date left out
    def test_path_10_no_date_left_out(self):
        self.refused(LookupError, "no movements", one(day=""),
                     end_date="2026-12-31")

    # Reject path 11, before start left out
    def test_path_11_before_start_left_out(self):
        self.refused(LookupError, "no movements", one(),
                     start_date="2026-12-06")

    def test_path_12_after_end_left_out(self):
        self.refused(LookupError, "no movements", one(),
                     end_date="2026-12-04")

    def test_path_13_found_no_filters(self):
        self.assertEqual(history(one()), ["MV0001"])

    # Path 14, found with every filter
    def test_path_14_found_with_every_filter(self):
        self.assertEqual(history(one(), sku=DRILL, warehouse="MAIN",
                                 movement_type="ISSUE",
                                 start_date="2026-12-05",
                                 end_date="2026-12-05"), ["MV0001"])


if __name__ == "__main__":
    unittest.main()
