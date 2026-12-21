"""R2 check_permission - black-box: boundary value analysis (BVA).

The boundaries are the edges of each role's permission set and of the
list of known actions: the action just inside a role's set, the one
just outside it, and strings that are almost a known action
(empty, wrong case, extra space). A random action from the middle of
each set is tested as well.

Tools: unittest, coverage.py.
"""
import random
import unittest

from aaa192.test.r2_fixtures import make_store
from stock_control.reporting.auth import (ACTIONS, ROLE_PERMISSIONS,
                                          check_permission)


class TestCheckPermissionBoundaryValues(unittest.TestCase):

    # BVA: manager last allowed action, expected True
    def test_manager_last_allowed_action(self):
        self.assertTrue(check_permission(make_store(), "alex", "save_data"))

    # BVA: manager first action outside set, expected False
    def test_manager_first_action_outside_set(self):
        self.assertFalse(check_permission(make_store(), "alex",
                                          "manage_users"))

    # BVA: clerk inside edge view reports, expected True
    def test_clerk_inside_edge_view_reports(self):
        self.assertTrue(check_permission(make_store(), "christen",
                                         "view_reports"))

    # BVA: clerk outside edge view audit log, expected False
    def test_clerk_outside_edge_view_audit_log(self):
        self.assertFalse(check_permission(make_store(), "christen",
                                          "view_audit_log"))

    # BVA: empty action refused, expected ValueError
    def test_empty_action_refused(self):
        with self.assertRaises(ValueError):
            check_permission(make_store(), "david", "")

    # BVA: wrong case action refused, expected ValueError
    def test_wrong_case_action_refused(self):
        with self.assertRaises(ValueError):
            check_permission(make_store(), "david", "Issue_Stock")

    # BVA: action with space refused, expected ValueError
    def test_action_with_space_refused(self):
        with self.assertRaises(ValueError):
            check_permission(make_store(), "david", "issue_stock ")

    # BVA: empty username refused, expected ValueError
    def test_empty_username_refused(self):
        with self.assertRaises(ValueError):
            check_permission(make_store(), "", "issue_stock")

    # BVA: random action inside the clerk set, expected True
    def test_random_action_inside_clerk_set(self):
        action = random.Random(1).choice(sorted(ROLE_PERMISSIONS["clerk"]))
        self.assertTrue(check_permission(make_store(), "christen", action))

    # BVA: random action outside the clerk set, expected False
    def test_random_action_outside_clerk_set(self):
        outside = sorted(ACTIONS - ROLE_PERMISSIONS["clerk"])
        action = random.Random(2).choice(outside)
        self.assertFalse(check_permission(make_store(), "christen", action))

    # BVA: random action inside the manager set, expected True
    def test_random_action_inside_manager_set(self):
        action = random.Random(3).choice(sorted(ROLE_PERMISSIONS["manager"]))
        self.assertTrue(check_permission(make_store(), "alex", action))


if __name__ == "__main__":
    unittest.main()
