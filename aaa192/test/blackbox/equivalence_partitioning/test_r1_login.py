"""R1 login - black-box: equivalence partitioning (EP).

Input classes taken from the four rules:
  username: exists (valid) | does not exist (invalid)
  account:  active and unlocked (valid) | locked (invalid) | inactive (invalid)
  password: correct (valid) | wrong (invalid)
One test per class.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r1_fixtures import make_store
from stock_control.reporting.auth import login


class TestLoginEquivalencePartitioning(unittest.TestCase):

    # EP: valid class all rules pass, expected the user record
    def test_valid_class_all_rules_pass(self):
        store = make_store()
        user = login(store, "sam", "pass123")
        self.assertIs(user, store.users["sam"])

    # EP: invalid username does not exist, expected ValueError
    def test_invalid_username_does_not_exist(self):
        with self.assertRaises(ValueError):
            login(make_store(), "nobody", "pass123")

    # EP: invalid username empty, expected ValueError
    def test_invalid_username_empty(self):
        with self.assertRaises(ValueError):
            login(make_store(), "", "pass123")

    # EP: invalid password wrong, expected ValueError
    def test_invalid_password_wrong(self):
        with self.assertRaises(ValueError):
            login(make_store(), "sam", "wrong")

    # EP: invalid password empty, expected ValueError
    def test_invalid_password_empty(self):
        with self.assertRaises(ValueError):
            login(make_store(), "sam", "")

    # EP: invalid account locked, expected ValueError
    def test_invalid_account_locked(self):
        with self.assertRaises(ValueError):
            login(make_store(), "kim", "pass123")

    # EP: invalid account inactive, expected ValueError
    def test_invalid_account_inactive(self):
        with self.assertRaises(ValueError):
            login(make_store(), "lee", "pass123")


if __name__ == "__main__":
    unittest.main()
