"""M6 check_expiry - white-box: condition testing.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m6_fixtures import TODAY, one_batch_store
from bpt5.test.m6_fixtures import transit_store
from stock_control.movements.batches import check_expiry


class TestCheckExpiryConditionTesting(unittest.TestCase):

    def days(self, value):
        return check_expiry(one_batch_store("2026-12-03"), TODAY, value)

    def batch(self, quantity, use_by):
        return check_expiry(one_batch_store(use_by, quantity), TODAY, 7)

    # D1 conditions FFF, whole number
    def test_d1_fff_whole_number(self):
        self.assertEqual(len(self.days(7)["expiring"]), 1)

    def test_d1_fft_zero(self):
        with self.assertRaises(ValueError):
            self.days(0)

    def test_d1_ftf_true(self):
        with self.assertRaises(ValueError):
            self.days(True)

    # D1 conditions FTT, false, rejected
    def test_d1_ftt_false(self):
        with self.assertRaises(ValueError):
            self.days(False)

    def test_d1_tff_positive_float(self):
        with self.assertRaises(ValueError):
            self.days(3.5)

    # D1 conditions TFT, negative float, rejected
    def test_d1_tft_negative_float(self):
        with self.assertRaises(ValueError):
            self.days(-3.5)

    # D3 conditions TT, empty and no use by
    def test_d3_tt_empty_and_no_use_by(self):
        self.assertEqual(self.batch(0, None)["expiring"], [])

    # D3 conditions TF, empty with use by
    def test_d3_tf_empty_with_use_by(self):
        self.assertEqual(self.batch(0, "2026-12-03")["expiring"], [])

    def test_d3_ft_stock_no_use_by(self):
        self.assertEqual(self.batch(5, None)["expiring"], [])

    # D3 conditions FF, stock with use by
    def test_d3_ff_stock_with_use_by(self):
        self.assertEqual(len(self.batch(5, "2026-12-03")["expiring"]), 1)

    # D5 is true, D6 not reached
    def test_d5_true_d6_not_reached(self):
        result = self.batch(5, "2026-11-29")
        self.assertEqual((len(result["expired"]), result["expiring"]), (1, []))

    # D5 is false, D6 true
    def test_d5_false_d6_true(self):
        result = self.batch(5, "2026-12-07")
        self.assertEqual((result["expired"], len(result["expiring"])), ([], 1))

    def test_d5_false_d6_false(self):
        result = self.batch(5, "2026-12-08")
        self.assertEqual((result["expired"], result["expiring"]), ([], []))

    # D2 is true, bad today, rejected
    def test_d2_true_bad_today(self):
        with self.assertRaises(ValueError):
            check_expiry(one_batch_store("2026-12-03"), "2026/11/30", 7)

    def test_d4_true_bad_use_by(self):
        with self.assertRaises(ValueError):
            self.batch(5, "2026-12-3")


class TestCheckExpiryInTransitCondition(unittest.TestCase):

    # D3 conditions F, F, T, batch is in transit
    def test_d3_fft_in_transit(self):
        store = transit_store()
        before = store.batches[0].quantity
        result = check_expiry(store, "2026-11-30", 7)
        self.assertEqual(result["expired"], [])
        self.assertEqual(result["expiring"], [])
        self.assertEqual(store.batches[0].quantity, before)


if __name__ == "__main__":
    unittest.main()
