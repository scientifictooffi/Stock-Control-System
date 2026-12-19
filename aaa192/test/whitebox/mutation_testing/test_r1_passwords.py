"""R1 password hashing - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 on passwords.py.

Tools: Pynguin, unittest, coverage.py.
"""

import unittest

import stock_control.reporting.passwords as passwords_
from aaa192.test.r1_passwords_fixtures import (
    PASSWORD,
    SALT,
    expected_hash,
    make_store,
)
from stock_control.reporting.passwords import hash_for_user, hash_password


class TestPasswordsMutationTesting(unittest.TestCase):

    # Mutation: not a string, expected ValueError
    def test_not_a_string(self):
        with self.assertRaises(ValueError):
            hash_password(123, SALT)

    # Mutation: empty password, expected ValueError
    def test_empty_password(self):
        with self.assertRaises(ValueError):
            hash_password("", SALT)

    # Mutation: salt not a string, expected ValueError
    def test_salt_not_a_string(self):
        with self.assertRaises(ValueError):
            hash_password(PASSWORD, 12)

    # Mutation: empty salt, expected ValueError
    def test_empty_salt(self):
        with self.assertRaises(ValueError):
            hash_password(PASSWORD, "")

    # Mutation: salt not hex, expected ValueError
    def test_salt_not_hex(self):
        with self.assertRaises(ValueError):
            hash_password(PASSWORD, "zz")

    # kills the changes to the salt size, the separator and the return
    def test_new_salt(self):
        salt, digest = hash_password(PASSWORD).split("$")
        self.assertEqual((32, 64), (len(salt), len(digest)))

    # Mutation: given salt, expected a hash
    def test_given_salt(self):
        self.assertEqual(
            expected_hash(PASSWORD), hash_password(PASSWORD, SALT)
        )

    # Mutation: unknown user, expected "x"
    def test_unknown_user(self):
        self.assertEqual("x", hash_for_user(make_store(), "nobody", "x"))

    # Mutation: empty typed password, expected ""
    def test_empty_typed_password(self):
        self.assertEqual("", hash_for_user(make_store(), "sam", ""))

    # Mutation: plain stored password, expected the typed password
    def test_plain_stored_password(self):
        self.assertEqual(
            PASSWORD, hash_for_user(make_store(), "old", PASSWORD)
        )

    # Mutation: salt part not hex, expected the typed password
    def test_salt_part_not_hex(self):
        self.assertEqual(
            PASSWORD, hash_for_user(make_store(), "odd", PASSWORD)
        )

    # Mutation: hashed with own salt, expected a hash
    def test_hashed_with_own_salt(self):
        self.assertEqual(
            expected_hash(PASSWORD),
            hash_for_user(make_store(), "sam", PASSWORD),
        )


class TestPasswordsPynguin(unittest.TestCase):

    # Pynguin test_0
    def test_pynguin_0(self):
        passwords_.hash_password(password="W!w{YrHy556kI0B@0h")
        self.assertEqual(passwords_.SALT_BYTES, 16)
        self.assertEqual(passwords_.ITERATIONS, 10000)
        self.assertEqual(passwords_.SEPARATOR, "$")

    # Pynguin test_1
    def test_pynguin_1(self):
        var_0 = int
        self.assertEqual(passwords_.SALT_BYTES, 16)
        self.assertEqual(passwords_.ITERATIONS, 10000)
        self.assertEqual(passwords_.SEPARATOR, "$")
        with self.assertRaises(AttributeError):
            passwords_.hash_for_user(
                store={
                    "only admin and managers can view the audit log": 4924,
                    "preferred must be True or False": "Y*cJTE;>q)",
                },
                username=0.0,
                password=var_0,
            )

    # Pynguin test_2
    def test_pynguin_2(self):
        var_0 = str
        self.assertEqual(passwords_.SALT_BYTES, 16)
        self.assertEqual(passwords_.ITERATIONS, 10000)
        self.assertEqual(passwords_.SEPARATOR, "$")
        with self.assertRaises(AttributeError):
            passwords_.hash_for_user(
                store=var_0, username=set(), password=".AUb/NE,uBnon4;[x"
            )

    # Pynguin test_3
    def test_pynguin_3(self):
        var_0 = str
        self.assertEqual(passwords_.SALT_BYTES, 16)
        self.assertEqual(passwords_.ITERATIONS, 10000)
        self.assertEqual(passwords_.SEPARATOR, "$")
        with self.assertRaises(ValueError):
            passwords_.hash_password(
                password=[False, 'R-zV"[?`JaF;e!.=Go', "outBissue_stockB04d"],
                salt=var_0,
            )

    # Pynguin test_4
    def test_pynguin_4(self):
        with self.assertRaises(AttributeError):
            passwords_.hash_for_user(
                store=False,
                username=b"Yo.\x0f\x80w\n\x98\x19\xb3",
                password={},
            )

    # Pynguin test_8
    def test_pynguin_8(self):
        var_0 = abs
        self.assertEqual(passwords_.SALT_BYTES, 16)
        self.assertEqual(passwords_.ITERATIONS, 10000)
        self.assertEqual(passwords_.SEPARATOR, "$")
        with self.assertRaises(ValueError):
            passwords_.hash_password(password=var_0)


if __name__ == "__main__":
    unittest.main()
