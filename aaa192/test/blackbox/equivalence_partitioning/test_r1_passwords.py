"""R1 password hashing - black-box: equivalence partitioning (EP).

Input classes taken from the rules of hash_password and hash_for_user:
  password: non-empty string (valid) | empty string (invalid) |
            not a string (invalid)
  salt:     not given (valid) | non-empty hex string (valid) |
            empty string (invalid) | not hex (invalid) | not a string
            (invalid)
  user:     stored hashed (valid) | unknown (invalid) |
            stored in plain text (invalid) | stored value not salt$hash
            (invalid)
One test per class, plus the full login flow with the hashed demo data.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r1_passwords_fixtures import (
    PASSWORD, SALT, expected_hash, make_store)
from stock_control.reporting.auth import login
from stock_control.reporting.passwords import hash_for_user, hash_password
from stock_control.seed import demo_store


class TestHashPasswordEquivalenceClasses(unittest.TestCase):

    # EP: valid password with given salt, expected a hash
    def test_valid_password_with_given_salt(self):
        self.assertEqual(hash_password(PASSWORD, SALT),
                         expected_hash(PASSWORD))

    # EP: valid password without salt, expected a hash, the typed password not
    # in the result
    def test_valid_password_without_salt(self):
        stored = hash_password(PASSWORD)
        salt = stored.split("$")[0]
        self.assertEqual(stored, expected_hash(PASSWORD, salt))
        self.assertNotIn(PASSWORD, stored)

    # EP: invalid password empty, expected ValueError
    def test_invalid_password_empty(self):
        with self.assertRaises(ValueError):
            hash_password("", SALT)

    # EP: invalid password not a string, expected ValueError
    def test_invalid_password_not_a_string(self):
        with self.assertRaises(ValueError):
            hash_password(123, SALT)

    # EP: invalid salt empty, expected ValueError
    def test_invalid_salt_empty(self):
        with self.assertRaises(ValueError):
            hash_password(PASSWORD, "")

    # EP: invalid salt not hex, expected ValueError
    def test_invalid_salt_not_hex(self):
        with self.assertRaises(ValueError):
            hash_password(PASSWORD, "xyz")

    # EP: invalid salt not a string, expected ValueError
    def test_invalid_salt_not_a_string(self):
        with self.assertRaises(ValueError):
            hash_password(PASSWORD, 99)


class TestHashForUserEquivalenceClasses(unittest.TestCase):

    # EP: valid hashed user, expected a hash
    def test_valid_hashed_user(self):
        self.assertEqual(hash_for_user(make_store(), "sam", PASSWORD),
                         expected_hash(PASSWORD))

    # EP: invalid unknown user, expected the typed password
    def test_invalid_unknown_user(self):
        self.assertEqual(hash_for_user(make_store(), "nobody", PASSWORD),
                         PASSWORD)

    # EP: invalid empty password, expected ""
    def test_invalid_empty_password(self):
        self.assertEqual(hash_for_user(make_store(), "sam", ""), "")

    # EP: invalid plain stored password, expected the typed password
    def test_invalid_plain_stored_password(self):
        self.assertEqual(hash_for_user(make_store(), "old", PASSWORD),
                         PASSWORD)

    # EP: invalid stored value not salt hash, expected the typed password
    def test_invalid_stored_value_not_salt_hash(self):
        self.assertEqual(hash_for_user(make_store(), "odd", PASSWORD),
                         PASSWORD)


class TestLoginWithHashedDemoUsers(unittest.TestCase):

    # EP: demo passwords are not stored in plain text, expected each stored
    # value is not the plain password
    def test_demo_passwords_are_not_stored_in_plain_text(self):
        store = demo_store()
        for name, plain in (("admin", "admin123"), ("manager", "manager123"),
                            ("clerk", "clerk123")):
            self.assertNotEqual(store.users[name].password, plain)
            self.assertNotIn(plain, store.users[name].password)

    # EP: each demo user has its own salt, expected one different salt per user
    def test_each_demo_user_has_its_own_salt(self):
        store = demo_store()
        salts = {user.password.split("$")[0]
                 for user in store.users.values()}
        self.assertEqual(len(salts), len(store.users))

    # EP: correct password logs in, expected the user record
    def test_correct_password_logs_in(self):
        store = demo_store()
        typed = hash_for_user(store, "admin", "admin123")
        self.assertIs(login(store, "admin", typed), store.users["admin"])

    # EP: wrong password counts a failed try, expected 1, ValueError
    def test_wrong_password_counts_a_failed_try(self):
        store = demo_store()
        typed = hash_for_user(store, "admin", "wrong")
        with self.assertRaises(ValueError):
            login(store, "admin", typed)
        self.assertEqual(store.users["admin"].failed_logins, 1)

    # EP: three wrong passwords lock the account, expected locked True,
    # ValueError
    def test_three_wrong_passwords_lock_the_account(self):
        store = demo_store()
        for _ in range(3):
            with self.assertRaises(ValueError):
                login(store, "clerk", hash_for_user(store, "clerk", "bad"))
        self.assertTrue(store.users["clerk"].locked)


if __name__ == "__main__":
    unittest.main()
