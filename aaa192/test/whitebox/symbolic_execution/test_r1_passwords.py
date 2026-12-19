"""R1 password hashing - white-box: symbolic execution.

One test per leaf of the symbolic execution trees in
docs/research/R1_passwords.md, using the solution of that leaf's path
condition (PC).

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r1_passwords_fixtures import (
    PASSWORD, SALT, expected_hash, make_store)
from stock_control.reporting.passwords import hash_for_user, hash_password


class TestHashPasswordSymbolicExecution(unittest.TestCase):

    # Symbolic: leaf L1, expected ValueError
    def test_leaf_l1_pc_password_empty(self):
        with self.assertRaisesRegex(ValueError, "password"):
            hash_password("", SALT)

    # Symbolic: leaf L2, expected a hash
    def test_leaf_l2_pc_salt_none(self):
        stored = hash_password(PASSWORD, None)
        self.assertEqual(stored, expected_hash(PASSWORD, stored[:32]))

    # Symbolic: leaf L3, expected ValueError
    def test_leaf_l3_pc_salt_empty(self):
        with self.assertRaisesRegex(ValueError, "salt"):
            hash_password(PASSWORD, "")

    # Symbolic: leaf L4, expected ValueError
    def test_leaf_l4_pc_salt_not_hex(self):
        with self.assertRaisesRegex(ValueError, "salt"):
            hash_password(PASSWORD, "xyz")

    # Symbolic: leaf L5, expected a hash
    def test_leaf_l5_pc_salt_hex(self):
        self.assertEqual(hash_password(PASSWORD, SALT),
                         expected_hash(PASSWORD))


class TestHashForUserSymbolicExecution(unittest.TestCase):

    # Symbolic: leaf M1, expected the typed password
    def test_leaf_m1_pc_user_missing(self):
        self.assertEqual(hash_for_user(make_store(), "nobody", PASSWORD),
                         PASSWORD)

    # Symbolic: leaf M2, expected ""
    def test_leaf_m2_pc_password_empty(self):
        self.assertEqual(hash_for_user(make_store(), "sam", ""), "")

    # Symbolic: leaf M3, expected the typed password
    def test_leaf_m3_pc_no_separator(self):
        self.assertEqual(hash_for_user(make_store(), "old", PASSWORD),
                         PASSWORD)

    # Symbolic: leaf M4, expected the typed password
    def test_leaf_m4_pc_salt_not_hex(self):
        self.assertEqual(hash_for_user(make_store(), "odd", PASSWORD),
                         PASSWORD)

    # Symbolic: leaf M5, expected a hash
    def test_leaf_m5_pc_salt_hex(self):
        self.assertEqual(hash_for_user(make_store(), "sam", PASSWORD),
                         expected_hash(PASSWORD))


if __name__ == "__main__":
    unittest.main()
