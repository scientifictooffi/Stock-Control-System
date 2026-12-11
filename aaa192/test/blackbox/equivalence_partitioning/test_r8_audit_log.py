"""R8 query_audit_log and record - black-box: equivalence partitioning."""
import unittest

from aaa192.test.r8_fixtures import december_store, make_store, view
from stock_control.reporting.audit import query_audit_log, record


class TestAuditLogEquivalencePartitioning(unittest.TestCase):

    def test_manager_views_log(self):
        self.assertEqual(["AU0001", "AU0003"],
                         view(december_store(), user="manager",
                              start_date="2026-12-01", end_date="2026-12-31"))

    def test_clerk_refused(self):
        with self.assertRaises(PermissionError):
            query_audit_log(december_store(), "clerk")

    def test_unknown_action_filter(self):
        with self.assertRaises(ValueError):
            view(december_store(), action="view")

    def test_record_change(self):
        store = make_store()
        entry = record(store, "manager", "edit", "TLS-0001 price", 9.5, 10)
        self.assertEqual([entry], store.audit_log)
        self.assertEqual(("manager", "edit", "9.5", "10"),
                         (entry.user, entry.action, entry.old_value,
                          entry.new_value))

    def test_record_without_user(self):
        with self.assertRaises(ValueError):
            record(make_store(), "", "add", "TLS-0001")


if __name__ == "__main__":
    unittest.main()
