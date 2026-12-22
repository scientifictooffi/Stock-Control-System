"""M4 transfer_stock - white-box: concolic testing (15 iterations).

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


class TestTransferStockConcolic(unittest.TestCase):

    # Iteration 0, seed input create
    def test_iteration_0_seed_input_create(self):
        transfer = transfer_stock(make_store(), "PIP-0001", 5, "MAIN",
                                  "NORTH")
        self.assertEqual("pending", transfer.status)

    # Reject iteration 1, negate D6 not enough
    def test_iteration_1_negate_d6_not_enough(self):
        with self.assertRaises(ValueError):
            transfer_stock(make_store(), "PIP-0001", 25, "MAIN", "NORTH")

    # Reject iteration 2, negate D5 warehouse
    def test_iteration_2_negate_d5_warehouse(self):
        with self.assertRaises(ValueError):
            transfer_stock(make_store(), "PIP-0001", 25, "MAIN", "EAST")

    # Reject iteration 3, negate D4 same warehouse
    def test_iteration_3_negate_d4_same_warehouse(self):
        with self.assertRaises(ValueError):
            transfer_stock(make_store(), "PIP-0001", 25, "MAIN", "MAIN")

    # Reject iteration 4, negate D3 quantity
    def test_iteration_4_negate_d3_quantity(self):
        with self.assertRaises(ValueError):
            transfer_stock(make_store(), "PIP-0001", 0, "MAIN", "MAIN")

    def test_iteration_5_negate_d2_product(self):
        with self.assertRaises(KeyError):
            transfer_stock(make_store(), "XYZ-9999", 0, "MAIN", "MAIN")

    # Reject iteration 6, negate D1 not create
    def test_iteration_6_negate_d1_not_create(self):
        with self.assertRaises(KeyError):
            change(make_store(), "dispatch", None)

    def test_iteration_7_negate_d8_transfer_exists(self):
        self.assertEqual("in transit",
                         change(make_store("pending"), "dispatch").status)

    def test_iteration_8_negate_d10_not_dispatch(self):
        self.assertEqual("cancelled",
                         change(make_store("pending"), "cancel").status)

    def test_iteration_9_negate_d11_receive(self):
        self.assertEqual("received",
                         change(make_store("in transit"), "receive").status)

    # Reject iteration 10, negate D9 status not allowed
    def test_iteration_10_negate_d9_status_not_allowed(self):
        with self.assertRaises(ValueError):
            change(make_store("pending"), "receive")

    def test_iteration_11_negate_d7_bad_action(self):
        with self.assertRaises(ValueError):
            change(make_store("pending"), "lose")


class TestTransferConcolicBatches(unittest.TestCase):

    # Iteration 12, negate D12 so the stock has batches
    def test_iteration_12_negate_d12_batches_move(self):
        store = m4_batch_store()
        transfer_stock(store, "PIP-0001", 25, "MAIN", "NORTH")
        self.assertEqual(batch_total(store, "TR0001"), 25)

    def test_iteration_13_receive_moves_batches(self):
        store = m4_batch_store()
        transfer_stock(store, "PIP-0001", 25, "MAIN", "NORTH")
        transfer_stock(store, None, None, None, None, "dispatch", "TR0001")
        transfer_stock(store, None, None, None, None, "receive", "TR0001")
        self.assertEqual(batch_total(store, "NORTH"), 30)


class TestTransferConcolicDelivered(unittest.TestCase):

    # Iteration 14, negate D15 so the batch has a received quantity
    def test_iteration_14_negate_d15_received_given(self):
        store = m4_delivered_store()
        transfer_stock(store, "PIP-0001", 15, "MAIN", "NORTH")
        self.assertEqual(store.batches[-1].received_quantity, 0)


if __name__ == "__main__":
    unittest.main()
