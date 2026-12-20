"""M3 adjust_stock - black-box: random testing with Pynguin (Lab 9).

Pynguin: --algorithm RANDOM --assertion_generation NONE --seed 0
--maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Branch coverage 7%: random inputs
are not a real Store, so each test expects an error or checks a value.

Tools: Pynguin, unittest, coverage.py.
"""

import sys
import unittest

import stock_control.movements.adjustments

adjustments_ = sys.modules["stock_control.movements.adjustments"]


class TestAdjustStockPynguinRandom(unittest.TestCase):

    # Random input from Pynguin raises KeyError
    def test_0(self):
        var_0 = object
        var_1 = adjustments_.Store(
            batches=var_0, reservations=var_0, users=var_0
        )
        var_2 = var_1.__eq__(other=b"\x08\xa1ECb\x1dXJ")
        var_11 = var_1.__eq__(other=complex(429.193, -634.0))
        with self.assertRaises(KeyError):
            adjustments_.adjust_stock(
                store=var_1,
                sku=var_0,
                quantity_change=complex(-2245.1391, 317.9725),
                reason=var_2,
                warehouse=complex(-1275.98, 1982.67),
                date=var_11,
                approved_by=False,
                user=var_0,
            )

    def test_1(self):
        with self.assertRaises(AttributeError):
            adjustments_.adjust_stock(
                store=b"\xca\x99\xbc8\x01\xe4$\xd25",
                sku=[],
                quantity_change=False,
                reason=set(),
                warehouse=713.45,
                date=1761.27,
            )


if __name__ == "__main__":
    unittest.main()
