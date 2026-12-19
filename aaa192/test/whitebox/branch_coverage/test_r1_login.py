"""R1 login - white-box: branch coverage.

Decisions in login():
  D1 user is None          D2 user.locked          D3 not user.active
  D4 password is wrong     D5 failed_logins >= 3
Each decision is made True once and False once.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r1_fixtures import make_store
from stock_control.reporting.auth import login


class TestLoginBranchCoverage(unittest.TestCase):

    # Branch: D1 true, expected ValueError
    def test_d1_true(self):
        with self.assertRaises(ValueError):
            login(make_store(), "nobody", "pass123")

    # Branch: D1 false D2 true, expected ValueError
    def test_d1_false_d2_true(self):
        with self.assertRaises(ValueError):
            login(make_store(), "kim", "pass123")

    # Branch: D2 false D3 true, expected ValueError
    def test_d2_false_d3_true(self):
        with self.assertRaises(ValueError):
            login(make_store(), "lee", "pass123")

    # Branch: D3 false D4 true D5 false, expected locked False, ValueError
    def test_d3_false_d4_true_d5_false(self):
        store = make_store()
        with self.assertRaises(ValueError):
            login(store, "sam", "wrong")
        self.assertFalse(store.users["sam"].locked)

    # Branch: D4 true D5 true, expected locked True, ValueError
    def test_d4_true_d5_true(self):
        store = make_store()
        store.users["sam"].failed_logins = 2
        with self.assertRaises(ValueError):
            login(store, "sam", "wrong")
        self.assertTrue(store.users["sam"].locked)

    # Branch: D4 false, expected the user record
    def test_d4_false(self):
        store = make_store()
        self.assertIs(login(store, "sam", "pass123"), store.users["sam"])


if __name__ == "__main__":
    unittest.main()
