"""R2 check_permission - white-box: branch coverage.

Decisions in check_permission():
  D1 user is None            D2 action not in ACTIONS
  D3 role == "admin"         D4 role not in ROLE_PERMISSIONS
  D5 action in the role's permissions
Each decision is made True once and False once.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r2_fixtures import make_store
from stock_control.reporting.auth import check_permission


class TestCheckPermissionBranchCoverage(unittest.TestCase):

    # Branch: D1 true, expected ValueError
    def test_d1_true(self):
        with self.assertRaises(ValueError):
            check_permission(make_store(), "nobody", "issue_stock")

    # Branch: D1 false D2 true, expected ValueError
    def test_d1_false_d2_true(self):
        with self.assertRaises(ValueError):
            check_permission(make_store(), "david", "fly_to_moon")

    # Branch: D2 false D3 true, expected True
    def test_d2_false_d3_true(self):
        self.assertTrue(check_permission(make_store(), "david",
                                         "manage_users"))

    # Branch: D3 false D4 true, expected ValueError
    def test_d3_false_d4_true(self):
        with self.assertRaises(ValueError):
            check_permission(make_store(), "ghost", "issue_stock")

    # Branch: D4 false D5 true, expected True
    def test_d4_false_d5_true(self):
        self.assertTrue(check_permission(make_store(), "alex", "change_price"))

    # Branch: D5 false, expected False
    def test_d5_false(self):
        self.assertFalse(check_permission(make_store(), "alex",
                                          "manage_users"))


if __name__ == "__main__":
    unittest.main()
