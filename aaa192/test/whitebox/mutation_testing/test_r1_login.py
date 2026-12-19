"""R1 login - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 on auth.py.

Tools: Pynguin, unittest, coverage.py.
"""

import unittest

import stock_control.reporting.auth as auth_
from aaa192.test.r1_fixtures import make_store
from stock_control.reporting.auth import login


class TestLoginMutationTesting(unittest.TestCase):

    # kills "user is None" -> "is not None"
    def test_unknown_user(self):
        with self.assertRaises(ValueError):
            login(make_store(), "nobody", "pass123")

    # locked account refused, even with the right password
    def test_locked_user(self):
        with self.assertRaisesRegex(ValueError, "locked"):
            login(make_store(), "kim", "pass123")

    # kills "not user.active" -> "user.active"
    def test_inactive_user(self):
        with self.assertRaisesRegex(ValueError, "inactive"):
            login(make_store(), "lee", "pass123")

    # kills "!=" -> "==" and "return user" -> "return None"
    def test_right_password(self):
        user = login(make_store(), "sam", "pass123")
        self.assertEqual("sam", user.username)

    # kills "failed_logins = 0" -> "= 1"
    def test_count_reset(self):
        store = make_store()
        store.users["sam"].failed_logins = 2
        self.assertEqual(0, login(store, "sam", "pass123").failed_logins)

    # kills "+= 1" -> "-= 1" and "+= 1" -> "+= 2"
    def test_one_wrong_try(self):
        store = make_store()
        with self.assertRaisesRegex(ValueError, "^wrong password$"):
            login(store, "sam", "bad")
        self.assertEqual(1, store.users["sam"].failed_logins)

    # kills ">= 3" -> "> 3", "<= 3" and "locked = True" -> "False"
    def test_third_wrong_try_locks(self):
        store = make_store()
        store.users["sam"].failed_logins = 2
        with self.assertRaisesRegex(ValueError, "now locked"):
            login(store, "sam", "bad")
        self.assertTrue(store.users["sam"].locked)


class TestLoginPynguin(unittest.TestCase):

    # Pynguin test_2
    def test_pynguin_2(self):
        def var_0(*args, **kwargs):
            return [4567.39, True]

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
            auth_.login(store=-3135.66, username=var_0, password={})

    # Pynguin test_3
    def test_pynguin_3(self):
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
            auth_.login(store=var_0, username=var_0, password=var_0)

    # Pynguin test_4
    def test_pynguin_4(self):
        var_0 = hash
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
            auth_.login(store=var_0, username=var_0, password=var_0)

    # Pynguin test_5
    def test_pynguin_5(self):
        with self.assertRaises(AttributeError):
            auth_.login(store="[wj*_1W aG 5", username=set(), password=())

    # Pynguin test_13
    def test_pynguin_13(self):
        with self.assertRaises(AttributeError):
            auth_.login(
                store=(),
                username={-2759.13, "value-Fixings-batches-add_product"},
                password=set(),
            )

    # Pynguin test_14
    def test_pynguin_14(self):
        var_0 = hash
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
            auth_.login(
                store={-3132.19, 1171, -3244},
                username=var_0,
                password=(-1665,),
            )


if __name__ == "__main__":
    unittest.main()
