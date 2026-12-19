"""M1 receive_stock - black-box: random testing with Pynguin (Lab 9).

Pynguin: --algorithm RANDOM --assertion_generation NONE --seed 0
--maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Branch coverage 9%: random inputs
are not a real Store, so each test expects an error or checks a value.

Tools: Pynguin, unittest, coverage.py.
"""

import sys
import unittest

import stock_control.movements.receiving

receiving_ = sys.modules["stock_control.movements.receiving"]


class TestReceiveStockPynguinRandom(unittest.TestCase):

    # Random input from Pynguin raises KeyError
    def test_0(self):
        def var_0(*args, **kwargs):
            return 3510

        var_1 = "~Y+l`]q\x0b7]k"
        var_2 = -2452
        var_3 = receiving_.Movement(
            movement_id=b"Yo.\x0f\x80w\n\x98\x19\xb3",
            sku=var_1,
            movement_type={3379.15},
            quantity=var_2,
            warehouse="G ",
            date=var_0,
            user=var_2,
        )
        var_4 = var_3.__eq__(other=var_2)
        var_5 = receiving_.Store(
            categories=var_0, warehouses=var_4, audit_log=var_3
        )
        with self.assertRaises(KeyError):
            receiving_.receive_stock(
                store=var_5,
                sku=var_4,
                quantity=var_0,
                warehouse=var_0,
                date=None,
            )

    # Random input from Pynguin raises KeyError
    def test_1(self):
        def var_0(*args, **kwargs):
            return []

        var_1 = receiving_.Store(categories=[0], suppliers=[], audit_log=var_0)
        with self.assertRaises(KeyError):
            receiving_.receive_stock(
                store=var_1,
                sku=var_0,
                quantity=var_0,
                warehouse=b"^\xb0\x06\xee\x9a;\xdb$/t",
                date=var_0,
            )

    # Random input from Pynguin raises KeyError
    def test_2(self):
        var_0 = "=2fy\\50w"
        var_1 = receiving_.Batch(
            batch_id=var_0,
            sku=var_0,
            warehouse=var_0,
            quantity=None,
            received_date=var_0,
        )
        var_2 = var_1.__eq__(other=var_1)
        var_3 = receiving_.Store(
            warehouses=[], transfers=var_2, users=-1014.36
        )
        var_4 = bool
        with self.assertRaises(KeyError):
            receiving_.receive_stock(
                store=var_3,
                sku=var_4,
                quantity=var_4,
                warehouse={-463.64, 2},
                date=var_4,
                user=var_4,
            )

    def test_3(self):
        var_0 = "th"
        var_1 = "i%>L ]ie$"
        var_2 = receiving_.Movement(
            movement_id=896.3,
            sku=var_0,
            movement_type=var_1,
            quantity=var_0,
            warehouse=var_0,
            date=[],
        )
        var_3 = var_2.__eq__(other=var_1)
        var_4 = receiving_.Store(warehouses=None, audit_log=var_3)
        var_6 = var_2.__eq__(other=b"\x85\n\x07\xdc\xb5\xae\xcd\x96")
        with self.assertRaises(KeyError):
            receiving_.receive_stock(
                store=var_4,
                sku=complex(686.2417049, 1719.084638),
                quantity={
                    "rVE1\rwR-%)g{G|+@": 663.36,
                    "u?x\x0cDaLi": 2179.64,
                    "<\x0bSX;+\t%ok0ydN{w": 'Pg:"ym_1qHx{{d[3',
                },
                warehouse=var_6,
                date=var_3,
                use_by_date=-472,
            )

    # Random input from Pynguin raises KeyError
    def test_4(self):
        var_0 = "-h"
        var_1 = "{8"
        var_2 = str
        var_3 = receiving_.Batch(
            batch_id=var_0,
            sku=var_1,
            warehouse=var_0,
            quantity=var_2,
            received_date=var_0,
            use_by_date=complex(-1023.462439, -838.0),
            cost=-60,
        )
        var_4 = var_3.__eq__(other=var_2)
        var_5 = var_3.__eq__(other=var_2)
        var_6 = receiving_.Store(
            batches=var_4, transfers=var_5, reservations={"5m[I", True, -1214}
        )
        with self.assertRaises(KeyError):
            receiving_.receive_stock(
                store=var_6,
                sku=var_2,
                quantity=var_4,
                warehouse=var_1,
                date=complex(-1331.0, -55.6),
                use_by_date=complex(-1615.7, 650.6),
            )

    def test_5(self):
        var_0 = "]6"
        var_1 = "@&<]LRqO}5/ "

        def var_2(*args, **kwargs):
            return ["E\nzB", -1566.98]

        var_3 = 949
        var_4 = receiving_.Batch(
            batch_id=var_0,
            sku=var_1,
            warehouse=var_2,
            quantity=var_3,
            received_date=var_2,
            received_quantity=var_0,
        )
        var_5 = var_4.__eq__(other=complex(575.08, 1200.286))
        var_6 = receiving_.Store(
            categories={419, 0, "TcK\nsfFhpu;)E["},
            movements=-1686.49,
            suppliers=b"\x1c\x0ct\x87\xfb\x87",
            users=var_5,
        )
        with self.assertRaises(KeyError):
            receiving_.receive_stock(
                store=var_6,
                sku=complex(3480.025179, 3326.0),
                quantity=None,
                warehouse=b"#%\x905\xa5[]\x19\x18`} U\x92\xe4\x854\x9b9",
                date=var_4,
            )


if __name__ == "__main__":
    unittest.main()
