"""M3 adjust_stock - white-box: condition testing.

D1 product is None. D2 reason not damaged, lost or count error.
D3 C1 or C2 or C3: C1 = change not an int, C2 = change is a bool,
C3 = change == 0. Rows (T, -, -), (F, T, -), (F, F, T), (F, F, F).
D4 warehouse unknown. D5 stock + change < 0.
D6 C4 or C5: C4 = change over 10% of stock, C5 = value over 500 pounds.
Rows (T, -), (F, T), (F, F).
D7 C6 or C7 or C8: C6 = no such user, C7 = not a manager, C8 = not active.
Rows (T, -, -), (F, T, -), (F, F, T), (F, F, F).
D8 approved_by not given (note without approver).

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m3_fixtures import (
    DEAR_SKU, MAIN_QTY, SKU, TODAY, UNKNOWN_SKU, make_store)
from bpt5.test.m3_fixtures import batch_left, batch_store
from stock_control.movements.adjustments import adjust_stock


class TestAdjustStockConditionTesting(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    def adjust(self, change=-2, reason="damaged", warehouse="MAIN",
               approved_by=None, sku=SKU):
        return adjust_stock(self.store, sku, change, reason, warehouse,
                            TODAY, approved_by)

    def test_d1_true(self):
        with self.assertRaises(KeyError):
            self.adjust(sku=UNKNOWN_SKU)

    # D2 is true and false
    def test_d2_true_and_false(self):
        with self.assertRaises(ValueError):
            self.adjust(reason="Damaged")
        for reason in ("damaged", "lost", "count error"):
            self.adjust(reason=reason)

    # D3 conditions T, not int, rejected
    def test_d3_t_not_int(self):
        with self.assertRaises(ValueError):
            self.adjust(change=-2.0)

    def test_d3_ft_bool(self):
        with self.assertRaises(ValueError):
            self.adjust(change=False)

    # D3 conditions FFT, zero, rejected
    def test_d3_fft_zero(self):
        with self.assertRaises(ValueError):
            self.adjust(change=0)

    # D3 conditions FFF, whole not zero
    def test_d3_fff_whole_not_zero(self):
        self.assertEqual(self.adjust(change=1), MAIN_QTY + 1)

    # D4 is true, rejected
    def test_d4_true(self):
        with self.assertRaises(ValueError):
            self.adjust(warehouse="EAST")

    # D5 is true, rejected
    def test_d5_true(self):
        with self.assertRaises(ValueError):
            self.adjust(change=-(MAIN_QTY + 1), approved_by="kim")

    def test_d5_false_stock_to_zero(self):
        self.assertEqual(self.adjust(change=-MAIN_QTY, approved_by="kim"), 0)

    # D6 conditions T, over 10 percent, rejected
    def test_d6_t_over_10_percent(self):
        with self.assertRaises(ValueError):
            self.adjust(change=-6)

    def test_d6_ft_over_500_pounds(self):
        with self.assertRaises(ValueError):
            self.adjust(sku=DEAR_SKU, change=-3)

    def test_d6_ff_small(self):
        self.assertEqual(self.adjust(change=-5), MAIN_QTY - 5)

    def test_d7_t_no_such_user(self):
        with self.assertRaises(ValueError):
            self.adjust(change=-10, approved_by="nobody")

    def test_d7_ft_not_a_manager(self):
        with self.assertRaises(ValueError):
            self.adjust(change=-10, approved_by="sam")

    # D7 conditions FFT, inactive, rejected
    def test_d7_fft_inactive(self):
        with self.assertRaises(ValueError):
            self.adjust(change=-10, approved_by="lee")

    # D7 conditions FFF, active manager
    def test_d7_fff_active_manager(self):
        self.assertEqual(self.adjust(change=-10, approved_by="kim"),
                         MAIN_QTY - 10)

    # D8 is true and false
    def test_d8_true_and_false(self):
        self.adjust()
        self.assertEqual(self.store.movements[-1].reason, "damaged")
        self.adjust(approved_by="kim")
        self.assertEqual(self.store.movements[-1].reason,
                         "damaged, approved by kim")


class TestWriteOffBatchFilter(unittest.TestCase):
    """b.sku == sku and b.warehouse == warehouse and b.quantity > 0"""

    def write_off(self, store):
        adjust_stock(store, SKU, -3, "damaged", "MAIN", TODAY)
        return batch_left(store)

    # Other product (F, -, -), batch not used
    def test_other_product_f(self):
        store = batch_store()
        store.batches[0].sku = DEAR_SKU
        self.assertEqual(self.write_off(store), {"B1": 20, "B2": 27})

    def test_other_warehouse_t_f(self):
        store = batch_store()
        store.batches[0].warehouse = "NORTH"
        self.assertEqual(self.write_off(store), {"B1": 20, "B2": 27})

    # Empty batch (T, T, F) is skipped
    def test_empty_batch_t_t_f(self):
        store = batch_store()
        store.batches[0].quantity = 0
        self.assertEqual(self.write_off(store), {"B1": 0, "B2": 27})

    def test_all_true(self):
        self.assertEqual(self.write_off(batch_store()),
                         {"B1": 17, "B2": 30})


if __name__ == "__main__":
    unittest.main()
