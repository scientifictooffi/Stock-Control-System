"""R8 query_audit_log and record - white-box: symbolic execution.

One test per leaf in docs/research/R8_audit_log.md.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r8_fixtures import make_store, one_entry, view
from stock_control.reporting.audit import query_audit_log, record


class TestAuditLogSymbolicExecution(unittest.TestCase):

    # Symbolic: leaf W1, expected ValueError
    def test_leaf_w1(self):
        with self.assertRaises(ValueError):
            record(make_store(), "", "add", "TLS-0001")

    # Symbolic: leaf W2, expected ValueError
    def test_leaf_w2(self):
        with self.assertRaises(ValueError):
            record(make_store(), "manager", "view", "TLS-0001")

    # Symbolic: leaf W3, expected ("delete", "Hammer", "")
    def test_leaf_w3(self):
        store = make_store()
        entry = record(store, "manager", "delete", "TLS-0001", "Hammer")
        self.assertEqual(("delete", "Hammer", ""),
                         (entry.action, entry.old_value, entry.new_value))

    # Symbolic: leaf L1, expected ValueError
    def test_leaf_l1(self):
        with self.assertRaises(ValueError):
            query_audit_log(one_entry(), "nobody")

    # Symbolic: leaf L2, expected PermissionError
    def test_leaf_l2(self):
        with self.assertRaises(PermissionError):
            query_audit_log(one_entry(), "clerk")

    # Symbolic: leaf L3, expected ValueError
    def test_leaf_l3(self):
        with self.assertRaises(ValueError):
            view(one_entry(), action="view")

    # Symbolic: leaf L4, expected ValueError
    def test_leaf_l4(self):
        with self.assertRaises(ValueError):
            view(one_entry(), start_date="5 Dec")

    # Symbolic: leaf L5, expected ValueError
    def test_leaf_l5(self):
        with self.assertRaises(ValueError):
            view(one_entry(), end_date="5 Dec")

    # Symbolic: leaf L6, expected ValueError
    def test_leaf_l6(self):
        with self.assertRaises(ValueError):
            view(one_entry(), start_date="2026-12-06", end_date="2026-12-05")

    # Symbolic: leaf L7, expected []
    def test_leaf_l7_no_entries(self):
        self.assertEqual([], view(make_store()))

    # Symbolic: leaf J1, expected []
    def test_leaf_j1(self):
        self.assertEqual([], view(one_entry(), user="admin"))

    # Symbolic: leaf J2, expected []
    def test_leaf_j2(self):
        self.assertEqual([], view(one_entry(), action="delete"))

    # Symbolic: leaf J3, expected []
    def test_leaf_j3(self):
        self.assertEqual([], view(one_entry(), start_date="2026-12-06"))

    # Symbolic: leaf J4, expected []
    def test_leaf_j4(self):
        self.assertEqual([], view(one_entry(), end_date="2026-12-04"))

    # Symbolic: leaf J5, expected ["AU0001"]
    def test_leaf_j5(self):
        self.assertEqual(["AU0001"], view(one_entry(), user="manager",
                                          action="add",
                                          start_date="2026-12-05",
                                          end_date="2026-12-05"))


if __name__ == "__main__":
    unittest.main()
