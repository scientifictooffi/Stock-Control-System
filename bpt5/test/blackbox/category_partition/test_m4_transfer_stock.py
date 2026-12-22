"""M4 transfer_stock - black-box: category partition (24 frames).

Tools: TSLgenerator, unittest, coverage.py.
"""
import unittest
from bpt5.test.m4_fixtures import (
    MAIN_QTY, NORTH_QTY, SKU, TODAY, UNKNOWN_SKU, add_transfer, make_store,
    snapshot, stock)
from bpt5.test.m4_fixtures import batch_store, batch_total
from stock_control.movements.transfers import transfer_stock


class TestTransferStockCategoryPartition(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    def refused(self, error, *args):
        before = snapshot(self.store)
        with self.assertRaises(error):
            transfer_stock(self.store, *args)
        self.assertEqual(self.store, before)

    def change(self, status, action):
        add_transfer(self.store, status)
        return transfer_stock(self.store, None, None, None, None, action,
                              "TR0001", "alex", TODAY)

    def change_refused(self, status, action):
        add_transfer(self.store, status)
        self.refused(ValueError, None, None, None, None, action, "TR0001")

    # Reject frame 1, unknown action
    def test_frame_01_unknown_action_error(self):
        self.refused(ValueError, SKU, 1, "MAIN", "NORTH", "move")

    # Reject frame 2, unknown product
    def test_frame_02_unknown_product_error(self):
        self.refused(KeyError, UNKNOWN_SKU, 1, "MAIN", "NORTH")

    # Frame 3, quantity equal to stock
    def test_frame_03_quantity_equal_to_stock_single(self):
        transfer_stock(self.store, SKU, MAIN_QTY, "MAIN", "NORTH")
        self.assertEqual(stock(self.store, "MAIN"), 0)

    # Reject frame 4, quantity above stock
    def test_frame_04_quantity_above_stock_error(self):
        self.refused(ValueError, SKU, MAIN_QTY + 1, "MAIN", "NORTH")

    def test_frame_05_quantity_zero_or_negative_error(self):
        self.refused(ValueError, SKU, -4, "MAIN", "NORTH")

    # Reject frame 6, quantity not whole number
    def test_frame_06_quantity_not_whole_number_error(self):
        self.refused(ValueError, SKU, 1.5, "MAIN", "NORTH")

    def test_frame_07_same_warehouse_error(self):
        self.refused(ValueError, SKU, 1, "NORTH", "NORTH")

    def test_frame_08_from_warehouse_unknown_error(self):
        self.refused(ValueError, SKU, 1, "EAST", "NORTH")

    def test_frame_09_to_warehouse_unknown_error(self):
        self.refused(ValueError, SKU, 1, "MAIN", "EAST")

    # Reject frame 10, unknown transfer
    def test_frame_10_unknown_transfer_error(self):
        self.refused(KeyError, None, None, None, None, "receive", "TR0404")

    # Frame 12, create
    def test_frame_12_create(self):
        transfer = transfer_stock(self.store, SKU, 10, "MAIN", "NORTH")
        self.assertEqual(transfer.status, "pending")
        self.assertEqual(stock(self.store, "MAIN"), MAIN_QTY - 10)

    # Frame 13, dispatch pending
    def test_frame_13_dispatch_pending(self):
        self.assertEqual(self.change("pending", "dispatch").status,
                         "in transit")

    def test_frame_14_dispatch_in_transit(self):
        self.change_refused("in transit", "dispatch")

    # Reject frame 15, dispatch received
    def test_frame_15_dispatch_received(self):
        self.change_refused("received", "dispatch")

    def test_frame_16_dispatch_cancelled(self):
        self.change_refused("cancelled", "dispatch")

    # Reject frame 17, receive pending
    def test_frame_17_receive_pending(self):
        self.change_refused("pending", "receive")

    def test_frame_18_receive_in_transit(self):
        self.assertEqual(self.change("in transit", "receive").status,
                         "received")
        self.assertEqual(stock(self.store, "NORTH"), NORTH_QTY + 10)

    def test_frame_19_receive_received(self):
        self.change_refused("received", "receive")

    # Reject frame 20, receive cancelled
    def test_frame_20_receive_cancelled(self):
        self.change_refused("cancelled", "receive")

    # Frame 21, cancel pending
    def test_frame_21_cancel_pending(self):
        self.assertEqual(self.change("pending", "cancel").status,
                         "cancelled")
        self.assertEqual(stock(self.store, "MAIN"), MAIN_QTY)

    # Frame 22, cancel in transit
    def test_frame_22_cancel_in_transit(self):
        self.assertEqual(self.change("in transit", "cancel").status,
                         "cancelled")
        self.assertEqual(stock(self.store, "MAIN"), MAIN_QTY)

    def test_frame_23_cancel_received(self):
        self.change_refused("received", "cancel")

    # Reject frame 24, cancel cancelled
    def test_frame_24_cancel_cancelled(self):
        self.change_refused("cancelled", "cancel")


class TestTransferBatchFrame(unittest.TestCase):

    # Frame 11, batches move with the stock
    def test_frame_11_batches_move_with_stock_single(self):
        store = batch_store()
        transfer_stock(store, SKU, 25, "MAIN", "NORTH", date=TODAY)
        transfer_stock(store, None, None, None, None, "dispatch", "TR0001")
        transfer_stock(store, None, None, None, None, "receive", "TR0001")
        self.assertEqual(batch_total(store, "MAIN"), 25)
        self.assertEqual(batch_total(store, "NORTH"), 30)


if __name__ == "__main__":
    unittest.main()
