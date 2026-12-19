"""R2 check_permission - black-box: random testing with Pynguin.

Pynguin: --algorithm RANDOM --assertion_generation NONE --seed 0
--maximum_iterations 30.

Tools: Pynguin, unittest, coverage.py.
"""

import unittest

import stock_control.reporting.auth as auth_


class TestCheckPermissionPynguin(unittest.TestCase):

    # Pynguin test_5
    def test_pynguin_5(self):
        with self.assertRaises(AttributeError):
            auth_.check_permission(
                store=(-3210.75,), username=b"r\x87\xe2|\xe8\x8f", action=None
            )

    # Pynguin test_6
    def test_pynguin_6(self):
        with self.assertRaises(AttributeError):
            auth_.check_permission(
                store=True, username=None, action="unknown action "
            )

    # Pynguin test_7
    def test_pynguin_7(self):
        with self.assertRaises(AttributeError):
            auth_.check_permission(
                store=0.8,
                username=complex(-1449.0, 1341.2432),
                action=(365.09,),
            )

    # Pynguin test_9
    def test_pynguin_9(self):
        with self.assertRaises(AttributeError):
            auth_.check_permission(store=[], username=set(), action=10000)

    # Pynguin test_18
    def test_pynguin_18(self):
        with self.assertRaises(AttributeError):
            auth_.check_permission(store="end date", username=6.0, action={})

    # Pynguin test_21
    def test_pynguin_21(self):
        with self.assertRaises(AttributeError):
            auth_.check_permission(store="^ ", username=200, action={})


if __name__ == "__main__":
    unittest.main()
