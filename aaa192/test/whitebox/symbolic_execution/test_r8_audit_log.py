"""R8 query_audit_log and record - white-box: symbolic execution.

One test per leaf in docs/research/R8_audit_log.md.
"""
import unittest

from aaa192.test.r8_fixtures import make_store, one_entry, view
from stock_control.reporting.audit import query_audit_log, record


class TestAuditLogSymbolicExecution(unittest.TestCase):

    def test_leaf_w1(self):
        with self.assertRaises(ValueError):
            record(make_store(), "", "add", "TLS-0001")

    def test_leaf_w2(self):
        with self.assertRaises(ValueError):
            record(make_store(), "manager", "view", "TLS-0001")

    def test_leaf_w3(self):
        store = make_store()
        entry = record(store, "manager", "delete", "TLS-0001", "Hammer")
        self.assertEqual(("delete", "Hammer", ""),
                         (entry.action, entry.old_value, entry.new_value))

    def test_leaf_l1(self):
        with self.assertRaises(ValueError):
            query_audit_log(one_entry(), "nobody")

    def test_leaf_l2(self):
        with self.assertRaises(PermissionError):
            query_audit_log(one_entry(), "clerk")

    def test_leaf_l3(self):
        with self.assertRaises(ValueError):
            view(one_entry(), action="view")

    def test_leaf_l4(self):
        with self.assertRaises(ValueError):
            view(one_entry(), start_date="5 Dec")

    def test_leaf_l5(self):
        with self.assertRaises(ValueError):
            view(one_entry(), end_date="5 Dec")

    def test_leaf_l6(self):
        with self.assertRaises(ValueError):
            view(one_entry(), start_date="2026-12-06", end_date="2026-12-05")

    def test_leaf_l7_no_entries(self):
        self.assertEqual([], view(make_store()))

    def test_leaf_j1(self):
        self.assertEqual([], view(one_entry(), user="admin"))

    def test_leaf_j2(self):
        self.assertEqual([], view(one_entry(), action="delete"))

    def test_leaf_j3(self):
        self.assertEqual([], view(one_entry(), start_date="2026-12-06"))

    def test_leaf_j4(self):
        self.assertEqual([], view(one_entry(), end_date="2026-12-04"))

    def test_leaf_j5(self):
        self.assertEqual(["AU0001"], view(one_entry(), user="manager",
                                          action="add",
                                          start_date="2026-12-05",
                                          end_date="2026-12-05"))


if __name__ == "__main__":
    unittest.main()
