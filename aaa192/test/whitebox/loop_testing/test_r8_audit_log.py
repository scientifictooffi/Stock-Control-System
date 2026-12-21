"""R8 query_audit_log - white-box: loop testing (0, 1, 2 and many)."""
import unittest

from aaa192.test.r8_fixtures import december_store, make_store, one_entry
from aaa192.test.r8_fixtures import view


class TestAuditLogLoopTesting(unittest.TestCase):

    def test_no_entries(self):
        self.assertEqual([], view(make_store()))

    def test_one_entry(self):
        self.assertEqual(["AU0001"], view(one_entry()))

    def test_many_entries(self):
        self.assertEqual(["AU0003"],
                         view(december_store(), user="manager",
                              action="delete", start_date="2026-12-01",
                              end_date="2026-12-31"))

    def test_two_entries(self):
        store = make_store([
            ("manager", "add", "TLS-0001", "2026-12-01T09:00:00"),
            ("admin", "edit", "TLS-0001 price", "2026-12-05T10:30:00")])
        self.assertEqual(["AU0001", "AU0002"], view(store))


if __name__ == "__main__":
    unittest.main()
