"""R2 check_permission - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 on auth.py.

Tools: Pynguin, unittest, coverage.py.
"""

import unittest

import stock_control.reporting.auth as auth_
from aaa192.test.r2_fixtures import make_store
from stock_control.reporting.auth import check_permission


class TestCheckPermissionMutationTesting(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    # Mutation: unknown user, expected ValueError
    def test_unknown_user(self):
        with self.assertRaises(ValueError):
            check_permission(self.store, "nobody", "issue_stock")

    # Mutation: unknown action, expected ValueError
    def test_unknown_action(self):
        with self.assertRaises(ValueError):
            check_permission(self.store, "david", "fly")

    # admin is allowed an action no other role has
    def test_admin(self):
        self.assertIs(
            True, check_permission(self.store, "david", "manage_users")
        )

    # Mutation: unknown role, expected ValueError
    def test_unknown_role(self):
        with self.assertRaises(ValueError):
            check_permission(self.store, "ghost", "issue_stock")

    # Mutation: allowed, expected True
    def test_allowed(self):
        self.assertIs(
            True, check_permission(self.store, "christen", "issue_stock")
        )

    # Mutation: refused, expected False
    def test_refused(self):
        self.assertIs(
            False, check_permission(self.store, "christen", "change_price")
        )


class TestCheckPermissionPynguin(unittest.TestCase):

    # Pynguin test_0
    def test_pynguin_0(self):
        var_0 = int
        self.assertEqual(auth_.MAX_FAILED_LOGINS, 3)
        self.assertEqual(
            auth_.ROLE_PERMISSIONS,
            {
                "manager": {
                    "edit_product",
                    "manage_category",
                    "view_audit_log",
                    "create_order",
                    "save_data",
                    "manage_suppliers",
                    "issue_stock",
                    "receive_stock",
                    "change_price",
                    "view_history",
                    "view_reports",
                    "reserve_stock",
                    "import_products",
                    "add_product",
                    "search_products",
                    "remove_product",
                    "adjust_stock",
                    "process_return",
                    "approve_order",
                    "set_stock_levels",
                    "stocktake",
                    "transfer_stock",
                },
                "clerk": {
                    "view_reports",
                    "issue_stock",
                    "reserve_stock",
                    "process_return",
                    "search_products",
                },
            },
        )
        with self.assertRaises(AttributeError):
            auth_.check_permission(
                store={
                    "only admin and managers can view the audit log": 4924,
                    "preferred must be True or False": "Y*cJTE;>q)",
                },
                username=0.0,
                action=var_0,
            )

    # Pynguin test_1
    def test_pynguin_1(self):
        var_0 = str
        self.assertEqual(auth_.MAX_FAILED_LOGINS, 3)
        self.assertEqual(
            auth_.ROLE_PERMISSIONS,
            {
                "manager": {
                    "edit_product",
                    "manage_category",
                    "view_audit_log",
                    "create_order",
                    "save_data",
                    "manage_suppliers",
                    "issue_stock",
                    "receive_stock",
                    "change_price",
                    "view_history",
                    "view_reports",
                    "reserve_stock",
                    "import_products",
                    "add_product",
                    "search_products",
                    "remove_product",
                    "adjust_stock",
                    "process_return",
                    "approve_order",
                    "set_stock_levels",
                    "stocktake",
                    "transfer_stock",
                },
                "clerk": {
                    "view_reports",
                    "issue_stock",
                    "reserve_stock",
                    "process_return",
                    "search_products",
                },
            },
        )
        with self.assertRaises(AttributeError):
            auth_.check_permission(
                store=var_0, username=set(), action=".AUb/NE,uBnon4;[x"
            )

    # Pynguin test_6
    def test_pynguin_6(self):
        with self.assertRaises(AttributeError):
            auth_.check_permission(
                store=(-3210.75,), username=b"r\x87\xe2|\xe8\x8f", action=None
            )

    # Pynguin test_7
    def test_pynguin_7(self):
        with self.assertRaises(AttributeError):
            auth_.check_permission(
                store=True, username=None, action="unknown action "
            )

    # Pynguin test_8
    def test_pynguin_8(self):
        with self.assertRaises(AttributeError):
            auth_.check_permission(
                store=0.8,
                username=complex(-1449.0, 1341.2432),
                action=(365.09,),
            )

    # Pynguin test_9
    def test_pynguin_9(self):
        var_0 = tuple
        self.assertEqual(auth_.MAX_FAILED_LOGINS, 3)
        self.assertEqual(
            auth_.ROLE_PERMISSIONS,
            {
                "manager": {
                    "edit_product",
                    "manage_category",
                    "view_audit_log",
                    "create_order",
                    "save_data",
                    "manage_suppliers",
                    "issue_stock",
                    "receive_stock",
                    "change_price",
                    "view_history",
                    "view_reports",
                    "reserve_stock",
                    "import_products",
                    "add_product",
                    "search_products",
                    "remove_product",
                    "adjust_stock",
                    "process_return",
                    "approve_order",
                    "set_stock_levels",
                    "stocktake",
                    "transfer_stock",
                },
                "clerk": {
                    "view_reports",
                    "issue_stock",
                    "reserve_stock",
                    "process_return",
                    "search_products",
                },
            },
        )
        with self.assertRaises(AttributeError):
            auth_.check_permission(store=b"\nE", username=var_0, action=var_0)


if __name__ == "__main__":
    unittest.main()
