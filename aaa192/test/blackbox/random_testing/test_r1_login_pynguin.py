"""R1 login - black-box: random testing with Pynguin.

Pynguin: --algorithm RANDOM --assertion_generation NONE --seed 0
--maximum_iterations 30.

Tools: Pynguin, unittest, coverage.py.
"""

import unittest

import stock_control.reporting.auth as auth_


class TestLoginPynguin(unittest.TestCase):

    # Pynguin test_4
    def test_pynguin_4(self):
        with self.assertRaises(AttributeError):
            auth_.login(store="[wj*_1W aG 5", username=set(), password=())

    # Pynguin test_12
    def test_pynguin_12(self):
        with self.assertRaises(AttributeError):
            auth_.login(
                store=(),
                username={-2759.13, "value-Fixings-batches-add_product"},
                password=set(),
            )

    # Pynguin test_15
    def test_pynguin_15(self):
        with self.assertRaises(AttributeError):
            auth_.login(
                store=[-787, 2717.16],
                username=(),
                password=[-1198, "supplier_iduse_by_datename", 2446.82],
            )

    # Pynguin test_20
    def test_pynguin_20(self):
        with self.assertRaises(AttributeError):
            auth_.login(store="BUL+=hkf", username=(), password={413.68})


if __name__ == "__main__":
    unittest.main()
