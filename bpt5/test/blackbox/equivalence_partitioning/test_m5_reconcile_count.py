"""M5 reconcile_count - black-box: equivalence partitioning.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m5_fixtures import (
    BOX, PIPE, TAP, TODAY, UNKNOWN_SKU, VALVE, make_store, product,
    snapshot, statuses)
from stock_control.movements.stocktake import reconcile_count


class TestReconcileCountEquivalencePartitioning(unittest.TestCase):

    def setUp(self):
        self.store = make_store()
        self.before = snapshot(self.store)

    def count(self, counted, warehouse="MAIN"):
        return reconcile_count(self.store, counted, warehouse, TODAY)

    def assert_refused(self, error, counted, warehouse="MAIN"):
        with self.assertRaises(error):
            self.count(counted, warehouse)
        self.assertEqual(self.store, self.before)

    def test_exact_match_is_accepted(self):
        result = self.count({PIPE: 100})
        self.assertEqual(result["lines"][0]["difference"], 0)
        self.assertEqual(statuses(result), {PIPE: "accepted"})

    # Difference is counted minus system
    def test_difference_is_counted_minus_system(self):
        line = self.count({PIPE: 99, TAP: 51})["lines"]
        self.assertEqual([x["difference"] for x in line], [-1, 1])

    # Accept small difference
    def test_small_difference_is_accepted(self):
        self.assertEqual(statuses(self.count({PIPE: 101})),
                         {PIPE: "accepted"})

    def test_big_difference_is_flagged(self):
        result = self.count({PIPE: 90})
        self.assertEqual(statuses(result), {PIPE: "recount"})
        self.assertEqual(result["recount"], [PIPE])

    def test_zero_system_zero_count_is_accepted(self):
        self.assertEqual(statuses(self.count({VALVE: 0})),
                         {VALVE: "accepted"})

    # Zero system any count is flagged
    def test_zero_system_any_count_is_flagged(self):
        self.assertEqual(statuses(self.count({VALVE: 1})),
                         {VALVE: "recount"})

    # Product with no record has system zero
    def test_product_with_no_record_has_system_zero(self):
        line = self.count({BOX: 0})["lines"][0]
        self.assertEqual((line["system"], line["status"]), (0, "accepted"))

    def test_items_not_counted_are_listed(self):
        self.assertEqual(self.count({PIPE: 100})["not_counted"],
                         [TAP, VALVE])

    # Empty count lists everything
    def test_empty_count_lists_everything(self):
        result = self.count({})
        self.assertEqual(result["lines"], [])
        self.assertEqual(result["not_counted"], [PIPE, TAP, VALVE])

    def test_other_warehouse(self):
        result = self.count({BOX: 20}, "NORTH")
        self.assertEqual(statuses(result), {BOX: "accepted"})
        self.assertEqual(result["not_counted"], [])

    def test_count_does_not_change_stock(self):
        self.count({PIPE: 10, TAP: 50})
        self.assertEqual(self.store, self.before)

    # Reject unknown warehouse
    def test_unknown_warehouse(self):
        self.assert_refused(ValueError, {PIPE: 100}, "EAST")

    # Reject counted not a map
    def test_counted_not_a_map(self):
        self.assert_refused(ValueError, [(PIPE, 100)])

    # Reject unknown product
    def test_unknown_product(self):
        self.assert_refused(KeyError, {PIPE: 100, UNKNOWN_SKU: 1})

    def test_negative_quantity(self):
        self.assert_refused(ValueError, {PIPE: -1})

    def test_float_quantity(self):
        self.assert_refused(ValueError, {PIPE: 99.5})

    # Reject text quantity
    def test_text_quantity(self):
        self.assert_refused(ValueError, {PIPE: "100"})

    # Reject bool quantity
    def test_bool_quantity(self):
        self.assert_refused(ValueError, {PIPE: True})

    # Items not counted are in sku order
    def test_items_not_counted_are_in_sku_order(self):
        self.store.products["AAA-0001"] = product("AAA-0001", {"MAIN": 3})
        self.assertEqual(self.count({})["not_counted"],
                         ["AAA-0001", PIPE, TAP, VALVE])


if __name__ == "__main__":
    unittest.main()
