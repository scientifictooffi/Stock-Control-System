"""M2 issue_stock - white-box: condition testing.

Decision numbers follow docs/research/M2_issue_stock.md.
D1 product is None.
D2 C1 or C2 or C3: C1 = quantity not an int, C2 = quantity is a bool,
C3 = quantity <= 0. Rows (T, -, -), (F, T, -), (F, F, T), (F, F, F).
D3 warehouse unknown. D4 date not valid.
D5 hold counts: same product and active and ends after the date.
Rows (F, -, -), (T, F, -), (T, T, F), (T, T, T).
D6 batch skipped: other product or empty. Rows (T, -), (F, T), (F, F).
D7 batch expired: has a use-by date and it is before the date.
Rows (F, -), (T, F), (T, T). D7a expired batch is in this warehouse.
D7b good batch is in this warehouse.
D8 quantity > free stock. D9 part orders not allowed. D10 free stock == 0.
D12 nothing left to issue (stops the loop). D13 stock left with no batch.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m2_fixtures import (
    MAIN_QTY, OTHER_SKU, SKU, TODAY, TOMORROW, UNKNOWN_SKU, YESTERDAY,
    add_expired_batch, add_hold, batch, make_store)
from stock_control.models import Batch
from stock_control.movements.issuing import issue_stock


class TestIssueStockConditionTesting(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    def issue(self, quantity=3, warehouse="MAIN", partial=False, sku=SKU):
        return issue_stock(self.store, sku, quantity, warehouse, TODAY,
                           partial)

    def test_d1_true(self):
        with self.assertRaises(KeyError):
            self.issue(sku=UNKNOWN_SKU)

    def test_d2_t_not_int(self):
        with self.assertRaises(ValueError):
            self.issue(quantity=2.0)

    # D2 conditions FT, bool, rejected
    def test_d2_ft_bool(self):
        with self.assertRaises(ValueError):
            self.issue(quantity=True)

    def test_d2_fft_not_above_zero(self):
        with self.assertRaises(ValueError):
            self.issue(quantity=0)

    def test_d2_fff_whole_above_zero(self):
        self.assertEqual(self.issue(quantity=1), 1)

    # D3 is true, rejected
    def test_d3_true(self):
        with self.assertRaises(ValueError):
            self.issue(warehouse="EAST")

    def test_d8_false(self):
        self.assertEqual(self.issue(quantity=MAIN_QTY), MAIN_QTY)

    def test_d8_true_d9_true(self):
        with self.assertRaises(ValueError):
            self.issue(quantity=MAIN_QTY + 1)

    # D8 is true, D9 false D10 true, rejected
    def test_d8_true_d9_false_d10_true(self):
        with self.assertRaises(ValueError):
            self.issue(quantity=1, warehouse="NORTH", partial=True)

    # D8 is true, D9 false D10 false
    def test_d8_true_d9_false_d10_false(self):
        self.assertEqual(self.issue(quantity=MAIN_QTY + 1, partial=True),
                         MAIN_QTY)

    # Filter rows
    def test_filter_rows(self):
        self.store.batches.append(
            Batch("B0005", SKU, "NORTH", 9, "2026-10-01", "2026-11-12"))
        self.store.batches.append(
            Batch("B0006", SKU, "MAIN", 0, "2026-10-01", "2026-11-12"))
        self.issue(quantity=3)
        self.assertEqual(batch(self.store, "B0004").quantity, 5)
        self.assertEqual(batch(self.store, "B0005").quantity, 9)
        self.assertEqual(batch(self.store, "B0006").quantity, 0)
        self.assertEqual(batch(self.store, "B0002").quantity, 0)
        self.assertEqual(self.store.products[OTHER_SKU].quantity, 5)

    # D12 is true, stops early
    def test_d12_true_stops_early(self):
        self.issue(quantity=3)
        self.assertEqual(batch(self.store, "B0001").quantity, 4)
        self.assertEqual(batch(self.store, "B0003").quantity, 2)

    # D13 is true and false
    def test_d13_true_and_false(self):
        self.store.batches = []
        self.issue(quantity=2)
        self.assertIn("no batch:2", self.store.movements[-1].reason)
        self.store = make_store()
        self.issue(quantity=2)
        self.assertNotIn("no batch", self.store.movements[-1].reason)

    # Filter leaves empty batch out of the note
    def test_filter_leaves_empty_batch_out_of_the_note(self):
        self.store.batches.append(
            Batch("B0006", SKU, "MAIN", 0, "2026-10-01", "2026-11-12"))
        self.issue(quantity=3)
        self.assertEqual(self.store.movements[-1].reason,
                         "issued from B0002:3")

    # D8 is true, D9 false movement has amount issued
    def test_d8_true_d9_false_movement_has_amount_issued(self):
        self.issue(quantity=MAIN_QTY + 4, partial=True)
        self.assertEqual(self.store.movements[-1].quantity, MAIN_QTY)


class TestHoldCondition(unittest.TestCase):
    """reservation.sku == sku and status == "active" and ends after today"""

    def issued_with(self, **hold):
        store = make_store()
        add_hold(store, MAIN_QTY, **hold)
        return issue_stock(store, SKU, MAIN_QTY, "MAIN", TODAY, True)

    # Accept other product (F, -, -), hold ignored
    def test_other_product_f(self):
        store = make_store()
        add_hold(store, MAIN_QTY, sku="TAP-0001")
        self.assertEqual(
            issue_stock(store, SKU, MAIN_QTY, "MAIN", TODAY), MAIN_QTY)

    def test_not_active_t_f(self):
        self.assertEqual(self.issued_with(status="expired"), MAIN_QTY)

    # Accept hold already ended (T, T, F)
    def test_ended_t_t_f(self):
        self.assertEqual(self.issued_with(expires=TODAY), MAIN_QTY)

    # Reject all true (T, T, T), everything is held
    def test_all_true(self):
        with self.assertRaises(ValueError):
            self.issued_with(expires=TOMORROW)


class TestExpiredCondition(unittest.TestCase):
    """use_by_date is not None and use_by_date < today"""

    def left_in(self, use_by):
        store = make_store()
        b = add_expired_batch(store, 3, use_by=use_by)
        issue_stock(store, SKU, MAIN_QTY, "MAIN", TODAY)
        return b.quantity

    # No use-by date (F, -), batch can be sold
    def test_no_use_by_f(self):
        self.assertLess(self.left_in(None), 3)

    def test_use_by_later_t_f(self):
        self.assertLess(self.left_in(TOMORROW), 3)

    # Expired (T, T), batch is not sold
    def test_expired_t_t(self):
        self.assertEqual(self.left_in(YESTERDAY), 3)


class TestBatchSkipCondition(unittest.TestCase):
    """b.sku != sku or b.quantity <= 0"""

    # Other product (T, -), skipped
    def test_other_product_t(self):
        store = make_store()
        self.assertEqual(issue_stock(store, SKU, 5, "MAIN", TODAY), 5)
        self.assertEqual(batch(store, "B0004").quantity, 5)

    def test_empty_batch_f_t(self):
        store = make_store()
        batch(store, "B0002").quantity = 0
        issue_stock(store, SKU, 3, "MAIN", TODAY)
        self.assertEqual(batch(store, "B0001").quantity, 1)

    # Expired in another warehouse, counted but not in this warehouse
    def test_expired_other_warehouse(self):
        store = make_store()
        add_hold(store, 5)
        add_expired_batch(store, 5, warehouse="NORTH")
        with self.assertRaises(ValueError):
            issue_stock(store, SKU, 6, "MAIN", TODAY)


class TestExpiredHereCondition(unittest.TestCase):

    # Expired and in this warehouse (T, T), not counted as stock here
    def test_expired_here_t_t(self):
        store = make_store()
        add_expired_batch(store, 5)
        product = store.products[SKU]
        product.quantity += 20
        product.stock_by_warehouse["NORTH"] = 20
        with self.assertRaises(ValueError):
            issue_stock(store, SKU, 11, "MAIN", TODAY)


if __name__ == "__main__":
    unittest.main()
