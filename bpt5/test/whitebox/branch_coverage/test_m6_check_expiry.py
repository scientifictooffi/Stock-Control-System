"""M6 check_expiry - white-box: branch coverage.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m6_fixtures import TODAY, ids, make_store, one_batch_store
from bpt5.test.m6_fixtures import transit_store
from stock_control.movements.batches import check_expiry
from stock_control.store import Store


class TestCheckExpiryBranchCoverage(unittest.TestCase):

    def test_branch_d1_true(self):
        with self.assertRaises(ValueError):
            check_expiry(make_store(), TODAY, -1)

    # Reject branch D2 true
    def test_branch_d2_true(self):
        with self.assertRaises(ValueError):
            check_expiry(make_store(), "today", 7)

    # Branch l1 skip l2 skip
    def test_branch_l1_skip_l2_skip(self):
        result = check_expiry(Store(), TODAY, 7)
        self.assertEqual((result["expiring"], result["expired"]), ([], []))

    # Branch D3 true
    def test_branch_d3_true(self):
        result = check_expiry(one_batch_store(None), TODAY, 7)
        self.assertEqual(result["expiring"], [])

    def test_branch_d4_true(self):
        with self.assertRaises(ValueError):
            check_expiry(one_batch_store("2026-02-30"), TODAY, 7)

    # Branch D3 false D5 true D6 true D6 false l2 enter
    def test_branch_d3_false_d5_true_d6_true_d6_false_l2_enter(self):
        result = check_expiry(make_store(), TODAY, 7)
        self.assertEqual(ids(result["expired"]), ["B1"])
        self.assertEqual(ids(result["expiring"]), ["B2", "B3"])
        self.assertNotIn("B4", ids(result["expiring"]))


class TestCheckExpiryInTransitBranch(unittest.TestCase):

    # Skip branch True because the batch is in transit
    def test_in_transit_true(self):
        store = transit_store()
        before = store.batches[0].quantity
        result = check_expiry(store, "2026-11-30", 7)
        self.assertEqual(result["expired"], [])
        self.assertEqual(result["expiring"], [])
        self.assertEqual(store.batches[0].quantity, before)


if __name__ == "__main__":
    unittest.main()
