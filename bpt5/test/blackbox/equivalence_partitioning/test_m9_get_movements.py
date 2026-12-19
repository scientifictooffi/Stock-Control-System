"""M9 get_movements - black-box: equivalence partitioning.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m9_fixtures import (
    DRILL, SAW, history, make_store, snapshot)
from stock_control.movements.history import get_movements


class TestGetMovementsEquivalencePartitioning(unittest.TestCase):

    def setUp(self):
        self.store = make_store()
        self.before = snapshot(self.store)

    def refused(self, error, **filters):
        with self.assertRaises(error):
            get_movements(self.store, **filters)
        self.assertEqual(self.store, self.before)

    # No filters newest first
    def test_no_filters_newest_first(self):
        self.assertEqual(history(self.store),
                         ["MV0006", "MV0005", "MV0004", "MV0003", "MV0002",
                          "MV0001", "MV0007"])

    # Same day newest movement first
    def test_same_day_newest_movement_first(self):
        self.assertEqual(history(self.store, start_date="2026-12-03",
                                 end_date="2026-12-03"),
                         ["MV0003", "MV0002"])

    # Filter by product
    def test_filter_by_product(self):
        self.assertEqual(history(self.store, sku=SAW), ["MV0006", "MV0003"])

    # Filter by warehouse
    def test_filter_by_warehouse(self):
        self.assertEqual(history(self.store, warehouse="NORTH"),
                         ["MV0006", "MV0004"])

    # Filter by type
    def test_filter_by_type(self):
        self.assertEqual(history(self.store, movement_type="issue"),
                         ["MV0006", "MV0002"])

    # Type ignores case and spaces
    def test_type_ignores_case_and_spaces(self):
        self.assertEqual(history(self.store, movement_type=" Transfer In "),
                         ["MV0004"])

    # Filter by start date
    def test_filter_by_start_date(self):
        self.assertEqual(history(self.store, start_date="2026-12-08"),
                         ["MV0006", "MV0005"])

    # Filter by end date
    def test_filter_by_end_date(self):
        self.assertEqual(history(self.store, end_date="2026-12-01"),
                         ["MV0001"])

    def test_all_filters_together(self):
        self.assertEqual(history(self.store, sku=DRILL, warehouse="MAIN",
                                 movement_type="issue",
                                 start_date="2026-12-01",
                                 end_date="2026-12-31"),
                         ["MV0002"])

    def test_removed_product_history_still_found(self):
        self.assertEqual(history(self.store, sku=DRILL)[0], "MV0005")

    # Does not change the store
    def test_does_not_change_the_store(self):
        history(self.store, sku=DRILL)
        self.assertEqual(self.store, self.before)

    def test_nothing_found_gives_message(self):
        with self.assertRaises(LookupError) as ctx:
            get_movements(self.store, sku="XYZ-9999")
        self.assertIn("no movements", str(ctx.exception))

    def test_empty_history(self):
        self.store.movements = []
        self.before = snapshot(self.store)
        self.refused(LookupError)

    # Reject unknown warehouse
    def test_unknown_warehouse(self):
        self.refused(ValueError, warehouse="EAST")

    def test_type_blank(self):
        self.refused(ValueError, movement_type="  ")

    # Reject type not text
    def test_type_not_text(self):
        self.refused(ValueError, movement_type=5)

    # Reject start date not a date
    def test_start_date_not_a_date(self):
        self.refused(ValueError, start_date="1 Dec")

    def test_end_date_not_a_date(self):
        self.refused(ValueError, end_date="2026/12/31")

    def test_start_after_end(self):
        self.refused(ValueError, start_date="2026-12-10",
                     end_date="2026-12-01")

    def test_movement_saved_without_a_date_value(self):
        self.store.movements[6].date = None
        self.assertEqual(history(self.store)[-1], "MV0007")
        self.assertNotIn("MV0007", history(self.store,
                                           end_date="2100-01-01"))


if __name__ == "__main__":
    unittest.main()
