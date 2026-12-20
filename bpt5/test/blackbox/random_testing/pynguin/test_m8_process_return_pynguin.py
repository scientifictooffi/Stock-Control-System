"""M8 process_return - black-box: random testing with Pynguin (Lab 9).

Pynguin: --algorithm RANDOM --assertion_generation NONE --seed 0
--maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Branch coverage 8%: every random
input breaks the first rule, so each test expects an error.

Tools: Pynguin, unittest, coverage.py.
"""

import sys
import unittest

import stock_control.movements.returns

returns_ = sys.modules["stock_control.movements.returns"]


class TestProcessReturnPynguinRandom(unittest.TestCase):

    def test_0(self):
        def var_0(*args, **kwargs):
            return -104

        var_1 = returns_.Store(batches=var_0, suppliers=var_0)
        with self.assertRaises(KeyError):
            returns_.process_return(
                store=var_1,
                sku=var_0,
                quantity=complex(-719.664, 692.7),
                sold_quantity={-147.77},
                sale_date=-823.47,
                return_date=var_0,
                condition=var_0,
                warehouse=(),
            )

    # Random input from Pynguin raises KeyError
    def test_1(self):
        var_0 = "@A6{v_%hx/7NRz-sw"
        var_1 = returns_.Movement(
            movement_id=None,
            sku=var_0,
            movement_type=[],
            quantity=True,
            warehouse=False,
            date=var_0,
        )
        var_2 = var_1.__eq__(other=var_0)
        var_3 = returns_.Store(batches=var_2, movements=var_0)
        var_4 = list
        with self.assertRaises(KeyError):
            returns_.process_return(
                store=var_3,
                sku=complex(-1485.79, 1982.67),
                quantity=False,
                sold_quantity=var_1,
                sale_date=var_4,
                return_date=var_4,
                condition=b"\xbees\xacF\xfci\xf9",
                warehouse=b"\x96>\xbd5\xdb\x0b",
                user=var_4,
            )

    # Random input from Pynguin raises KeyError
    def test_2(self):
        var_0 = returns_.Store()
        var_1 = complex
        with self.assertRaises(KeyError):
            returns_.process_return(
                store=var_0,
                sku=var_1,
                quantity=var_0,
                sold_quantity=-2436,
                sale_date=-2913,
                return_date=var_1,
                condition=b"\xdb\xb3b\xa7z<d\xa3\xb8\x18k\x0e\xac\xd7K\x99+",
                warehouse=var_1,
            )

    # Random input from Pynguin raises KeyError
    def test_3(self):
        var_0 = bool
        var_1 = "pN`:G"
        var_2 = returns_.Movement(
            movement_id=var_0,
            sku=var_1,
            movement_type=var_1,
            quantity=1124,
            warehouse=var_0,
            date=[],
            reason=var_1,
        )
        var_3 = var_2.__eq__(other=var_1)
        var_4 = var_2.__eq__(other=var_1)
        var_5 = returns_.Store(
            movements=var_3, suppliers=var_4, product_suppliers=var_4
        )
        with self.assertRaises(KeyError):
            returns_.process_return(
                store=var_5,
                sku=(-1259.22, 'D8^tGtM3<Hjn"8'),
                quantity=None,
                sold_quantity=var_1,
                sale_date=var_5,
                return_date=var_2,
                condition=None,
                warehouse=3563.9,
            )

    # Random input from Pynguin raises KeyError
    def test_4(self):
        def var_0(*args, **kwargs):
            return "kGmPt-)p4?(\noW([V.<"

        var_1 = "Ke\x0b2RKnZt}^"
        var_2 = ';\t"Q\nO'
        var_3 = -1632
        var_4 = "cjwmO"
        var_5 = returns_.Movement(
            movement_id=var_0,
            sku=var_1,
            movement_type=var_2,
            quantity=var_3,
            warehouse=var_1,
            date=var_4,
            reason=var_2,
        )
        var_6 = var_5.__eq__(other=var_0)
        var_7 = var_5.__eq__(other={1507.71, -1305, '"EU_'})
        var_8 = var_5.__eq__(other="cDg#hi8Ho53!Y9,&6h=")
        var_9 = returns_.Store(
            categories=var_6,
            warehouses=var_4,
            batches=var_4,
            users=var_7,
            audit_log=var_8,
        )
        with self.assertRaises(KeyError):
            returns_.process_return(
                store=var_9,
                sku=None,
                quantity=-1,
                sold_quantity=var_1,
                sale_date=var_9,
                return_date=var_7,
                condition=var_1,
                warehouse=var_7,
            )

    def test_5(self):
        var_0 = complex
        var_1 = returns_.Movement(
            movement_id=609.89,
            sku=var_0,
            movement_type=var_0,
            quantity=var_0,
            warehouse=-2478,
            date=complex(87.0, 2090.5),
            reason=complex(-2788.99123, 5773.64561),
        )
        var_3 = var_1.__eq__(other=set())
        var_6 = object
        var_9 = var_1.__eq__(other=var_0)
        var_10 = var_1.__eq__(other=var_0)
        var_11 = var_1.__eq__(other=-2040)
        var_12 = var_1.__eq__(other=var_6)
        var_13 = returns_.Store(transfers=(), product_suppliers=var_9)
        var_14 = var_13.__eq__(other=339)
        var_15 = returns_.Store(
            batches=var_9,
            transfers=var_3,
            reservations=var_10,
            product_suppliers=var_11,
            users=var_12,
            audit_log=var_14,
        )
        with self.assertRaises(KeyError):
            returns_.process_return(
                store=var_13,
                sku=b"\xab",
                quantity=var_0,
                sold_quantity=b"dg",
                sale_date=var_9,
                return_date="R",
                condition={"\nFG~Din,}", 461.45, 2041.47},
                warehouse=var_15,
            )


if __name__ == "__main__":
    unittest.main()
