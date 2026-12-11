"""R8 query_audit_log and record - white-box: statement coverage."""
import unittest

from aaa192.test.r8_fixtures import december_store, make_store, view
from stock_control.reporting.audit import query_audit_log, record


class TestAuditLogStatementCoverage(unittest.TestCase):

    def test_record(self):
        store = make_store()
        with self.assertRaises(ValueError):
            record(store, "", "add", "TLS-0001")
        with self.assertRaises(ValueError):
            record(store, "manager", "view", "TLS-0001")
        record(store, "manager", "add", "TLS-0001")
        self.assertEqual(1, len(store.audit_log))

    def test_refused(self):
        with self.assertRaises(PermissionError):
            query_audit_log(december_store(), "clerk")
        with self.assertRaises(ValueError):
            view(december_store(), action="view")
        with self.assertRaises(ValueError):
            view(december_store(), start_date="2026-12-01", end_date="x")
        with self.assertRaises(ValueError):
            view(december_store(), start_date="2026-12-31",
                 end_date="2026-12-01")

    def test_all_filters(self):
        self.assertEqual([], view(december_store(), user="manager",
                                  start_date="2026-12-02",
                                  end_date="2026-12-08"))
        self.assertEqual(["AU0003"], view(december_store(), action="delete"))


if __name__ == "__main__":
    unittest.main()
