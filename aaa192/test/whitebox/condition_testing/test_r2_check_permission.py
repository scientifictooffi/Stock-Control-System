"""R2 check_permission - white-box: condition testing.

A = user is None, B = action not in ACTIONS, C = user.role == "admin",
D = user.role not in ROLE_PERMISSIONS,
E = action in ROLE_PERMISSIONS[user.role]
Each condition is made true and false at least once.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r2_fixtures import make_store
from stock_control.reporting.auth import check_permission


class TestCheckPermissionConditionTesting(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    # 1. A = T -> ValueError
    def test_a_true(self):
        with self.assertRaises(ValueError):
            check_permission(self.store, "nobody", "issue_stock")

    # 2. A = F, B = T -> ValueError
    def test_a_false_b_true(self):
        with self.assertRaises(ValueError):
            check_permission(self.store, "david", "fly")

    # 3. B = F, C = T -> True (admin)
    def test_b_false_c_true(self):
        self.assertTrue(check_permission(self.store, "david",
                                         "manage_users"))

    # 4. C = F, D = T -> ValueError (role guest)
    def test_c_false_d_true(self):
        with self.assertRaises(ValueError):
            check_permission(self.store, "ghost", "issue_stock")

    # 5. D = F, E = T -> True (clerk may issue stock)
    def test_d_false_e_true(self):
        self.assertTrue(check_permission(self.store, "christen",
                                         "issue_stock"))

    # 6. E = F -> False (clerk may not change prices)
    def test_e_false(self):
        self.assertFalse(check_permission(self.store, "christen",
                                          "change_price"))


if __name__ == "__main__":
    unittest.main()
