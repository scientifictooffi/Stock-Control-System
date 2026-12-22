"""M4 transfer_stock - white-box: statement coverage.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m4_fixtures import (
    MAIN_QTY, NORTH_QTY, SKU, TODAY, UNKNOWN_SKU, add_transfer, make_store,
    stock)
from bpt5.test.m4_fixtures import batch_store, batch_total
from bpt5.test.m4_fixtures import delivered_store
from stock_control.movements.transfers import transfer_stock


class TestTransferStockStatementCoverage(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    def change(self, action, transfer_id="TR0001"):
        return transfer_stock(self.store, None, None, None, None, action,
                              transfer_id, "alex", TODAY)

    def test_statement_raise_unknown_product(self):
        with self.assertRaises(KeyError):
            transfer_stock(self.store, UNKNOWN_SKU, 1, "MAIN", "NORTH")

    def test_statement_raise_quantity(self):
        with self.assertRaises(ValueError):
            transfer_stock(self.store, SKU, 0, "MAIN", "NORTH")

    # Statement raise same warehouse
    def test_statement_raise_same_warehouse(self):
        with self.assertRaises(ValueError):
            transfer_stock(self.store, SKU, 1, "NORTH", "NORTH")

    # Statement raise unknown warehouse
    def test_statement_raise_unknown_warehouse(self):
        with self.assertRaises(ValueError):
            transfer_stock(self.store, SKU, 1, "MAIN", "EAST")

    # Statement raise not enough stock
    def test_statement_raise_not_enough_stock(self):
        with self.assertRaises(ValueError):
            transfer_stock(self.store, SKU, MAIN_QTY + 1, "MAIN", "NORTH")

    def test_statements_create(self):
        transfer = transfer_stock(self.store, SKU, 10, "MAIN", "NORTH",
                                  date=TODAY)
        self.assertEqual(transfer.status, "pending")
        self.assertIs(self.store.transfers["TR0001"], transfer)

    # Statement raise action
    def test_statement_raise_action(self):
        with self.assertRaises(ValueError):
            self.change("move")

    def test_statement_raise_unknown_transfer(self):
        with self.assertRaises(KeyError):
            self.change("dispatch")

    # Statement raise wrong status
    def test_statement_raise_wrong_status(self):
        add_transfer(self.store, "received")
        with self.assertRaises(ValueError):
            self.change("cancel")

    # Statements dispatch
    def test_statements_dispatch(self):
        add_transfer(self.store, "pending")
        self.assertEqual(self.change("dispatch").status, "in transit")

    def test_statements_receive(self):
        add_transfer(self.store, "in transit")
        self.assertEqual(self.change("receive").status, "received")
        self.assertEqual(stock(self.store, "NORTH"), NORTH_QTY + 10)

    # Statements cancel
    def test_statements_cancel(self):
        add_transfer(self.store, "pending")
        self.assertEqual(self.change("cancel").status, "cancelled")
        self.assertEqual(stock(self.store, "MAIN"), MAIN_QTY)


class TestTransferStatementsBatches(unittest.TestCase):

    # Runs the batch lines of create and receive
    def test_batch_lines(self):
        store = batch_store()
        transfer_stock(store, SKU, 25, "MAIN", "NORTH", date=TODAY)
        transfer_stock(store, None, None, None, None, "dispatch", "TR0001")
        transfer_stock(store, None, None, None, None, "receive", "TR0001")
        self.assertEqual(batch_total(store, "NORTH"), 30)


class TestTransferStatementsDelivered(unittest.TestCase):

    # Runs the line for a batch with a received quantity
    def test_moved_part_has_received_zero(self):
        store = delivered_store()
        transfer_stock(store, SKU, 5, "MAIN", "NORTH")
        self.assertEqual(store.batches[-1].received_quantity, 0)


if __name__ == "__main__":
    unittest.main()
