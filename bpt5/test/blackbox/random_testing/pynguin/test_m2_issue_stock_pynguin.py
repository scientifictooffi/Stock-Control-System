"""M2 issue_stock - black-box: random testing with Pynguin (Lab 9).

Pynguin: --algorithm RANDOM --assertion_generation NONE --seed 0
--maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Branch coverage 6%: random inputs
are not a real Store, so each test expects an error or checks a value.

Tools: Pynguin, unittest, coverage.py.
"""

import sys
import unittest

import stock_control.movements.issuing

issuing_ = sys.modules["stock_control.movements.issuing"]


class TestIssueStockPynguinRandom(unittest.TestCase):

    # Random input from Pynguin raises KeyError
    def test_0(self):
        def var_0(*args, **kwargs):
            return 3510

        var_1 = complex
        var_2 = issuing_.Store(
            warehouses=var_1, transfers=2669.31, product_suppliers=-1436.64
        )
        var_4 = var_2.__eq__(other=var_0)
        with self.assertRaises(KeyError):
            issuing_.issue_stock(
                store=var_2,
                sku=var_4,
                quantity=var_0,
                warehouse=var_0,
                date=None,
            )

    def test_1(self):
        def var_0(*args, **kwargs):
            return []

        var_1 = issuing_.Store(categories=[0], suppliers=[], audit_log=var_0)
        var_3 = "55"
        var_4 = -1737
        var_5 = "R\x0cj"
        var_6 = "F}waJ9fJ_3IIm1t"
        var_7 = "\t0B"
        var_8 = issuing_.Movement(
            movement_id=b"\t\xc8dq_\xc10",
            sku=var_3,
            movement_type=(-1685,),
            quantity=var_4,
            warehouse=var_0,
            date=var_5,
            user=var_6,
            reason=var_7,
        )
        var_11 = object
        with self.assertRaises(KeyError):
            issuing_.issue_stock(
                store=var_1,
                sku=2159,
                quantity=var_11,
                warehouse=var_8,
                date=var_4,
                user=var_6,
            )

    # Random input from Pynguin raises KeyError
    def test_2(self):
        var_0 = "W|GNlGR?^TiV{"
        var_1 = list
        var_2 = 1623
        var_3 = issuing_.Movement(
            movement_id={},
            sku=var_0,
            movement_type=var_1,
            quantity=var_2,
            warehouse=var_0,
            date=var_1,
        )
        var_4 = var_3.__eq__(other=var_1)
        var_5 = issuing_.Store(users=var_4)
        with self.assertRaises(KeyError):
            issuing_.issue_stock(
                store=var_5,
                sku=var_2,
                quantity=var_1,
                warehouse="QW6=`%\\@) T",
                date=var_3,
            )

    # Random input from Pynguin raises KeyError
    def test_3(self):
        var_0 = issuing_.Store()
        var_1 = var_0.__eq__(other=var_0)
        var_2 = issuing_.Store(suppliers=var_1, purchase_orders=var_0)
        var_4 = complex
        var_5 = var_2.__eq__(other=var_4)
        var_6 = var_0.__eq__(other=var_1)
        with self.assertRaises(KeyError):
            issuing_.issue_stock(
                store=var_0,
                sku=var_5,
                quantity=var_5,
                warehouse=var_6,
                date="W",
            )

    def test_4(self):
        repr

    # Random input from Pynguin raises KeyError
    def test_5(self):
        var_0 = "r'P9gQ+[IcTTvYMs"
        var_1 = 2880
        var_2 = "=J\x0bY"
        var_3 = issuing_.Movement(
            movement_id=var_0,
            sku=var_0,
            movement_type="\x0cYuz5;FO=d'6i|O3\x0bR~",
            quantity=var_1,
            warehouse=var_0,
            date=var_0,
            reason=var_2,
        )
        var_4 = complex
        var_5 = var_3.__eq__(other=var_4)
        var_6 = issuing_.Store(batches=var_5, movements=[])
        var_7 = var_6.__eq__(other="qlt3")
        var_8 = issuing_.Store(
            batches=(
                b"\xdcf\xca\xc8\xdb\xecC\x07\xa5"
                b"\x84\x18\xd6\xd3\x14U[\xf4\x19"
            ),
            reservations=var_7,
            product_suppliers=b"\xc5\xdcC\xe6(W\xa0\x80\xf7T\x88\xb1%\xe9",
            users=-1477,
        )
        with self.assertRaises(KeyError):
            issuing_.issue_stock(
                store=var_6,
                sku=complex(-2513.4, -1454.467),
                quantity=var_8,
                warehouse=var_2,
                date=var_0,
                allow_partial=var_7,
            )

    def test_6(self):
        var_0 = issuing_.Store(
            categories="",
            warehouses=True,
            product_suppliers=b"\xbees\xacF\xfci\xf9",
            audit_log={"_V": "/=$B"},
        )

        def var_1(*args, **kwargs):
            return True

        with self.assertRaises(KeyError):
            issuing_.issue_stock(
                store=var_0,
                sku=var_1,
                quantity=complex(1677.206, -4488.556545),
                warehouse=var_1,
                date=-1971,
            )


if __name__ == "__main__":
    unittest.main()
