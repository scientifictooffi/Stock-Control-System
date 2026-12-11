"""R8 query_audit_log and record - white-box: concolic testing.

One test per iteration in docs/research/R8_audit_log.md.
"""
import unittest

from aaa192.test.r8_fixtures import december_store, make_store, view
from stock_control.reporting.audit import query_audit_log, record


class TestAuditLogConcolicTesting(unittest.TestCase):

    def test_it1(self):
        with self.assertRaises(ValueError):
            query_audit_log(december_store(), "nobody")

    def test_it2(self):
        with self.assertRaises(PermissionError):
            query_audit_log(december_store(), "clerk")

    def test_it3(self):
        with self.assertRaises(ValueError):
            view(december_store(), action="view")

    def test_it4(self):
        with self.assertRaises(ValueError):
            view(december_store(), start_date="1 Dec")

    def test_it5(self):
        with self.assertRaises(ValueError):
            view(december_store(), start_date="2026-12-01", end_date="x")

    def test_it6(self):
        with self.assertRaises(ValueError):
            view(december_store(), start_date="2026-12-01",
                 end_date="2026-11-30")

    def test_it7(self):
        self.assertEqual(["AU0001", "AU0002", "AU0003"],
                         view(december_store(), start_date="2026-12-01",
                              end_date="2026-12-31"))

    def test_it8(self):
        self.assertEqual(["AU0001", "AU0002"],
                         view(december_store(), start_date="2026-12-01",
                              end_date="2026-12-05"))

    def test_it9(self):
        self.assertEqual(["AU0002"], view(december_store(),
                                          start_date="2026-12-02",
                                          end_date="2026-12-05"))

    def test_it10(self):
        self.assertEqual(["AU0002"], view(december_store(), action="edit",
                                          start_date="2026-12-02",
                                          end_date="2026-12-05"))

    def test_it11(self):
        self.assertEqual([], view(december_store(), user="manager",
                                  action="edit", start_date="2026-12-02",
                                  end_date="2026-12-05"))

    def test_it12(self):
        with self.assertRaises(ValueError):
            record(make_store(), "", "add", "TLS-0001")

    def test_it13(self):
        with self.assertRaises(ValueError):
            record(make_store(), "manager", "view", "TLS-0001")

    def test_it14(self):
        store = make_store()
        record(store, "manager", "add", "TLS-0001")
        self.assertEqual("manager", store.audit_log[0].user)


if __name__ == "__main__":
    unittest.main()
