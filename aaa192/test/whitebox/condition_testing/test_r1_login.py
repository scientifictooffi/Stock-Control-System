"""R1 login - white-box: condition testing.

A = user is None, B = user.locked, C = not user.active,
D = user.password != password, E = user.failed_logins >= 3
Each condition is made true and false at least once.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r1_fixtures import make_store
from stock_control.reporting.auth import login


class TestLoginConditionTesting(unittest.TestCase):

    # 1. A = T -> ValueError
    def test_a_true(self):
        with self.assertRaises(ValueError):
            login(make_store(), "nobody", "pass123")

    # 2. A = F, B = T -> ValueError (locked kim)
    def test_a_false_b_true(self):
        with self.assertRaisesRegex(ValueError, "locked"):
            login(make_store(), "kim", "pass123")

    # 3. B = F, C = T -> ValueError (inactive lee)
    def test_b_false_c_true(self):
        with self.assertRaisesRegex(ValueError, "inactive"):
            login(make_store(), "lee", "pass123")

    # 4. C = F, D = F -> user returned
    def test_c_false_d_false(self):
        self.assertEqual("sam", login(make_store(), "sam", "pass123")
                         .username)

    # 5. D = T, E = F (count 1) -> wrong password, not locked
    def test_d_true_e_false(self):
        store = make_store()
        with self.assertRaisesRegex(ValueError, "^wrong password$"):
            login(store, "sam", "bad")
        self.assertFalse(store.users["sam"].locked)

    # 6. D = T, E = T (count 3) -> account locked
    def test_d_true_e_true(self):
        store = make_store()
        store.users["sam"].failed_logins = 2
        with self.assertRaisesRegex(ValueError, "now locked"):
            login(store, "sam", "bad")
        self.assertTrue(store.users["sam"].locked)


if __name__ == "__main__":
    unittest.main()
