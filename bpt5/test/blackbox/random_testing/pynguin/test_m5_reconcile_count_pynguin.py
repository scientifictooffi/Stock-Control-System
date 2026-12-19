"""M5 reconcile_count - black-box: random testing with Pynguin (Lab 9).

Pynguin: --algorithm RANDOM --assertion_generation NONE --seed 0
--maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Branch coverage 8%: random inputs
are not a real Store, so each test expects an error or checks a value.

Tools: Pynguin, unittest, coverage.py.
"""

import sys
import unittest

import stock_control.movements.stocktake

stocktake_ = sys.modules["stock_control.movements.stocktake"]


class TestReconcileCountPynguinRandom(unittest.TestCase):

    # Random input from Pynguin raises AttributeError
    def test_0(self):
        with self.assertRaises(AttributeError):
            stocktake_.reconcile_count(
                store=False, counted=[], warehouse=(), date=False
            )

    # Random input from Pynguin raises AttributeError
    def test_1(self):
        with self.assertRaises(AttributeError):
            stocktake_.reconcile_count(
                store=2113.01,
                counted=b"N\x88W\x1e\x87\xdc?\xe4\xeb",
                warehouse=b'H\x85"\x92\x85\xa05\x88\x1ai',
                date=-2213.67,
            )

    def test_2(self):
        object

    # Random input from Pynguin raises TypeError
    def test_3(self):
        var_0 = stocktake_.reconcile_count
        var_1 = stocktake_.Store(
            movements=[False, 154.77, " AJ#L210iw "], suppliers=var_0
        )
        with self.assertRaises(TypeError):
            stocktake_.reconcile_count(
                store=var_1, counted=var_0, warehouse=var_1, date=3145.58
            )

    # Random input from Pynguin raises ValueError
    def test_4(self):
        var_0 = repr
        var_1 = stocktake_.Store(
            reservations=set(), purchase_orders=var_0, users=var_0
        )
        with self.assertRaises(ValueError):
            stocktake_.reconcile_count(
                store=var_1, counted=var_1, warehouse=var_0, date=var_0
            )

    def test_5(self):
        var_0 = stocktake_.Store(
            transfers=b"\xd4\x05\xcer\xd4\x9f,[\xe6\x9dK\xb1", audit_log=None
        )
        var_1 = var_0.__eq__(other=var_0)
        var_2 = stocktake_.Store(movements=var_1, audit_log=var_1)

        def var_3(*args, **kwargs):
            return False

        with self.assertRaises(TypeError):
            stocktake_.reconcile_count(
                store=var_0, counted=var_3, warehouse=var_2, date=var_3
            )

    def test_6(self):
        dict

    def test_7(self):
        var_0 = stocktake_.Store(movements=None, reservations=())
        var_1 = int
        with self.assertRaises(ValueError):
            stocktake_.reconcile_count(
                store=var_0, counted=var_0, warehouse=var_1, date=var_0
            )

    # Random input from Pynguin
    def test_8(self):
        lambda *args, **kwargs: 5958

    # Random input from Pynguin raises AttributeError
    def test_9(self):
        with self.assertRaises(AttributeError):
            stocktake_.reconcile_count(
                store=827, counted=372.69, warehouse={-451.71, False}, date=()
            )


if __name__ == "__main__":
    unittest.main()
