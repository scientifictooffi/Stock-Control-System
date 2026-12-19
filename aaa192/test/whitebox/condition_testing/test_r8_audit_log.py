"""R8 query_audit_log and record - white-box: condition testing.

A = not user, B = action not in ACTIONS (record), C = can view,
D = action filter given, E = action not in ACTIONS (D and E),
F = checked is None, G = checked.isoformat() != value (F or G),
H = start given, I = end given, J = start > end (H and I, then J),
K = user filter given, L = entry user differs (K and L),
M = action filter given, N = entry action differs (M and N),
O = start given, P = day before start (O and P),
Q = end given, R = day after end (Q and R)

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r8_fixtures import make_store, one_entry, view
from stock_control.reporting.audit import query_audit_log, record


class TestAuditLogConditionTesting(unittest.TestCase):

    # Condition: conditions A and B, expected 1, ValueError
    def test_a_b(self):
        store = make_store()
        with self.assertRaises(ValueError):
            record(store, "", "add", "TLS-0001")
        with self.assertRaises(ValueError):
            record(store, "manager", "view", "TLS-0001")
        record(store, "manager", "add", "TLS-0001")
        self.assertEqual(1, len(store.audit_log))

    # Condition: condition C, expected ["AU0001"], PermissionError
    def test_c(self):
        with self.assertRaises(PermissionError):
            query_audit_log(one_entry(), "clerk")
        self.assertEqual(["AU0001"], view(one_entry()))

    # Condition: conditions D and E, expected ["AU0001"], ValueError
    def test_d_e(self):
        with self.assertRaises(ValueError):
            view(one_entry(), action="view")
        self.assertEqual(["AU0001"], view(one_entry(), action="add"))

    # Condition: conditions F and G, expected ValueError
    def test_f_g(self):
        with self.assertRaises(ValueError):
            view(one_entry(), start_date="5 Dec")
        with self.assertRaises(ValueError):
            view(one_entry(), start_date="20261205")

    # Condition: conditions H and I and J, expected ["AU0001"], ValueError
    def test_h_i_j(self):
        with self.assertRaises(ValueError):
            view(one_entry(), start_date="2026-12-06", end_date="2026-12-05")
        self.assertEqual(["AU0001"], view(one_entry(), start_date="2026-12-05",
                                          end_date="2026-12-05"))
        self.assertEqual(["AU0001"],
                         view(one_entry(), start_date="2026-12-05"))
        self.assertEqual(["AU0001"], view(one_entry(), end_date="2026-12-05"))

    # Condition: conditions K to R, expected ["AU0001"], []
    def test_k_to_r(self):
        self.assertEqual(["AU0001"], view(one_entry(), user="manager"))
        self.assertEqual([], view(one_entry(), user="admin"))
        self.assertEqual([], view(one_entry(), action="edit"))
        self.assertEqual([], view(one_entry(), start_date="2026-12-06"))
        self.assertEqual([], view(one_entry(), end_date="2026-12-04"))


if __name__ == "__main__":
    unittest.main()
