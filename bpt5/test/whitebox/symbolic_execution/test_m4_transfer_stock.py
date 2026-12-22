"""M4 transfer_stock - white-box: symbolic execution (12 leaves).

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m4_fixtures import batch_store as m4_batch_store, batch_total
from bpt5.test.m4_fixtures import delivered_store as m4_delivered_store
from stock_control.models import Product, Transfer, Warehouse
from stock_control.movements.transfers import transfer_stock
from stock_control.store import Store


def make_store(status=None):
    store = Store()
    store.warehouses["MAIN"] = Warehouse("MAIN", "Main warehouse")
    store.warehouses["NORTH"] = Warehouse("NORTH", "North warehouse")
    store.products["PIP-0001"] = Product(
        "PIP-0001", "Pipe", "Plumbing", 4.5, quantity=20,
        stock_by_warehouse={"MAIN": 20})
    if status is not None:
        store.products["PIP-0001"].stock_by_warehouse["MAIN"] = 15
        store.transfers["TR0001"] = Transfer(
            "TR0001", "PIP-0001", 5, "MAIN", "NORTH", status)
    return store


def change(store, action, transfer_id="TR0001"):
    return transfer_stock(store, None, None, None, None, action,
                          transfer_id, "alex", "2026-11-23")


class TestTransferStockSymbolicExecution(unittest.TestCase):

    def test_leaf_l1_pc_unknown_sku(self):
        with self.assertRaises(KeyError):
            transfer_stock(make_store(), "XYZ-9999", 5, "MAIN", "NORTH")

    # Leaf 2, quantity not positive, rejected
    def test_leaf_l2_pc_quantity_not_positive(self):
        with self.assertRaises(ValueError):
            transfer_stock(make_store(), "PIP-0001", 0, "MAIN", "NORTH")

    # Leaf 3, same warehouse, rejected
    def test_leaf_l3_pc_same_warehouse(self):
        with self.assertRaises(ValueError):
            transfer_stock(make_store(), "PIP-0001", 5, "MAIN", "MAIN")

    # Leaf 4, unknown warehouse, rejected
    def test_leaf_l4_pc_unknown_warehouse(self):
        with self.assertRaises(ValueError):
            transfer_stock(make_store(), "PIP-0001", 5, "MAIN", "EAST")

    # Leaf 5, not enough stock, rejected
    def test_leaf_l5_pc_not_enough_stock(self):
        with self.assertRaises(ValueError):
            transfer_stock(make_store(), "PIP-0001", 21, "MAIN", "NORTH")

    def test_leaf_l6_pc_create_rules_hold(self):
        store = make_store()
        transfer = transfer_stock(store, "PIP-0001", 5, "MAIN", "NORTH")
        self.assertEqual("pending", transfer.status)
        self.assertEqual(15, store.products["PIP-0001"].stock_by_warehouse[
            "MAIN"])

    def test_leaf_l7_pc_bad_action(self):
        with self.assertRaises(ValueError):
            change(make_store("pending"), "return")

    def test_leaf_l8_pc_unknown_transfer(self):
        with self.assertRaises(KeyError):
            change(make_store(), "dispatch")

    # Leaf 9, status not allowed, rejected
    def test_leaf_l9_pc_status_not_allowed(self):
        with self.assertRaises(ValueError):
            change(make_store("received"), "cancel")

    def test_leaf_l10_pc_dispatch(self):
        self.assertEqual("in transit",
                         change(make_store("pending"), "dispatch").status)

    # Leaf 11, receive
    def test_leaf_l11_pc_receive(self):
        store = make_store("in transit")
        self.assertEqual("received", change(store, "receive").status)
        self.assertEqual(5, store.products["PIP-0001"].stock_by_warehouse[
            "NORTH"])

    # Leaf 12, cancel
    def test_leaf_l12_pc_cancel(self):
        store = make_store("in transit")
        self.assertEqual("cancelled", change(store, "cancel").status)
        self.assertEqual(20, store.products["PIP-0001"].stock_by_warehouse[
            "MAIN"])


class TestTransferSymbolicBatches(unittest.TestCase):

    # Leaf L13, QTY <= B1 so one batch is split
    def test_leaf_split_first_batch(self):
        store = m4_batch_store()
        transfer_stock(store, "PIP-0001", 5, "MAIN", "NORTH")
        self.assertEqual(batch_total(store, "TR0001"), 5)

    def test_leaf_cancel_returns_batches(self):
        # PC is ACTION = cancel & status pending, batches go back to FROM
        store = m4_batch_store()
        transfer_stock(store, "PIP-0001", 25, "MAIN", "NORTH")
        transfer_stock(store, None, None, None, None, "cancel", "TR0001")
        self.assertEqual(batch_total(store, "MAIN"), 50)


class TestTransferSymbolicDelivered(unittest.TestCase):

    # PC is R given, so the moved part gets R = 0
    def test_leaf_l6_delivered_batch(self):
        store = m4_delivered_store()
        transfer_stock(store, "PIP-0001", 15, "MAIN", "NORTH")
        self.assertEqual(
            [b.received_quantity for b in store.batches], [10, 10, 0, 0])


if __name__ == "__main__":
    unittest.main()
