"""M1 receive_stock - white-box: path coverage (9 paths, V(G) = 7).

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m1_fixtures import (
    ACTIVE_SKU, ARCHIVED_SKU, START_QTY, TODAY, UNKNOWN_SKU, make_store,
    snapshot)
from bpt5.test.m1_fixtures import ACTIVE_SKU as M1_SKU, make_store as m1_store
from stock_control.movements.receiving import receive_stock


class TestReceiveStockPathCoverage(unittest.TestCase):

    def setUp(self):
        self.store = make_store()
        self.before = snapshot(self.store)

    def assert_path_refused(self, error, message, *args):
        with self.assertRaises(error) as ctx:
            receive_stock(self.store, *args)
        self.assertIn(message, str(ctx.exception))
        self.assertEqual(self.store, self.before)

    def assert_path_accepted(self, *args):
        result = receive_stock(self.store, *args)
        self.assertEqual(result, START_QTY + args[1])
        self.assertEqual(len(self.store.batches), 1)
        self.assertEqual(len(self.store.movements), 1)
        return result

    # Path 1, unknown product
    def test_path_1_unknown_product(self):
        self.assert_path_refused(
            KeyError, "does not exist", UNKNOWN_SKU, 5, "MAIN", TODAY)

    def test_path_2_not_active(self):
        self.assert_path_refused(
            ValueError, "not active", ARCHIVED_SKU, 5, "MAIN", TODAY)

    def test_path_3_bad_quantity(self):
        self.assert_path_refused(
            ValueError, "quantity", ACTIVE_SKU, True, "MAIN", TODAY)

    # Path 4, unknown warehouse
    def test_path_4_unknown_warehouse(self):
        self.assert_path_refused(
            ValueError, "warehouse", ACTIVE_SKU, 5, "EAST", TODAY)

    def test_path_5_bad_date(self):
        self.assert_path_refused(
            ValueError, "date must be", ACTIVE_SKU, 5, "MAIN", "7 Nov 2026")

    # Path 5, bad date compact
    def test_path_5_bad_date_compact(self):
        self.assert_path_refused(
            ValueError, "date must be", ACTIVE_SKU, 5, "MAIN", "20261107")

    # Path 6, success no use by
    def test_path_6_success_no_use_by(self):
        self.assert_path_accepted(ACTIVE_SKU, 5, "MAIN", TODAY)
        self.assertIsNone(self.store.batches[0].use_by_date)

    def test_path_7_bad_use_by(self):
        self.assert_path_refused(
            ValueError, "use-by date must be",
            ACTIVE_SKU, 5, "MAIN", TODAY, "2026-11-99")

    # Path 7, bad use by compact
    def test_path_7_bad_use_by_compact(self):
        self.assert_path_refused(
            ValueError, "use-by date must be",
            ACTIVE_SKU, 5, "MAIN", TODAY, "20261201")

    # Path 8, use by in past
    def test_path_8_use_by_in_past(self):
        self.assert_path_refused(
            ValueError, "in the past",
            ACTIVE_SKU, 5, "MAIN", TODAY, "2026-01-01")

    # Path 9, success
    def test_path_9_success(self):
        self.assert_path_accepted(ACTIVE_SKU, 5, "NORTH", TODAY, "2027-01-01")
        self.assertEqual(self.store.batches[0].use_by_date, "2027-01-01")


class TestReceivePathBatchCost(unittest.TestCase):

    # Path 9 again, the new batch keeps the cost and amount
    def test_path_9_batch_keeps_cost(self):
        store = m1_store()
        receive_stock(store, M1_SKU, 7, "MAIN", "2026-11-07", "2026-12-01")
        batch = store.batches[-1]
        self.assertEqual((batch.cost, batch.received_quantity), (6.0, 7))

    def test_path_6_no_use_by_batch_keeps_cost(self):
        store = m1_store()
        receive_stock(store, M1_SKU, 7, "MAIN", "2026-11-07")
        batch = store.batches[-1]
        self.assertEqual((batch.cost, batch.received_quantity), (6.0, 7))


if __name__ == "__main__":
    unittest.main()
