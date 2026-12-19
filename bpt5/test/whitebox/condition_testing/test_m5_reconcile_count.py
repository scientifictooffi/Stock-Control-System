"""M5 reconcile_count - white-box: condition testing.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m5_fixtures import (
    BOX, PIPE, TAP, TODAY, UNKNOWN_SKU, VALVE, make_store, statuses)
from stock_control.movements.stocktake import reconcile_count


class TestReconcileCountConditionTesting(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    def count(self, counted, warehouse="MAIN"):
        return reconcile_count(self.store, counted, warehouse, TODAY)

    # D4 conditions FFF, whole number
    def test_d4_fff_whole_number(self):
        self.assertEqual(statuses(self.count({VALVE: 5})),
                         {VALVE: "recount"})

    # D4 conditions FFT, negative, rejected
    def test_d4_fft_negative(self):
        with self.assertRaises(ValueError):
            self.count({PIPE: -1})

    # D4 conditions FTF, true, rejected
    def test_d4_ftf_true(self):
        with self.assertRaises(ValueError):
            self.count({PIPE: True})

    # D4 conditions TFF, positive float, rejected
    def test_d4_tff_positive_float(self):
        with self.assertRaises(ValueError):
            self.count({PIPE: 2.5})

    # D4 conditions TFT, negative float, rejected
    def test_d4_tft_negative_float(self):
        with self.assertRaises(ValueError):
            self.count({PIPE: -1.5})

    # D6 conditions TT, record not counted
    def test_d6_tt_record_not_counted(self):
        self.assertIn(TAP, self.count({PIPE: 100})["not_counted"])

    def test_d6_tf_record_counted(self):
        self.assertNotIn(PIPE, self.count({PIPE: 100})["not_counted"])

    def test_d6_ft_no_record_not_counted(self):
        self.assertNotIn(BOX, self.count({PIPE: 100})["not_counted"])

    # D6 conditions FF, no record counted
    def test_d6_ff_no_record_counted(self):
        self.assertNotIn(BOX, self.count({BOX: 0})["not_counted"])

    def test_d1_unknown_warehouse_true(self):
        with self.assertRaises(ValueError):
            self.count({}, "EAST")

    def test_d1_false_and_d2_false(self):
        self.assertEqual(self.count({}, "NORTH")["not_counted"], [BOX])

    # D2 not a dict true, rejected
    def test_d2_not_a_dict_true(self):
        with self.assertRaises(ValueError):
            self.count({PIPE, 100})

    # D3 unknown product true, rejected
    def test_d3_unknown_product_true(self):
        with self.assertRaises(KeyError):
            self.count({UNKNOWN_SKU: 0})

    def test_d5_true_accepted(self):
        self.assertEqual(statuses(self.count({PIPE: 98})),
                         {PIPE: "accepted"})

    def test_d5_false_recount(self):
        self.assertEqual(statuses(self.count({PIPE: 97})),
                         {PIPE: "recount"})


if __name__ == "__main__":
    unittest.main()
