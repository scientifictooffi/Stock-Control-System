"""R8 query_audit_log and record - white-box: branch coverage.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r8_fixtures import december_store, make_store, view
from stock_control.reporting.audit import record


class TestAuditLogBranchCoverage(unittest.TestCase):

    def test_record_user_and_action(self):
        with self.assertRaises(ValueError):
            record(make_store(), "", "add", "TLS-0001")
        with self.assertRaises(ValueError):
            record(make_store(), "manager", "view", "TLS-0001")
        store = make_store()
        record(store, "manager", "add", "TLS-0001")
        self.assertEqual("AU0001", store.audit_log[0].entry_id)

    def test_action_filter(self):
        with self.assertRaises(ValueError):
            view(december_store(), action="view")
        self.assertEqual(["AU0001"], view(december_store(), action="add"))

    def test_date_checks(self):
        with self.assertRaises(ValueError):
            view(december_store(), start_date="x")
        with self.assertRaises(ValueError):
            view(december_store(), end_date="x")
        with self.assertRaises(ValueError):
            view(december_store(), start_date="2026-12-31",
                 end_date="2026-12-01")

    def test_user_and_date_filters(self):
        self.assertEqual(["AU0002"], view(december_store(), user="admin"))
        self.assertEqual(["AU0002"], view(december_store(),
                                          start_date="2026-12-02",
                                          end_date="2026-12-08"))


if __name__ == "__main__":
    unittest.main()
