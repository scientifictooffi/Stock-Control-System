"""R1 password hashing - black-box: boundary value analysis (BVA).

Boundaries from the rules:
  password length: 0 (invalid) | 1 (smallest valid) | long (valid)
  salt length:     0 hex digits (invalid) | 1 hex digit (odd, invalid) |
                   2 hex digits (one byte, smallest valid)
  typed password:  exactly the stored one | one character different |
                   different only in letter case
  random values:   a mid-range and a high password length, a mid-range
                   salt length

Tools: unittest, coverage.py.
"""
import random
import unittest

from aaa192.test.r1_passwords_fixtures import (
    PASSWORD, SALT, expected_hash, make_store)
from stock_control.reporting.auth import login
from stock_control.reporting.passwords import hash_for_user, hash_password


class TestHashPasswordBoundaries(unittest.TestCase):

    # BVA: password length 0 refused, expected ValueError
    def test_password_length_0_refused(self):
        with self.assertRaises(ValueError):
            hash_password("", SALT)

    # BVA: password length 1 accepted, expected a hash
    def test_password_length_1_accepted(self):
        self.assertEqual(hash_password("x", SALT), expected_hash("x"))

    # BVA: long password accepted, expected a hash
    def test_long_password_accepted(self):
        long_password = "p" * 1000
        self.assertEqual(hash_password(long_password, SALT),
                         expected_hash(long_password))

    # BVA: salt 0 hex digits refused, expected ValueError
    def test_salt_0_hex_digits_refused(self):
        with self.assertRaises(ValueError):
            hash_password(PASSWORD, "")

    # BVA: salt 1 hex digit refused, expected ValueError
    def test_salt_1_hex_digit_refused(self):
        with self.assertRaises(ValueError):
            hash_password(PASSWORD, "a")

    # BVA: salt 2 hex digits accepted, expected a hash
    def test_salt_2_hex_digits_accepted(self):
        self.assertEqual(hash_password(PASSWORD, "ab"),
                         expected_hash(PASSWORD, "ab"))

    # BVA: random mid-range password length (2 to 999), expected a hash
    def test_random_mid_password_length_accepted(self):
        password = "p" * random.Random(1).randint(2, 999)
        self.assertEqual(hash_password(password, SALT),
                         expected_hash(password))

    # BVA: random high password length (1001 to 5000), expected a hash
    def test_random_high_password_length_accepted(self):
        password = "p" * random.Random(2).randint(1001, 5000)
        self.assertEqual(hash_password(password, SALT),
                         expected_hash(password))

    # BVA: random mid-range salt length (2 to 32 bytes), expected a hash
    def test_random_mid_salt_length_accepted(self):
        salt = "ab" * random.Random(3).randint(2, 32)
        self.assertEqual(hash_password(PASSWORD, salt),
                         expected_hash(PASSWORD, salt))


class TestTypedPasswordBoundaries(unittest.TestCase):

    # BVA: exact password logs in, expected the user record
    def test_exact_password_logs_in(self):
        store = make_store()
        typed = hash_for_user(store, "sam", PASSWORD)
        self.assertIs(login(store, "sam", typed), store.users["sam"])

    # BVA: one character different refused, expected ValueError
    def test_one_character_different_refused(self):
        store = make_store()
        typed = hash_for_user(store, "sam", "pass124")
        with self.assertRaises(ValueError):
            login(store, "sam", typed)

    # BVA: one character longer refused, expected ValueError
    def test_one_character_longer_refused(self):
        store = make_store()
        typed = hash_for_user(store, "sam", "pass1234")
        with self.assertRaises(ValueError):
            login(store, "sam", typed)

    # BVA: different letter case refused, expected ValueError
    def test_different_letter_case_refused(self):
        store = make_store()
        typed = hash_for_user(store, "sam", "PASS123")
        with self.assertRaises(ValueError):
            login(store, "sam", typed)


if __name__ == "__main__":
    unittest.main()
