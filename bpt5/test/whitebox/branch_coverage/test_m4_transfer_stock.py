"""M4 transfer_stock - white-box: branch coverage.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m4_fixtures import (
    MAIN_QTY, NORTH_QTY, SKU, UNKNOWN_SKU, add_transfer, make_store, stock)
from bpt5.test.m4_fixtures import batch_store, batch_total
from bpt5.test.m4_fixtures import delivered_store
from stock_control.movements.transfers import transfer_stock


class TestTransferStockBranchCoverage(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    def change(self, action, transfer_id="TR0001"):
        return transfer_stock(self.store, None, None, None, None, action,
                              transfer_id)

    def test_branch_d2_product_true(self):
        with self.assertRaises(KeyError):
            transfer_stock(self.store, UNKNOWN_SKU, 1, "MAIN", "NORTH")

    # Reject branch D3 quantity true
    def test_branch_d3_quantity_true(self):
        with self.assertRaises(ValueError):
            transfer_stock(self.store, SKU, False, "MAIN", "NORTH")

    # Reject branch D4 same warehouse true
    def test_branch_d4_same_warehouse_true(self):
        with self.assertRaises(ValueError):
            transfer_stock(self.store, SKU, 1, "MAIN", "MAIN")

    # Reject branch D5 warehouse true
    def test_branch_d5_warehouse_true(self):
        with self.assertRaises(ValueError):
            transfer_stock(self.store, SKU, 1, "SOUTH", "NORTH")

    # Reject branch D6 not enough true
    def test_branch_d6_not_enough_true(self):
        with self.assertRaises(ValueError):
            transfer_stock(self.store, SKU, NORTH_QTY + 1, "NORTH", "MAIN")

    # Branch D1 true D2 to D6 false create
    def test_branch_d1_true_d2_to_d6_false_create(self):
        transfer_stock(self.store, SKU, 5, "MAIN", "NORTH")
        self.assertEqual(stock(self.store, "MAIN"), MAIN_QTY - 5)

    # Reject branch D1 false D7 true
    def test_branch_d1_false_d7_true(self):
        with self.assertRaises(ValueError):
            self.change("deliver")

    def test_branch_d8_true(self):
        with self.assertRaises(KeyError):
            self.change("receive", "TR0042")

    def test_branch_d9_true(self):
        add_transfer(self.store, "pending")
        with self.assertRaises(ValueError):
            self.change("receive")

    def test_branch_d10_true_dispatch(self):
        add_transfer(self.store, "pending")
        self.assertEqual(self.change("dispatch").status, "in transit")

    # Branch D10 false D11 true receive
    def test_branch_d10_false_d11_true_receive(self):
        add_transfer(self.store, "in transit")
        self.assertEqual(self.change("receive").status, "received")
        self.assertEqual(stock(self.store, "NORTH"), NORTH_QTY + 10)

    def test_branch_d10_false_d11_false_cancel(self):
        add_transfer(self.store, "in transit")
        self.assertEqual(self.change("cancel").status, "cancelled")
        self.assertEqual(stock(self.store, "MAIN"), MAIN_QTY)


class TestTransferBatchBranches(unittest.TestCase):

    # Loop stops early (remaining == 0 True) and batch moved (True)
    def test_stop_early_and_move(self):
        store = batch_store()
        transfer_stock(store, SKU, 5, "MAIN", "NORTH")
        transfer_stock(store, None, None, None, None, "cancel", "TR0001")
        self.assertEqual(batch_total(store, "MAIN"), 50)

    def test_all_batches_used_and_others_not_moved(self):
        store = batch_store()
        transfer_stock(store, SKU, MAIN_QTY, "MAIN", "NORTH")
        transfer_stock(store, None, None, None, None, "dispatch", "TR0001")
        transfer_stock(store, None, None, None, None, "receive", "TR0001")
        self.assertEqual(batch_total(store, "NORTH"), 55)
        self.assertEqual(batch_total(store, "MAIN"), 0)


class TestTransferReceivedBranches(unittest.TestCase):

    # No received quantity (True), the moved part has none either
    def test_received_none_true(self):
        store = batch_store()
        transfer_stock(store, SKU, 5, "MAIN", "NORTH")
        self.assertIsNone(store.batches[-1].received_quantity)

    def test_received_given_false(self):
        store = delivered_store()
        transfer_stock(store, SKU, 5, "MAIN", "NORTH")
        self.assertEqual(store.batches[-1].received_quantity, 0)


if __name__ == "__main__":
    unittest.main()
