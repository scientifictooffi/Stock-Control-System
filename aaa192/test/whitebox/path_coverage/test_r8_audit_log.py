"""R8 query_audit_log and record - white-box: path coverage.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r8_fixtures import december_store, make_store, view
from stock_control.reporting.audit import query_audit_log, record


class TestAuditLogPathCoverage(unittest.TestCase):

    # Path: record paths, expected "add", ValueError
    def test_record_paths(self):
        with self.assertRaises(ValueError):
            record(make_store(), "", "add", "TLS-0001")
        with self.assertRaises(ValueError):
            record(make_store(), "manager", "view", "TLS-0001")
        store = make_store()
        self.assertEqual("add", record(store, "admin", "add", "X").action)

    # Path: no permission or unknown action, expected PermissionError,
    # ValueError
    def test_no_permission_or_unknown_action(self):
        with self.assertRaises(PermissionError):
            query_audit_log(december_store(), "clerk")
        with self.assertRaises(ValueError):
            view(december_store(), action="view")

    # Path: wrong dates, expected ValueError
    def test_wrong_dates(self):
        with self.assertRaises(ValueError):
            view(december_store(), start_date="1 Dec")
        with self.assertRaises(ValueError):
            view(december_store(), end_date="31 Dec")

    # Path: start after end, expected ValueError
    def test_start_after_end(self):
        with self.assertRaises(ValueError):
            view(december_store(), start_date="2026-12-31",
                 end_date="2026-12-01")

    # Path: loop paths, expected [], ["AU0003"], ["AU0001"] and more
    def test_loop_paths(self):
        store = december_store()
        self.assertEqual([], view(store, user="clerk"))
        self.assertEqual([], view(store, action="edit",
                                  user="manager"))
        self.assertEqual(["AU0003"], view(store, start_date="2026-12-06"))
        self.assertEqual(["AU0001"], view(store, end_date="2026-12-04"))
        self.assertEqual(["AU0002"], view(store, user="admin",
                                          action="edit",
                                          start_date="2026-12-05",
                                          end_date="2026-12-05"))


if __name__ == "__main__":
    unittest.main()
