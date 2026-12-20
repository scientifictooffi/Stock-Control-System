"""M9 get_movements - black-box: random testing with Pynguin (Lab 9).

Pynguin: --algorithm RANDOM --assertion_generation NONE --seed 0
--maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Branch coverage 24%: random inputs are
not a real Store, so each test expects an error.

Tools: Pynguin, unittest, coverage.py.
"""

import sys
import unittest

import stock_control.movements.history

history_ = sys.modules["stock_control.movements.history"]


class TestGetMovementsPynguinRandom(unittest.TestCase):

    def test_0(self):
        with self.assertRaises(ValueError):
            history_.get_movements(
                store="Dc~9",
                sku=b"\x9c\xa3\xe94\xf7\x8dzq\xdd\x85B",
                movement_type=None,
                start_date=False,
                end_date=3,
            )

    # Random input from Pynguin raises AttributeError
    def test_1(self):
        def var_0(*args, **kwargs):
            return 930

        with self.assertRaises(AttributeError):
            history_.get_movements(
                store={"8b]\ngj4a`(^O{&z": 'R-zV"[?`JaF;e!.=Go'},
                warehouse=var_0,
            )

    def test_2(self):
        def var_0(*args, **kwargs):
            return True

        with self.assertRaises(ValueError):
            history_.get_movements(store=None, start_date=var_0)

    # Random input from Pynguin raises ValueError
    def test_3(self):
        var_0 = history_.Store(
            products=680.77, purchase_orders=[-314.0, 3, -1191.99]
        )
        var_1 = hash
        with self.assertRaises(ValueError):
            history_.get_movements(
                store=var_0, movement_type=var_1, end_date=True
            )

    # Random input from Pynguin raises AttributeError
    def test_4(self):
        with self.assertRaises(AttributeError):
            history_.get_movements(
                store=b"\xcc\xca\x1d\xdcA\"\xa7\x85\xd1\xa6\xa5X\x1d\xdf'"
            )

    # Random input from Pynguin raises ValueError
    def test_5(self):
        with self.assertRaises(ValueError):
            history_.get_movements(store=None, end_date=b"[\xb1\x07X")

    # Random input from Pynguin raises AttributeError
    def test_6(self):
        with self.assertRaises(AttributeError):
            history_.get_movements(store=1888.55)

    def test_7(self):
        def var_0(*args, **kwargs):
            return "U;9S*\n"

        with self.assertRaises(ValueError):
            history_.get_movements(store=var_0, sku=var_0, movement_type=var_0)

    def test_8(self):
        with self.assertRaises(ValueError):
            history_.get_movements(
                store=(), movement_type=complex(1048.23111, -1667.38)
            )

    def test_9(self):
        var_0 = history_.Store(suppliers=())
        with self.assertRaises(ValueError):
            history_.get_movements(
                store=var_0,
                sku='t3&h"',
                movement_type=b"\xc5\xdcC\xe6(W\xa0\x80\xf7T\x88\xb1%\xe9",
                end_date=var_0,
            )

    def test_10(self):
        with self.assertRaises(ValueError):
            history_.get_movements(
                store=b"\xdex:\xa7\xb5_\xa1\xea[nG[\xf9f\xc4\xc4\xb6",
                sku=1203.71,
                movement_type=2,
                start_date=(-1773.62,),
            )

    def test_11(self):
        with self.assertRaises(AttributeError):
            history_.get_movements(store=[], warehouse=149, start_date=None)

    # Random input from Pynguin raises AttributeError
    def test_12(self):
        with self.assertRaises(AttributeError):
            history_.get_movements(store=True, warehouse=set())

    # Random input from Pynguin raises ValueError
    def test_13(self):
        with self.assertRaises(ValueError):
            history_.get_movements(
                store={False},
                end_date=b"\xf3v\xb5\x8a5\xe4^\xb4\x0b\x05g5\x16",
            )

    def test_14(self):
        var_0 = history_.Store(
            reservations="gz*\\\x0c\x0b0a[F", product_suppliers=None
        )
        with self.assertRaises(ValueError):
            history_.get_movements(store="Rz-swE'!V{fS", start_date=var_0)

    # Random input from Pynguin raises AttributeError
    def test_15(self):
        def var_0(*args, **kwargs):
            return ["^l\tv&\x0cC{ 2}Wp7QlM#", -817.36, 1558.67]

        with self.assertRaises(AttributeError):
            history_.get_movements(store=var_0, sku=var_0, warehouse=var_0)

    # Random input from Pynguin raises ValueError
    def test_16(self):
        with self.assertRaises(ValueError):
            history_.get_movements(
                store=b"@sT\xae|x\x89", start_date="$Ei9ij4N?+e\\"
            )

    # Random input from Pynguin raises ValueError
    def test_17(self):
        var_0 = int
        with self.assertRaises(ValueError):
            history_.get_movements(store=var_0, movement_type=var_0)

    # Random input from Pynguin raises LookupError
    def test_18(self):
        var_0 = abs
        var_1 = history_.Store(
            categories=var_0,
            warehouses={2435, 2954.07, 2073.2},
            batches={-3632.1, "xO'@/cDg#hi8Ho53"},
        )
        with self.assertRaises(LookupError):
            history_.get_movements(store=var_1, sku=var_1)

    # Random input from Pynguin raises ValueError
    def test_19(self):
        var_0 = tuple
        var_1 = history_.Store(products=var_0, audit_log=None)
        with self.assertRaises(ValueError):
            history_.get_movements(store=var_1, start_date=set(), end_date=524)

    def test_20(self):
        var_0 = object
        with self.assertRaises(AttributeError):
            history_.get_movements(
                store=b"z\xfd\xe7\xb7\xf8\xd8\xa7", sku=var_0
            )

    # Random input from Pynguin raises ValueError
    def test_21(self):
        var_0 = complex
        with self.assertRaises(ValueError):
            history_.get_movements(
                store=var_0, movement_type=(), end_date=var_0
            )

    def test_22(self):
        var_0 = complex
        with self.assertRaises(ValueError):
            history_.get_movements(store=-2811.38, movement_type=var_0)

    # Random input from Pynguin raises ValueError
    def test_23(self):
        with self.assertRaises(ValueError):
            history_.get_movements(store="", sku=None, end_date="\tP:VZD")

    # Random input from Pynguin raises AttributeError
    def test_24(self):
        var_0 = str
        with self.assertRaises(AttributeError):
            history_.get_movements(
                store=-1414,
                warehouse=var_0,
                movement_type=var_0,
                end_date=var_0,
            )

    # Random input from Pynguin raises ValueError
    def test_25(self):
        with self.assertRaises(ValueError):
            history_.get_movements(
                store=complex(10.8173826, 1153.86445), end_date=953.58
            )

    def test_26(self):
        var_0 = abs
        with self.assertRaises(ValueError):
            history_.get_movements(store=var_0, end_date=[])

    # Random input from Pynguin raises ValueError
    def test_27(self):
        with self.assertRaises(ValueError):
            history_.get_movements(store=(), warehouse=None, end_date=[])

    # Random input from Pynguin raises ValueError
    def test_28(self):
        with self.assertRaises(ValueError):
            history_.get_movements(
                store=complex(1616.3, -2206.0),
                start_date="o*\\\\[5sU }=#Qh)(4}p",
                end_date="g4o<CqVB05ST",
            )

    def test_29(self):
        with self.assertRaises(AttributeError):
            history_.get_movements(store=False)


if __name__ == "__main__":
    unittest.main()
