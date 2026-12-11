"""R8 query_audit_log - black-box: category partition.

Spec r8_audit_log.tsl, 8 frames in r8_audit_log.frames.txt.
"""
import unittest

from aaa192.test.r8_fixtures import december_store, make_store, view
from stock_control.reporting.audit import query_audit_log


class TestAuditLogCategoryPartition(unittest.TestCase):

    def test_frame_1(self):
        with self.assertRaises(PermissionError):
            query_audit_log(december_store(), "clerk")

    def test_frame_2(self):
        with self.assertRaises(ValueError):
            query_audit_log(december_store(), "nobody")

    def test_frame_3(self):
        with self.assertRaises(ValueError):
            view(december_store(), action="view")

    def test_frame_4(self):
        with self.assertRaises(ValueError):
            view(december_store(), end_date="2026/12/31")

    def test_frame_5(self):
        self.assertEqual([], view(make_store()))

    def test_frame_6(self):
        self.assertEqual(["AU0001", "AU0002", "AU0003"],
                         view(december_store()))

    def test_frame_7(self):
        self.assertEqual(["AU0003"], view(december_store(), action="delete"))

    def test_frame_8(self):
        self.assertEqual(["AU0001", "AU0002"],
                         view(december_store(), start_date="2026-12-01",
                              end_date="2026-12-05"))


if __name__ == "__main__":
    unittest.main()
