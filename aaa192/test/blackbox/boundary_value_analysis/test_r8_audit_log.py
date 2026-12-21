"""R8 query_audit_log - black-box: boundary value analysis.

Tools: unittest, coverage.py.
"""
import random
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

    # random period before the first entry (November) -> no entries
    def test_random_low_period_before_first_entry(self):
        day = random.Random(1).randint(1, 30)
        self.assertEqual([], view(december_store(),
                                  end_date=f"2026-11-{day:02d}"))

    # random period around 5 Dec (starts 2 to 5, ends 5 to 8) -> AU0002
    def test_random_mid_period_around_one_entry(self):
        rng = random.Random(2)
        start, end = rng.randint(2, 5), rng.randint(5, 8)
        self.assertEqual(["AU0002"],
                         view(december_store(),
                              start_date=f"2026-12-{start:02d}",
                              end_date=f"2026-12-{end:02d}"))

    # random period after the last entry (starts 10 to 31 Dec) -> no entries
    def test_random_high_period_after_last_entry(self):
        day = random.Random(3).randint(10, 31)
        self.assertEqual([], view(december_store(),
                                  start_date=f"2026-12-{day:02d}"))


if __name__ == "__main__":
    unittest.main()
