"""M2 issue_stock - black-box: boundary value analysis.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m2_fixtures import (
    MAIN_QTY, SKU, TODAY, TOMORROW, YESTERDAY, add_expired_batch, add_hold,
    batch, make_store, snapshot)
from stock_control.models import Batch
from stock_control.movements.issuing import issue_stock


class TestQuantityBoundary(unittest.TestCase):
    def setUp(self):
        self.store = make_store()

    def stock_left(self):
        return self.store.products[SKU].stock_by_warehouse["MAIN"]

    # Reject 0
    def test_quantity_zero_is_rejected(self):
        with self.assertRaises(ValueError):
            issue_stock(self.store, SKU, 0, "MAIN", TODAY)

    def test_quantity_one_is_accepted(self):
        self.assertEqual(issue_stock(self.store, SKU, 1, "MAIN", TODAY), 1)

    # Accept stock - 1
    def test_quantity_stock_minus_one_is_accepted(self):
        issue_stock(self.store, SKU, MAIN_QTY - 1, "MAIN", TODAY)
        self.assertEqual(self.stock_left(), 1)

    # Accept all the stock
    def test_quantity_equal_to_stock_is_accepted(self):
        issue_stock(self.store, SKU, MAIN_QTY, "MAIN", TODAY)
        self.assertEqual(self.stock_left(), 0)

    # Reject stock + 1
    def test_quantity_stock_plus_one_is_rejected(self):
        before = snapshot(self.store)
        with self.assertRaises(ValueError):
            issue_stock(self.store, SKU, MAIN_QTY + 1, "MAIN", TODAY)
        self.assertEqual(self.store, before)

    def test_quantity_stock_plus_one_part_order_is_accepted(self):
        self.assertEqual(
            issue_stock(self.store, SKU, MAIN_QTY + 1, "MAIN", TODAY, True),
            MAIN_QTY)
        self.assertEqual(self.stock_left(), 0)

    # Reject a random low quantity below 1
    def test_random_low_quantity_is_rejected(self):
        with self.assertRaises(ValueError):
            issue_stock(self.store, SKU, -8, "MAIN", TODAY)

    def test_random_mid_range_quantity_is_accepted(self):
        issue_stock(self.store, SKU, MAIN_QTY // 2, "MAIN", TODAY)
        self.assertEqual(self.stock_left(), MAIN_QTY - MAIN_QTY // 2)

    # Reject a random high quantity above the stock
    def test_random_high_quantity_is_rejected(self):
        before = snapshot(self.store)
        with self.assertRaises(ValueError):
            issue_stock(self.store, SKU, MAIN_QTY + 40, "MAIN", TODAY)
        self.assertEqual(self.store, before)


class TestBatchBoundary(unittest.TestCase):
    def setUp(self):
        self.store = make_store()

    # Quantity equal to first batch empties it
    def test_quantity_equal_to_first_batch_empties_it(self):
        issue_stock(self.store, SKU, 3, "MAIN", TODAY)
        self.assertEqual(batch(self.store, "B0002").quantity, 0)
        self.assertEqual(batch(self.store, "B0001").quantity, 4)

    # Quantity first batch plus one uses next batch
    def test_quantity_first_batch_plus_one_uses_next_batch(self):
        issue_stock(self.store, SKU, 4, "MAIN", TODAY)
        self.assertEqual(batch(self.store, "B0002").quantity, 0)
        self.assertEqual(batch(self.store, "B0001").quantity, 3)

    # Quantity equal to batched stock uses batches only
    def test_quantity_equal_to_batched_stock_uses_batches_only(self):
        issue_stock(self.store, SKU, 9, "MAIN", TODAY)
        self.assertNotIn("no batch", self.store.movements[-1].reason)

    def test_quantity_batched_plus_one_uses_unbatched_stock(self):
        issue_stock(self.store, SKU, 10, "MAIN", TODAY)
        self.assertIn("no batch:1", self.store.movements[-1].reason)


class TestUseByBoundary(unittest.TestCase):
    def setUp(self):
        self.store = make_store()
        self.store.batches = [
            Batch("B0010", SKU, "MAIN", 2, "2026-11-03", "2026-11-21"),
            Batch("B0011", SKU, "MAIN", 2, "2026-11-01", "2026-11-21"),
            Batch("B0012", SKU, "MAIN", 2, "2026-10-01", "2026-11-20"),
        ]

    def test_use_by_one_day_earlier_goes_first(self):
        issue_stock(self.store, SKU, 2, "MAIN", TODAY)
        self.assertEqual(batch(self.store, "B0012").quantity, 0)

    def test_same_use_by_earlier_arrival_goes_first(self):
        issue_stock(self.store, SKU, 4, "MAIN", TODAY)
        self.assertEqual(batch(self.store, "B0011").quantity, 0)
        self.assertEqual(batch(self.store, "B0010").quantity, 2)


class TestFreeStockBoundary(unittest.TestCase):
    """Free stock = 10 in stock - 4 held = 6."""

    def setUp(self):
        self.store = make_store()
        add_hold(self.store, 4)

    # Accept free stock - 1
    def test_free_minus_one_is_accepted(self):
        self.assertEqual(issue_stock(self.store, SKU, 5, "MAIN", TODAY), 5)

    def test_free_stock_is_accepted(self):
        self.assertEqual(issue_stock(self.store, SKU, 6, "MAIN", TODAY), 6)

    # Reject free stock + 1
    def test_free_plus_one_is_rejected(self):
        with self.assertRaises(ValueError):
            issue_stock(self.store, SKU, 7, "MAIN", TODAY)

    def test_random_low_mid_high_holds(self):
        # random low 1, random mid 5, random high 9 items held
        for held, request, ok in ((1, 9, True), (5, 6, False),
                                  (9, 1, True)):
            with self.subTest(held=held):
                store = make_store()
                add_hold(store, held)
                if ok:
                    self.assertEqual(
                        issue_stock(store, SKU, request, "MAIN", TODAY),
                        request)
                else:
                    with self.assertRaises(ValueError):
                        issue_stock(store, SKU, request, "MAIN", TODAY)


class TestHoldEndBoundary(unittest.TestCase):
    def setUp(self):
        self.store = make_store()

    # Accept, a hold that ends today no longer counts
    def test_hold_ending_today_does_not_count(self):
        add_hold(self.store, MAIN_QTY, expires=TODAY)
        self.assertEqual(issue_stock(self.store, SKU, 1, "MAIN", TODAY), 1)

    # Reject, a hold that ends tomorrow still counts
    def test_hold_ending_tomorrow_counts(self):
        add_hold(self.store, MAIN_QTY, expires=TOMORROW)
        with self.assertRaises(ValueError):
            issue_stock(self.store, SKU, 1, "MAIN", TODAY)


class TestUseByExpiryBoundary(unittest.TestCase):
    def setUp(self):
        self.store = make_store()

    # Accept use-by today, it is not expired yet
    def test_use_by_today_can_be_sold(self):
        b = add_expired_batch(self.store, 5, use_by=TODAY)
        issue_stock(self.store, SKU, 5, "MAIN", TODAY)
        self.assertEqual(b.quantity, 0)

    def test_use_by_yesterday_is_not_sold(self):
        b = add_expired_batch(self.store, 5, use_by=YESTERDAY)
        issue_stock(self.store, SKU, 5, "MAIN", TODAY)
        self.assertEqual(b.quantity, 5)


class TestExpiredElsewhereBoundary(unittest.TestCase):
    """Free = 15 in stock - 5 held - 5 expired in NORTH = 5."""

    # Accept free
    def test_free_is_accepted(self):
        store = make_store()
        add_hold(store, 5)
        add_expired_batch(store, 5, warehouse="NORTH")
        self.assertEqual(issue_stock(store, SKU, 5, "MAIN", TODAY), 5)

    # Reject free + 1
    def test_free_plus_one_is_rejected(self):
        store = make_store()
        add_hold(store, 5)
        add_expired_batch(store, 5, warehouse="NORTH")
        with self.assertRaises(ValueError):
            issue_stock(store, SKU, 6, "MAIN", TODAY)


class TestExpiredHereBoundary(unittest.TestCase):
    """MAIN 15 with 5 expired, NORTH 20 good, so 10 is the edge."""

    # Accept 10, the good stock in MAIN
    def test_good_stock_here_is_accepted(self):
        store = make_store()
        add_expired_batch(store, 5)
        product = store.products[SKU]
        product.quantity += 20
        product.stock_by_warehouse["NORTH"] = 20
        self.assertEqual(issue_stock(store, SKU, 10, "MAIN", TODAY), 10)

    # Reject 11
    def test_good_stock_here_plus_one_is_rejected(self):
        store = make_store()
        add_expired_batch(store, 5)
        product = store.products[SKU]
        product.quantity += 20
        product.stock_by_warehouse["NORTH"] = 20
        with self.assertRaises(ValueError):
            issue_stock(store, SKU, 11, "MAIN", TODAY)


if __name__ == "__main__":
    unittest.main()
