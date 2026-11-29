"""R4 value_inventory - black-box: random testing with Pynguin.

Pynguin: --algorithm RANDOM --seed 0 --maximum_iterations 30,
changed from pytest to unittest. Each test: random method -> ValueError.
"""
import sys
import unittest

import stock_control.reporting.valuation

valuation_ = sys.modules["stock_control.reporting.valuation"]


class TestValueInventoryPynguin(unittest.TestCase):

    def test_1(self):
        with self.assertRaises(ValueError):
            valuation_.value_inventory(store=4492,
                                       method='1b}P{\\=0;"Gv~F{8o')

    def test_13(self):
        with self.assertRaises(ValueError):
            valuation_.value_inventory(store=[True], method=8.5)

    def test_16(self):
        with self.assertRaises(ValueError):
            valuation_.value_inventory(store=0,
                                       method=b"5\xa4\n\xff\xf2\xcc7\x9f%")

    def test_18(self):
        with self.assertRaises(ValueError):
            valuation_.value_inventory(
                store=complex(1544.40728, -1671.878363),
                method="\nqB'/RZN:.t2[")

    def test_22(self):
        with self.assertRaises(ValueError):
            valuation_.value_inventory(store=(), method=2154.97)

    def test_26(self):
        with self.assertRaises(ValueError):
            valuation_.value_inventory(store=(True,), method=-2223)


if __name__ == "__main__":
    unittest.main()
