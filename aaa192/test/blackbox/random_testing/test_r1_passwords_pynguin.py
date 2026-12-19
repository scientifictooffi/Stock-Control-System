"""R1 password hashing - black-box: random testing with Pynguin.

Pynguin: --algorithm RANDOM --assertion_generation NONE --seed 0
--maximum_iterations 30.

Tools: Pynguin, unittest, coverage.py.
"""

import unittest

import stock_control.reporting.passwords as passwords_


class TestPasswordsPynguin(unittest.TestCase):

    # Pynguin test_0
    def test_pynguin_0(self):
        passwords_.hash_password(password="W!w{YrHy556kI0B@0h")

    # Pynguin test_3
    def test_pynguin_3(self):
        var_0 = str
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

    # Pynguin test_5
    def test_pynguin_5(self):
        with self.assertRaises(AttributeError):
            passwords_.hash_for_user(
                store={-3135.66}, username=-2294.01, password=True
            )

    # Pynguin test_6
    def test_pynguin_6(self):
        with self.assertRaises(AttributeError):
            passwords_.hash_for_user(
                store=1930.97,
                username=False,
                password={
                    ("on-time deliveries cannot exceed"
                     " total deliveries"): 1000.0,
                    "cancelled": 120,
                },
            )

    # Pynguin test_8
    def test_pynguin_8(self):
        var_0 = abs
        with self.assertRaises(ValueError):
            passwords_.hash_password(password=var_0)


if __name__ == "__main__":
    unittest.main()
