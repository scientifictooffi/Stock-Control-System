"""M7 reserve_stock - black-box: random testing with Pynguin (Lab 9).

Pynguin: --algorithm RANDOM --assertion_generation NONE --seed 0
--maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Branch coverage 6%: every random
input breaks the first rule, so each test expects ValueError.

Tools: Pynguin, unittest, coverage.py.
"""

import sys
import unittest

import stock_control.movements.reservations

reservations_ = sys.modules["stock_control.movements.reservations"]


class TestReserveStockPynguinRandom(unittest.TestCase):

    # Random input from Pynguin raises ValueError
    def test_0(self):
        var_0 = dict
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=complex(-554.04619, -4348.7500257),
                sku=2281,
                quantity='{\\=0;"Gv~F{8',
                customer=var_0,
                today=b"\xff\xee}\x1bM\x8dJ\xb4\x1f\x8cU\xd0\xec\x8a4\xf6\xcc",
            )

    def test_1(self):
        var_0 = reservations_.reserve_stock
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_0, sku=False, quantity=var_0, customer=(), today=None
            )

    # Random input from Pynguin raises ValueError
    def test_2(self):
        var_0 = hash
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store="d'",
                sku=complex(598.06, -1681.358),
                quantity=-2110.53,
                customer=[],
                today=var_0,
                hold_days=-3478,
                reservation_id=var_0,
            )

    # Random input from Pynguin raises ValueError
    def test_3(self):
        var_0 = str
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_0,
                sku=var_0,
                quantity=None,
                customer=set(),
                today=True,
                hold_days=var_0,
                action=var_0,
            )

    def test_4(self):
        var_0 = abs
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=-1997.46,
                sku=var_0,
                quantity=var_0,
                customer={},
                today=var_0,
                hold_days=None,
            )

    # Random input from Pynguin raises ValueError
    def test_5(self):
        var_0 = "=ZA-lh1)#FK"
        var_1 = 0
        var_2 = "+\x0b`ru~gt\rNJ:.g="
        var_3 = '/J!WD1s*@k[" Z(E'
        var_4 = reservations_.Reservation(
            reservation_id={},
            sku=var_0,
            quantity=var_1,
            customer=var_0,
            created_date=var_2,
            expires_date=var_3,
            status=var_0,
        )
        var_5 = var_4.__eq__(other=var_2)
        var_6 = reservations_.Store(
            movements={1006.68, "ETd*A;(p|B\x0c"}, audit_log=var_5
        )
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_6,
                sku=True,
                quantity=var_6,
                customer=var_0,
                today=var_0,
                action="qe+Gv.]}",
            )

    def test_6(self):
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store={False, "m&l8[>k-", -1944},
                sku=-543.88,
                quantity=-2531.19,
                customer=["NKX4*Q>;\rt2K&k^o=J"],
                today={"9,Vu\t|V${colU": -614},
                hold_days=-1,
                reservation_id=[],
            )

    # Random input from Pynguin raises ValueError
    def test_7(self):
        var_0 = set
        var_1 = reservations_.Reservation(
            reservation_id=[435, False, "N6/\x0b|lJ9Q"],
            sku=var_0,
            quantity=var_0,
            customer=var_0,
            created_date=var_0,
            expires_date=var_0,
        )
        var_2 = var_1.__eq__(other=var_1)

        def var_3(*args, **kwargs):
            return True

        var_4 = var_1.__eq__(other=var_3)
        var_5 = reservations_.Store(
            categories=b"3\xccBS\xb3\xb5@\xc8B",
            movements=complex(-2520.0, -1501.32805),
            transfers=var_2,
            reservations=965.28,
            product_suppliers=var_4,
        )
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_5,
                sku=(),
                quantity=var_3,
                customer=var_3,
                today=var_1,
            )

    # Random input from Pynguin raises ValueError
    def test_8(self):
        var_0 = abs
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=-940,
                sku=(1079.35,),
                quantity=var_0,
                customer=(),
                today=775,
                reservation_id=complex(-4118.0, 369.252942),
            )

    def test_9(self):
        var_0 = "uMINY$DQQ"
        var_1 = -3298
        var_2 = complex
        var_3 = reservations_.Reservation(
            reservation_id=var_0,
            sku=var_0,
            quantity=var_1,
            customer={
                "lMa41eK}ZEd]VL-`w\\!": "\x0c$",
                "%Q:[q": -350.42,
                "+6Mb?.PGt#W5Z<": 238,
            },
            created_date=var_0,
            expires_date=var_2,
        )
        var_4 = var_3.__eq__(other=var_0)
        var_5 = var_3.__eq__(other=False)
        var_6 = reservations_.Store(
            products=var_4,
            transfers=var_5,
            suppliers={-5900, True},
            purchase_orders=var_2,
        )
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_6,
                sku=83.74,
                quantity=2444.64,
                customer=2583,
                today=-1685.96,
            )

    # Random input from Pynguin raises ValueError
    def test_10(self):
        def var_0(*args, **kwargs):
            return "I{LH]W?h/%bwd|dy3_"

        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_0,
                sku=var_0,
                quantity=var_0,
                customer=set(),
                today=var_0,
            )

    def test_11(self):
        var_0 = "8is\ne\njOX{(qL{"
        var_1 = str
        var_2 = "Da\t2\x0bu;3.$L"
        var_3 = reservations_.Reservation(
            reservation_id=[],
            sku=var_0,
            quantity=var_1,
            customer=complex(1464.1, -975.9),
            created_date=var_2,
            expires_date=var_0,
        )
        var_4 = var_3.__eq__(other=var_3)
        var_5 = reservations_.Store(
            warehouses=None, reservations=var_4, purchase_orders=var_0
        )
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_5,
                sku=var_4,
                quantity=("v4=yxNeIBL;>o",),
                customer="",
                today=var_2,
                action=-4035.86,
            )

    # Random input from Pynguin raises ValueError
    def test_12(self):
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store="[F",
                sku=-528,
                quantity=-1882.53,
                customer="XFmBu=T]`A421>y9[E",
                today=-150.66,
                hold_days=complex(1906.7505, 701.23),
            )

    # Random input from Pynguin raises ValueError
    def test_13(self):
        var_0 = bool
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=3076,
                sku=False,
                quantity=var_0,
                customer=var_0,
                today=1607.2,
            )

    def test_14(self):
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=True,
                sku=531.71,
                quantity="i*g?q.lb,YAywrP^1",
                customer="",
                today=complex(1209.2, -2115.63556),
                action=b"@sT\xae|x\x89",
            )

    # Random input from Pynguin raises ValueError
    def test_15(self):
        def var_0(*args, **kwargs):
            return -924

        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=None,
                sku=(1244, -112, -890.1),
                quantity=(True,),
                customer={},
                today=-1031.98,
                action={"\n ya": False},
                reservation_id=var_0,
            )

    def test_16(self):
        var_0 = hash
        var_1 = "@ur\x0cb.}iv"
        var_2 = "3N?V6=\x0c\x0bA$<\x0bSX"
        var_3 = reservations_.Reservation(
            reservation_id=var_0,
            sku=var_1,
            quantity=var_0,
            customer="|+@'NpCcU@",
            created_date=var_1,
            expires_date=var_2,
        )
        var_4 = var_3.__eq__(other=var_0)
        var_5 = reservations_.Store(
            batches=complex(-1690.0, -2332.198),
            reservations=var_4,
            suppliers=var_1,
        )
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_5,
                sku=631.58,
                quantity=var_0,
                customer=var_1,
                today=-756,
            )

    # Random input from Pynguin raises ValueError
    def test_17(self):
        def var_0(*args, **kwargs):
            return []

        var_3 = "+q8!g["
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_3,
                sku={"5", 496, 189},
                quantity=var_0,
                customer=var_0,
                today=b"\xef|n\x14",
                action=b"\xba\xd9l\x82!\x14\xa0\x81\xf5\x08\xba\xe1",
            )

    # Random input from Pynguin raises ValueError
    def test_18(self):
        var_0 = str
        var_1 = reservations_.Store(
            products=b"OU\xdb\xc3\xdd\x000\xa8\xa6M\xa3",
            warehouses=var_0,
            batches=var_0,
            movements=False,
            product_suppliers=var_0,
            purchase_orders=-1966.56,
        )
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_1,
                sku=var_1,
                quantity=None,
                customer=b"\xcc\xc9\xffMu\xcf\x0e#Y,\x7f9\xed;",
                today=var_0,
            )

    def test_19(self):
        var_0 = float
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=False,
                sku=b"\xda",
                quantity=var_0,
                customer=False,
                today="qO}5/ s+0V 1R",
            )

    # Random input from Pynguin raises ValueError
    def test_20(self):
        var_0 = tuple
        var_1 = reservations_.Reservation(
            reservation_id=var_0,
            sku=var_0,
            quantity=var_0,
            customer=var_0,
            created_date=(),
            expires_date=355.4,
        )
        var_2 = var_1.__eq__(other=var_0)
        var_4 = var_1.__eq__(other=complex(4977.5, 874.93))
        var_5 = var_1.__eq__(other=var_0)
        var_6 = reservations_.Store(
            products=var_2,
            warehouses=var_4,
            batches=var_5,
            movements=complex(-547.9661832, -339.7866),
            audit_log=var_0,
        )
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_6,
                sku=var_0,
                quantity=(),
                customer=False,
                today=var_2,
                hold_days=complex(-652.513573, -3848.0),
                reservation_id=(),
            )

    def test_21(self):
        var_0 = tuple
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=False,
                sku=[],
                quantity=None,
                customer=var_0,
                today=var_0,
                hold_days=1248,
                action=False,
            )

    # Random input from Pynguin raises ValueError
    def test_22(self):
        var_0 = float
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_0,
                sku=var_0,
                quantity=b"\xac\x8dZ-%\xcc\x1fI\xbb\xd8\xcc\xbd\xc2K",
                customer=var_0,
                today=var_0,
                hold_days=b"v\xd1\xa0Y\x81",
                reservation_id=var_0,
            )

    # Random input from Pynguin raises ValueError
    def test_23(self):
        var_0 = dict
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=1545,
                sku=complex(2541.8413684, -2173.57),
                quantity=complex(-147.21, 279.43887),
                customer=var_0,
                today=var_0,
                reservation_id=var_0,
            )

    def test_24(self):
        var_0 = float
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=1,
                sku=-4107,
                quantity=[True, -858, 3],
                customer=2010,
                today=-171,
                action=set(),
                reservation_id=var_0,
            )

    # Random input from Pynguin raises ValueError
    def test_25(self):
        var_0 = hash
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_0,
                sku=var_0,
                quantity=(),
                customer={730.81},
                today=-2238.61,
            )

    def test_26(self):
        var_0 = dict
        var_1 = "4F3]1Wwr`mXd`\x0b P*7x"
        var_2 = reservations_.Reservation(
            reservation_id=(False,),
            sku=complex(-193.5359, -811.942633),
            quantity=var_0,
            customer=var_0,
            created_date=var_1,
            expires_date=var_0,
        )
        var_3 = var_2.__eq__(other=var_0)
        var_4 = reservations_.Store(
            products=var_3,
            movements=var_0,
            suppliers=var_0,
            purchase_orders={"]B H=ztO07\x0b", -2238},
        )

        def var_5(*args, **kwargs):
            return 2

        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_4,
                sku=var_5,
                quantity=var_5,
                customer=var_0,
                today=b"]\x10h0\\\xf2\xf4\x93@\xcc&6",
                hold_days="-*=<c;lJwXxVnORKcE",
                reservation_id=var_5,
            )

    # Random input from Pynguin raises ValueError
    def test_27(self):
        var_0 = ")p\x0bgN+[ ZK]Y;|h3\t/"
        var_1 = 'B"xO'
        var_2 = ".P(|ed<)orF?*Pi5a4"
        var_3 = reservations_.Reservation(
            reservation_id=var_0,
            sku=var_1,
            quantity={
                "p&B_SdDykj\nqD": ".k7dgw,AAn7z,LdQxG",
                "d**73H~S": 2099.86,
            },
            customer=var_0,
            created_date="51gN",
            expires_date=var_2,
        )
        var_4 = var_3.__eq__(other=var_0)
        var_5 = hash
        var_6 = var_3.__eq__(other=var_5)
        var_7 = reservations_.Store(
            categories=var_4,
            movements=var_2,
            reservations=var_6,
            suppliers=var_5,
            purchase_orders={-1737, True, 1},
        )
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_7,
                sku=var_1,
                quantity=var_1,
                customer=var_5,
                today=var_5,
            )

    # Random input from Pynguin raises ValueError
    def test_28(self):
        var_0 = reservations_.Store(warehouses=False, transfers=False)

        def var_1(*args, **kwargs):
            return 1774

        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_0,
                sku=var_0,
                quantity=var_1,
                customer=var_1,
                today=var_0,
                hold_days=var_0,
                action=var_1,
            )

    def test_29(self):
        def var_0(*args, **kwargs):
            return []

        var_1 = -1067
        var_2 = "4l@1%"
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_0,
                sku=var_0,
                quantity=var_2,
                customer=var_0,
                today=var_1,
                hold_days=var_0,
                reservation_id=var_2,
            )


if __name__ == "__main__":
    unittest.main()
