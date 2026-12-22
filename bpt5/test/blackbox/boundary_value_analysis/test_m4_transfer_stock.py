"""M4 transfer_stock - black-box: boundary value analysis.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m4_fixtures import (
    MAIN_QTY, NORTH_QTY, SKU, TODAY, make_store, stock)
from bpt5.test.m4_fixtures import batch_store, batch_total
from bpt5.test.m4_fixtures import delivered_store, received_total
from stock_control.movements.transfers import transfer_stock


class TestTransferStockBoundaryValues(unittest.TestCase):
    def setUp(self):
        self.store = make_store()

    # Reject quantity zero
    def test_quantity_zero_is_rejected(self):
        with self.assertRaises(ValueError):
            transfer_stock(self.store, SKU, 0, "MAIN", "NORTH", date=TODAY)

    def test_quantity_one_is_accepted(self):
        transfer_stock(self.store, SKU, 1, "MAIN", "NORTH", date=TODAY)
        self.assertEqual(stock(self.store, "MAIN"), MAIN_QTY - 1)

    def test_quantity_two_is_accepted(self):
        transfer_stock(self.store, SKU, 2, "MAIN", "NORTH", date=TODAY)
        self.assertEqual(stock(self.store, "MAIN"), MAIN_QTY - 2)

    # Accept quantity one below stock
    def test_quantity_one_below_stock_is_accepted(self):
        transfer_stock(self.store, SKU, MAIN_QTY - 1, "MAIN", "NORTH",
                       date=TODAY)
        self.assertEqual(stock(self.store, "MAIN"), 1)

    # Accept quantity equal to stock
    def test_quantity_equal_to_stock_is_accepted(self):
        transfer_stock(self.store, SKU, MAIN_QTY, "MAIN", "NORTH",
                       date=TODAY)
        self.assertEqual(stock(self.store, "MAIN"), 0)

    def test_quantity_one_above_stock_is_rejected(self):
        with self.assertRaises(ValueError):
            transfer_stock(self.store, SKU, MAIN_QTY + 1, "MAIN", "NORTH",
                           date=TODAY)
        self.assertEqual(stock(self.store, "MAIN"), MAIN_QTY)

    # Random low quantity
    def test_random_low_quantity_is_rejected(self):
        with self.assertRaises(ValueError):
            transfer_stock(self.store, SKU, -7, "MAIN", "NORTH", date=TODAY)

    def test_mid_range_quantity_is_accepted(self):
        transfer_stock(self.store, SKU, 25, "MAIN", "NORTH", date=TODAY)
        self.assertEqual(stock(self.store, "MAIN"), MAIN_QTY - 25)

    # Random high quantity
    def test_random_high_quantity_is_rejected(self):
        with self.assertRaises(ValueError):
            transfer_stock(self.store, SKU, 500, "MAIN", "NORTH",
                           date=TODAY)
        self.assertEqual(stock(self.store, "MAIN"), MAIN_QTY)

    def test_empty_sending_site_is_rejected(self):
        self.store.products[SKU].stock_by_warehouse.pop("NORTH")
        with self.assertRaises(ValueError):
            transfer_stock(self.store, SKU, 1, "NORTH", "MAIN", date=TODAY)

    def test_second_transfer_up_to_what_is_left_is_accepted(self):
        transfer_stock(self.store, SKU, 40, "MAIN", "NORTH", date=TODAY)
        transfer_stock(self.store, SKU, 10, "MAIN", "NORTH", date=TODAY)
        self.assertEqual(stock(self.store, "MAIN"), 0)

    # Reject second transfer one more than left
    def test_second_transfer_one_more_than_left_is_rejected(self):
        transfer_stock(self.store, SKU, 40, "MAIN", "NORTH", date=TODAY)
        with self.assertRaises(ValueError):
            transfer_stock(self.store, SKU, 11, "MAIN", "NORTH", date=TODAY)

    # Full stock received at other site
    def test_full_stock_received_at_other_site(self):
        transfer_stock(self.store, SKU, MAIN_QTY, "MAIN", "NORTH")
        transfer_stock(self.store, None, None, None, None, "dispatch",
                       "TR0001")
        transfer_stock(self.store, None, None, None, None, "receive",
                       "TR0001")
        self.assertEqual(stock(self.store, "MAIN"), 0)
        self.assertEqual(stock(self.store, "NORTH"), NORTH_QTY + MAIN_QTY)

    # Full stock cancelled returns all
    def test_full_stock_cancelled_returns_all(self):
        transfer_stock(self.store, SKU, MAIN_QTY, "MAIN", "NORTH")
        transfer_stock(self.store, None, None, None, None, "cancel",
                       "TR0001")
        self.assertEqual(stock(self.store, "MAIN"), MAIN_QTY)


class TestBatchSplitBoundary(unittest.TestCase):
    """B1 holds 20, so 19, 20 and 21 are the edges of the first batch."""

    def moved(self, quantity):
        store = batch_store()
        transfer_stock(store, SKU, quantity, "MAIN", "NORTH", date=TODAY)
        return {b.batch_id: b.quantity for b in store.batches}

    # B1 - 1 leaves 1 item in B1
    def test_one_less_than_first_batch(self):
        left = self.moved(19)
        self.assertEqual((left["B1"], left["B2"]), (1, 30))

    def test_exactly_first_batch(self):
        left = self.moved(20)
        self.assertEqual((left["B1"], left["B2"]), (0, 30))

    # B1 + 1 also takes 1 from B2
    def test_one_more_than_first_batch(self):
        left = self.moved(21)
        self.assertEqual((left["B1"], left["B2"]), (0, 29))

    def test_random_low_mid_high(self):
        # random low 3, random mid 26, random high 48
        for quantity in (3, 26, 48):
            with self.subTest(quantity=quantity):
                store = batch_store()
                transfer_stock(store, SKU, quantity, "MAIN", "NORTH",
                               date=TODAY)
                self.assertEqual(batch_total(store, "TR0001"), quantity)


class TestMovedDeliveryBoundary(unittest.TestCase):
    """B1 was a delivery of 10, so 9, 10 and 11 are its edges."""

    # 9, 10 and 11 moved, the 20 delivered never change
    def test_one_less_equal_and_one_more_than_b1(self):
        for quantity in (9, 10, 11):
            with self.subTest(quantity=quantity):
                store = delivered_store()
                transfer_stock(store, SKU, quantity, "MAIN", "NORTH")
                self.assertEqual(received_total(store), 20)


if __name__ == "__main__":
    unittest.main()
