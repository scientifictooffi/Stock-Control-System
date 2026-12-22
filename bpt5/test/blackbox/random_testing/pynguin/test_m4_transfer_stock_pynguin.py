"""M4 transfer_stock - black-box: random testing with Pynguin (Lab 9).

Pynguin: --algorithm RANDOM --assertion_generation NONE --seed 0
--maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Branch coverage 11%: random inputs
are not a real Store, so each test expects an error or checks a value.

Tools: Pynguin, unittest, coverage.py.
"""

import sys
import unittest

import stock_control.movements.transfers

transfers_ = sys.modules["stock_control.movements.transfers"]


class TestTransferStockPynguinRandom(unittest.TestCase):

    # Random input from Pynguin raises ValueError
    def test_0(self):
        var_0 = object
        with self.assertRaises(ValueError):
            transfers_.transfer_stock(
                store=None,
                sku=var_0,
                quantity=var_0,
                from_warehouse='1b}P{\\=0;"Gv~F{8o',
                to_warehouse=var_0,
                action=var_0,
                transfer_id=var_0,
                date=(),
            )

    def test_1(self):
        def var_0(*args, **kwargs):
            return -1

        with self.assertRaises(ValueError):
            transfers_.transfer_stock(
                store=[4567.39, True],
                sku=-107,
                quantity={},
                from_warehouse=[">':^93f>o:,fObLe4:"],
                to_warehouse=None,
                action=var_0,
                date=var_0,
            )

    # Random input from Pynguin raises AttributeError
    def test_2(self):
        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store={False, -15.39, -1},
                sku=complex(2626.4230677, -1010.9385),
                quantity=(),
                from_warehouse=b"\xb2U(=9\xa3r",
                to_warehouse=(1351.29,),
                transfer_id=complex(-69.5185944, 1198.0),
                user=set(),
                date="}g",
            )

    # Random input from Pynguin raises AttributeError
    def test_3(self):
        var_0 = object
        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=complex(1209.0, -2687.84),
                sku=None,
                quantity=var_0,
                from_warehouse=False,
                to_warehouse=[],
            )

    def test_4(self):
        var_0 = tuple
        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=b"m\tMU\xbc\xaf\xe4'\xeb*\xa0\x90`\xce\xf9\xfd",
                sku=None,
                quantity=None,
                from_warehouse=None,
                to_warehouse=var_0,
            )

    # Random input from Pynguin raises AttributeError
    def test_5(self):
        def var_0(*args, **kwargs):
            return "Gkj@WL#M&#4,b]"

        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=var_0,
                sku=["dR"],
                quantity=var_0,
                from_warehouse=[],
                to_warehouse=None,
            )

    def test_6(self):
        var_0 = transfers_.Store()
        with self.assertRaises(KeyError):
            transfers_.transfer_stock(
                store=var_0,
                sku=None,
                quantity=var_0,
                from_warehouse=var_0,
                to_warehouse=var_0,
            )

    # Random input from Pynguin raises ValueError
    def test_7(self):
        var_0 = bytes
        with self.assertRaises(ValueError):
            transfers_.transfer_stock(
                store=(),
                sku=[],
                quantity=var_0,
                from_warehouse=[],
                to_warehouse="yt2f;|cm",
                action=var_0,
                transfer_id=var_0,
            )

    # Random input from Pynguin raises AttributeError
    def test_8(self):
        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=complex(362.503674, -1657.5675387),
                sku=False,
                quantity=False,
                from_warehouse={2180.09, -1097, True},
                to_warehouse=None,
                transfer_id={"2J,(7~=jJ", 0, -3641},
                date=complex(457.06974, 2140.9244),
            )

    def test_9(self):
        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=complex(1385.7, -2234.624317),
                sku=("create", -1929, " \nPHy"),
                quantity=True,
                from_warehouse="create",
                to_warehouse=None,
            )

    # Random input from Pynguin raises ValueError
    def test_10(self):
        var_0 = "wT\n\x0cJ;Fb"
        var_1 = transfers_.Batch(
            batch_id="i0\n$j[`+NKX4*",
            sku={"create": "2~ v,uzn\rR9,Vu\t", "create": -1},
            warehouse=var_0,
            quantity=var_0,
            received_date=var_0,
        )
        var_2 = var_1.__eq__(other=var_1)
        var_3 = float
        var_4 = "nI-aa*mxpxF`"
        var_5 = "?W;uW%"
        var_6 = transfers_.Movement(
            movement_id=var_0,
            sku=var_3,
            movement_type=var_4,
            quantity={44.3},
            warehouse=var_3,
            date=var_5,
        )
        var_7 = var_6.__eq__(other=var_4)
        var_8 = var_1.__eq__(other=b".")
        var_9 = transfers_.Store(
            products=var_2,
            movements=var_2,
            reservations=var_7,
            purchase_orders=var_8,
            users=var_3,
        )
        with self.assertRaises(ValueError):
            transfers_.transfer_stock(
                store=var_9,
                sku=complex(419.0, -707.1782303),
                quantity=(-1536.75, 459.81),
                from_warehouse=var_3,
                to_warehouse=var_3,
                action=var_7,
                transfer_id=-3878.91,
            )

    def test_11(self):
        var_0 = abs
        var_1 = "k.A\r#eLIi=J\x0bY"
        var_2 = transfers_.Batch(
            batch_id=var_0,
            sku=var_0,
            warehouse=var_1,
            quantity=var_0,
            received_date=var_1,
        )
        var_3 = var_2.__eq__(other=var_1)
        var_4 = transfers_.Store(
            batches={"create": -387.95},
            reservations=var_0,
            purchase_orders=var_3,
        )
        with self.assertRaises(TypeError):
            transfers_.transfer_stock(
                store=var_4,
                sku=var_0,
                quantity=var_3,
                from_warehouse="create",
                to_warehouse=var_3,
                action=["'_iM \t*DuM", True],
            )

    # Random input from Pynguin raises AttributeError
    def test_12(self):
        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=set(),
                sku={"create": "%Q:[q", "create": -3922.31, "create": -2401.5},
                quantity=b"U;\x81\xdft\nz\x9e\x1aD\xd5\x81}",
                from_warehouse=-1167.63,
                to_warehouse=complex(-307.6, -2621.59124),
            )

    # Random input from Pynguin raises AttributeError
    def test_13(self):
        def var_0(*args, **kwargs):
            return True

        var_1 = "3-I{LH]W"
        var_2 = 4133
        var_3 = transfers_.Transfer(
            transfer_id=var_0,
            sku=var_1,
            quantity=var_2,
            from_warehouse=var_1,
            to_warehouse=var_0,
        )
        var_4 = var_3.__eq__(other=set())
        var_5 = "n%(|/-Tj>_"
        var_6 = transfers_.Movement(
            movement_id=var_2,
            sku=var_0,
            movement_type="7jH",
            quantity=var_0,
            warehouse=var_1,
            date=var_1,
            reason=var_5,
        )
        var_7 = var_6.__eq__(other=None)
        var_8 = "2"
        var_9 = transfers_.Batch(
            batch_id=complex(2698.1, 52.43646),
            sku=var_8,
            warehouse=[-5079, -728.44, -206.26],
            quantity=var_0,
            received_date=var_8,
            use_by_date=-1377,
            cost=var_0,
            received_quantity=b"\xa0\x95\x90|\x10\xf4\xfe\x86zoQ",
        )
        var_10 = var_9.__eq__(other=var_0)
        var_11 = transfers_.Store(
            products=[False, 362.83, 54],
            categories=[1316.5, "tE%^0bYEOtT6,\x0b5"],
            movements=var_0,
            transfers=var_0,
            reservations=var_4,
            suppliers=var_7,
            audit_log=var_10,
        )
        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=var_11,
                sku=-917.24,
                quantity=var_0,
                from_warehouse=True,
                to_warehouse=-3724.85,
                user=var_1,
            )

    def test_14(self):
        var_0 = "V{fSLl%6t{ZN3ua"
        var_1 = 2
        var_2 = hash
        var_3 = "Y`7l{&JpvjsCi"
        var_4 = transfers_.Transfer(
            transfer_id=var_0,
            sku=var_0,
            quantity=var_1,
            from_warehouse=var_2,
            to_warehouse=var_3,
        )
        var_5 = complex
        var_6 = var_4.__eq__(other=var_5)
        var_7 = transfers_.Store(
            warehouses=var_6, transfers=5552.48, reservations={}
        )
        with self.assertRaises(ValueError):
            transfers_.transfer_stock(
                store=var_7,
                sku=var_2,
                quantity=var_1,
                from_warehouse=2972.47,
                to_warehouse={"create": -510},
                action=1819.58,
                user=var_4,
            )

    # Random input from Pynguin raises AttributeError
    def test_15(self):
        def var_0(*args, **kwargs):
            return [2430.95, 1]

        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=var_0,
                sku=None,
                quantity={"create": False},
                from_warehouse=var_0,
                to_warehouse={},
            )

    def test_16(self):
        with self.assertRaises(ValueError):
            transfers_.transfer_stock(
                store=complex(-1607.584, 893.0),
                sku=-4492.2,
                quantity={532},
                from_warehouse=complex(-930.3, 517.9),
                to_warehouse=set(),
                action=-1612.31,
            )

    # Random input from Pynguin raises AttributeError
    def test_17(self):
        var_0 = bytes
        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=var_0,
                sku=complex(-1835.402459, -367.872232),
                quantity=False,
                from_warehouse="0 FiG-\n8bL",
                to_warehouse=var_0,
            )

    # Random input from Pynguin raises KeyError
    def test_18(self):
        var_0 = "UD)RZLs]b}a=b#2[-"
        var_1 = "u25c~Db.O{g\x0b,;&pzB"

        def var_2(*args, **kwargs):
            return -141

        var_3 = transfers_.Batch(
            batch_id=var_0,
            sku=var_1,
            warehouse=var_2,
            quantity=var_1,
            received_date=var_1,
            cost=(),
        )
        var_4 = var_3.__eq__(other=var_2)
        var_5 = 795
        var_6 = transfers_.Transfer(
            transfer_id=var_0,
            sku=1821.7,
            quantity=var_5,
            from_warehouse=var_2,
            to_warehouse=var_3,
        )
        var_7 = var_6.__eq__(other=var_5)
        var_8 = transfers_.Store(
            categories=-1909.15,
            batches=var_4,
            movements=False,
            transfers=var_7,
            users=";U%\r,RqXq",
        )
        var_9 = var_8.__eq__(other=complex(97.575563, 910.55243))
        var_10 = transfers_.Store(
            products={"create": "&[lN`A^-Zr3{W</", "create": 1519.33},
            batches=var_9,
            transfers=b"\x83!\x9a1",
            users=(False, "create"),
        )
        with self.assertRaises(KeyError):
            transfers_.transfer_stock(
                store=var_8,
                sku=var_2,
                quantity=-362.36,
                from_warehouse=None,
                to_warehouse=("",),
                user=var_10,
            )

    def test_19(self):
        var_0 = "VE1\rwR"
        var_1 = "pCcU@>yu?x\x0cD"

        def var_2(*args, **kwargs):
            return "="

        var_3 = "GQ\x0cg?f"
        var_4 = transfers_.Transfer(
            transfer_id=var_0,
            sku=var_1,
            quantity=var_2,
            from_warehouse={"create", True, -2311.94},
            to_warehouse=1589.13,
            status=var_3,
        )
        var_5 = var_4.__eq__(other=var_3)
        var_6 = -775
        var_7 = transfers_.Movement(
            movement_id=False,
            sku=var_0,
            movement_type=(),
            quantity=var_6,
            warehouse=var_2,
            date=var_2,
        )
        var_8 = var_7.__eq__(other=var_2)
        var_9 = transfers_.Batch(
            batch_id=var_3,
            sku={True, "F?2LY<`A]v2dW~", "G)h4!QXUL1p+q8!g[b}"},
            warehouse=var_8,
            quantity=var_1,
            received_date=None,
            cost=var_6,
        )
        var_10 = var_9.__eq__(other=var_2)
        var_11 = transfers_.Store(
            categories=complex(-4802.54, 1136.2),
            warehouses=(94,),
            movements=var_5,
            transfers=var_8,
            product_suppliers=var_10,
            audit_log=var_4,
        )
        with self.assertRaises(TypeError):
            transfers_.transfer_stock(
                store=var_11,
                sku=set(),
                quantity=(560.44, True),
                from_warehouse=[],
                to_warehouse=var_7,
                transfer_id=var_2,
                date=(),
            )

    # Random input from Pynguin raises TypeError
    def test_20(self):
        var_0 = transfers_.transfer_stock
        var_1 = transfers_.Transfer(
            transfer_id=var_0,
            sku=var_0,
            quantity=None,
            from_warehouse=var_0,
            to_warehouse=[-1949, 1611.98],
        )
        var_2 = var_1.__eq__(other=[])
        var_3 = "hi8Ho53!Y9,&6h=X"
        var_4 = 2309
        var_5 = "bRy!T\\"
        var_6 = transfers_.Movement(
            movement_id=var_3,
            sku=var_2,
            movement_type=True,
            quantity=var_4,
            warehouse=var_3,
            date=var_5,
        )
        var_7 = var_6.__eq__(other=var_6)
        var_8 = transfers_.Store(
            products=var_0,
            warehouses=var_0,
            movements=[],
            product_suppliers=var_2,
            users=var_7,
        )
        var_11 = "Aa,"
        var_12 = transfers_.Batch(
            batch_id=False,
            sku=var_11,
            warehouse=var_11,
            quantity=complex(-1020.0, -3327.832326),
            received_date=(
                b"\xd1\xe6\xc4[\xac\xbct\xde\xe6"
                b"\xa8\xd5\x17T\x84l\xcc\xc9"
            ),
            use_by_date=complex(679.1647718, -322.709767),
            received_quantity=var_1,
        )
        var_13 = var_12.__eq__(other={False, 574, -1})
        var_14 = var_6.__eq__(other=complex(1224.0, 2320.23))
        with self.assertRaises(TypeError):
            transfers_.transfer_stock(
                store=var_8,
                sku=-363,
                quantity=var_14,
                from_warehouse=var_13,
                to_warehouse="\nz`1r|X\nCPS ",
                action={"create": 663},
                transfer_id=var_3,
                date=var_0,
            )

    def test_21(self):
        with self.assertRaises(ValueError):
            transfers_.transfer_stock(
                store=b"z\xfd\xe7\xb7\xf8\xd8\xa7",
                sku=None,
                quantity=-2105,
                from_warehouse=True,
                to_warehouse={
                    "create": -2565,
                    "create": "km}|zpfJ ",
                    "create": "lP3\\9nNQa9]+v'8rF\tV",
                },
                action=complex(1976.54, 273.0),
                transfer_id=-2714.97,
            )

    # Random input from Pynguin raises ValueError
    def test_22(self):
        var_0 = abs
        with self.assertRaises(ValueError):
            transfers_.transfer_stock(
                store=339,
                sku=var_0,
                quantity=var_0,
                from_warehouse=(),
                to_warehouse=var_0,
                action=var_0,
                transfer_id=var_0,
            )

    # Random input from Pynguin raises ValueError
    def test_23(self):
        var_0 = "o^Mf'w"
        var_1 = 1043
        var_2 = "create"
        var_3 = transfers_.Movement(
            movement_id={"create": 461},
            sku=-853.83,
            movement_type=var_0,
            quantity=var_1,
            warehouse=var_1,
            date=524.88,
            reason=var_2,
        )
        var_4 = dict
        var_5 = var_3.__eq__(other=var_4)
        var_6 = var_3.__eq__(other=var_1)
        var_7 = transfers_.Store(
            categories=var_5, batches=var_6, suppliers=var_3
        )
        with self.assertRaises(ValueError):
            transfers_.transfer_stock(
                store=var_7,
                sku=None,
                quantity=var_4,
                from_warehouse=1650.38,
                to_warehouse=var_0,
                action=b"\x9a%K[|\x82?n\xc7&\xee\x99\x99\xe1/\xf8W.",
                transfer_id=var_5,
            )

    def test_24(self):
        var_0 = "=E{%qg;C)B]P/%\n6"
        var_1 = "[D fE,{w`$yVVd.DF"
        var_2 = transfers_.Transfer(
            transfer_id=var_0,
            sku=var_1,
            quantity=b"\xd5\x96\x1a\x8e2\x92\xac\xaa\x01\xef\xee",
            from_warehouse=var_0,
            to_warehouse=var_1,
        )
        var_3 = var_2.__eq__(other=1392.25)
        var_4 = transfers_.Store(
            products=True,
            categories=None,
            warehouses=set(),
            purchase_orders=var_3,
            users=False,
        )
        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=var_4,
                sku=b"'bt",
                quantity=var_2,
                from_warehouse=set(),
                to_warehouse="K7N\\HmAY5(",
            )

    # Random input from Pynguin raises ValueError
    def test_25(self):
        var_0 = dict
        with self.assertRaises(ValueError):
            transfers_.transfer_stock(
                store=False,
                sku=var_0,
                quantity=var_0,
                from_warehouse=var_0,
                to_warehouse=var_0,
                action=var_0,
                transfer_id=var_0,
            )

    def test_26(self):
        var_0 = object
        with self.assertRaises(TypeError):
            transfers_.transfer_stock(
                store=None,
                sku=var_0,
                quantity=("\x0bEZI$\nsD+3!`hy",),
                from_warehouse=var_0,
                to_warehouse=(),
                action=[1156.22, 157.5, -487.28],
            )

    # Random input from Pynguin raises KeyError
    def test_27(self):
        var_0 = "QqH"
        var_1 = transfers_.Movement(
            movement_id=var_0,
            sku=var_0,
            movement_type=var_0,
            quantity=var_0,
            warehouse=var_0,
            date=var_0,
        )
        var_2 = repr
        var_3 = var_1.__eq__(other=var_2)
        var_4 = 3
        var_5 = transfers_.Batch(
            batch_id=var_3,
            sku=var_0,
            warehouse=[],
            quantity=var_4,
            received_date=var_0,
            cost=var_4,
        )
        var_6 = var_5.__eq__(other=var_2)
        var_7 = transfers_.Store(
            products={},
            movements=complex(1976.54, 273.0),
            transfers=var_3,
            reservations={-283, 2917, False},
            product_suppliers=var_6,
        )
        with self.assertRaises(KeyError):
            transfers_.transfer_stock(
                store=var_7,
                sku=False,
                quantity=var_2,
                from_warehouse=var_6,
                to_warehouse=None,
                transfer_id=False,
            )

    # Random input from Pynguin raises AttributeError
    def test_28(self):
        def var_0(*args, **kwargs):
            return "}M5yY[,.1b4j;"

        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=b"p\xad\x18\xfc*\xa3\x1e\xce\x86\xcfDC\x02cd2",
                sku=var_0,
                quantity=var_0,
                from_warehouse=var_0,
                to_warehouse=var_0,
            )

    def test_29(self):
        var_0 = -1313
        var_1 = transfers_.Transfer(
            transfer_id=complex(1890.6037168, -1947.0558125),
            sku=None,
            quantity=var_0,
            from_warehouse=var_0,
            to_warehouse=var_0,
        )
        var_2 = var_1.__eq__(other=var_0)
        var_3 = transfers_.Store(
            batches=set(),
            suppliers=var_2,
            users={"create": 1761, "create": 665, "create": 206.63},
        )

        def var_4(*args, **kwargs):
            return "@p'];<r*$C&vknJ8"

        with self.assertRaises(ValueError):
            transfers_.transfer_stock(
                store=var_3,
                sku=var_4,
                quantity=var_4,
                from_warehouse=var_4,
                to_warehouse=var_3,
                action="~Eu\n2742tFe= @`bAw",
                user=var_4,
                date=593,
            )


if __name__ == "__main__":
    unittest.main()
