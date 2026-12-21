"""R8 query_audit_log - black-box: boundary value analysis.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r8_fixtures import december_store, make_store, view


class TestAuditLogBoundaryValues(unittest.TestCase):

    def test_entry_on_start_date(self):
        self.assertEqual(["AU0002", "AU0003"],
                         view(december_store(), start_date="2026-12-05"))
        self.assertEqual(["AU0003"],
                         view(december_store(), start_date="2026-12-06"))

    def test_entry_on_end_date(self):
        self.assertEqual(["AU0001", "AU0002"],
                         view(december_store(), end_date="2026-12-05"))
        self.assertEqual(["AU0001"],
                         view(december_store(), end_date="2026-12-04"))

    def test_one_day_period(self):
        self.assertEqual(["AU0002"], view(december_store(),
                                          start_date="2026-12-05",
                                          end_date="2026-12-05"))
        with self.assertRaises(ValueError):
            view(december_store(), start_date="2026-12-06",
                 end_date="2026-12-05")

    def test_empty_and_one_entry(self):
        self.assertEqual([], view(make_store()))
        one = make_store([("admin", "add", "TLS-0001",
                           "2026-12-01T09:00:00")])
        self.assertEqual(["AU0001"], view(one))


if __name__ == "__main__":
    unittest.main()
