"""R1 password hashing - white-box: condition testing.

hash_password: A = not isinstance(password, str), B = password == "",
C = salt is None, D = not isinstance(salt, str), E = salt == "",
F = bytes.fromhex(salt) fails.
hash_for_user: G = user is None, H = not isinstance(password, str),
I = password == "", J = "$" not in user.password,
K = hash_password raises.
A or B and D or E are "or" decisions, so each side is made true on its
own and both are made false.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r1_passwords_fixtures import (
    PASSWORD, SALT, expected_hash, make_store)
from stock_control.reporting.passwords import hash_for_user, hash_password


class TestPasswordsConditionTesting(unittest.TestCase):

    # 1. A = T -> ValueError
    def test_a_true(self):
        with self.assertRaises(ValueError):
            hash_password(123, SALT)

    # 2. A = F, B = T -> ValueError
    def test_a_false_b_true(self):
        with self.assertRaises(ValueError):
            hash_password("", SALT)

    # 3. A = F, B = F, C = T -> new salt, 32 hex characters
    def test_c_true(self):
        salt, digest = hash_password(PASSWORD).split("$")
        self.assertEqual((32, 64), (len(salt), len(digest)))

    # 4. C = F, D = T -> ValueError
    def test_c_false_d_true(self):
        with self.assertRaises(ValueError):
            hash_password(PASSWORD, 12)

    # 5. D = F, E = T -> ValueError
    def test_d_false_e_true(self):
        with self.assertRaises(ValueError):
            hash_password(PASSWORD, "")

    # 6. E = F, F = T -> ValueError
    def test_e_false_f_true(self):
        with self.assertRaises(ValueError):
            hash_password(PASSWORD, "zz")

    # 7. F = F -> "salt$hash"
    def test_f_false(self):
        self.assertEqual(expected_hash(PASSWORD), hash_password(PASSWORD,
                                                                SALT))

    # 8. G = T -> typed password returned unchanged
    def test_g_true(self):
        self.assertEqual("x", hash_for_user(make_store(), "nobody", "x"))

    # 9. G = F, H = T -> returned unchanged
    def test_g_false_h_true(self):
        self.assertEqual(5, hash_for_user(make_store(), "sam", 5))

    # 10. H = F, I = T -> returned unchanged
    def test_h_false_i_true(self):
        self.assertEqual("", hash_for_user(make_store(), "sam", ""))

    # 11. I = F, J = T -> plain stored password, returned unchanged
    def test_i_false_j_true(self):
        self.assertEqual(PASSWORD, hash_for_user(make_store(), "old",
                                                 PASSWORD))

    # 12. J = F, K = T -> salt not hex, returned unchanged
    def test_j_false_k_true(self):
        self.assertEqual(PASSWORD, hash_for_user(make_store(), "odd",
                                                 PASSWORD))

    # 13. K = F -> hashed with the user's own salt
    def test_k_false(self):
        self.assertEqual(expected_hash(PASSWORD),
                         hash_for_user(make_store(), "sam", PASSWORD))


if __name__ == "__main__":
    unittest.main()
