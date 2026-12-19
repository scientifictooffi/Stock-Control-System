"""R2 check_permission - black-box: category partition (CP).

Spec r2_check_permission.tsl, 12 frames in r2_check_permission.frames.txt
(TSLgenerator). One test per frame.
Actions used: issue_stock (every role), change_price (manager and admin),
manage_users (admin only).

Tools: TSLgenerator, unittest, coverage.py.
"""
import unittest

from aaa192.test.r2_fixtures import make_store
from stock_control.reporting.auth import check_permission


class TestCheckPermissionCategoryPartition(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    # Frame 1: username not in the store -> ValueError
    def test_frame_1(self):
        with self.assertRaises(ValueError):
            check_permission(self.store, "nobody", "issue_stock")

    # Frame 2: unknown action -> ValueError
    def test_frame_2(self):
        with self.assertRaises(ValueError):
            check_permission(self.store, "david", "fly")

    # Frame 3: unknown role -> ValueError
    def test_frame_3(self):
        with self.assertRaises(ValueError):
            check_permission(self.store, "ghost", "issue_stock")

    # Frames 4-6: action allowed for every role -> True
    def test_frame_4(self):
        self.assertTrue(check_permission(self.store, "david", "issue_stock"))

    # CP: frame 5, expected True
    def test_frame_5(self):
        self.assertTrue(check_permission(self.store, "alex", "issue_stock"))

    # CP: frame 6, expected True
    def test_frame_6(self):
        self.assertTrue(check_permission(self.store, "christen",
                                         "issue_stock"))

    # Frames 7-9: manager and admin only -> clerk refused
    def test_frame_7(self):
        self.assertTrue(check_permission(self.store, "david",
                                         "change_price"))

    # CP: frame 8, expected True
    def test_frame_8(self):
        self.assertTrue(check_permission(self.store, "alex", "change_price"))

    # CP: frame 9, expected False
    def test_frame_9(self):
        self.assertFalse(check_permission(self.store, "christen",
                                          "change_price"))

    # Frames 10-12: admin only -> manager and clerk refused
    def test_frame_10(self):
        self.assertTrue(check_permission(self.store, "david",
                                         "manage_users"))

    # CP: frame 11, expected False
    def test_frame_11(self):
        self.assertFalse(check_permission(self.store, "alex",
                                          "manage_users"))

    # CP: frame 12, expected False
    def test_frame_12(self):
        self.assertFalse(check_permission(self.store, "christen",
                                          "manage_users"))


if __name__ == "__main__":
    unittest.main()
