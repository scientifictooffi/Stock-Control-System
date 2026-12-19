"""M4 transfer_stock - black-box: random testing with Pynguin (Lab 9).

Pynguin: --algorithm RANDOM --assertion_generation NONE --seed 0
--maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Branch coverage 17%: random inputs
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

    # Random input from Pynguin raises ValueError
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

    # Random input from Pynguin raises AttributeError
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

    # Random input from Pynguin raises TypeError
    def test_5(self):
        def var_0(*args, **kwargs):
            return "Gkj@WL#M&#4,b]"

        var_1 = 'G8"xC\x0bQN'
        var_2 = 0
        var_3 = transfers_.Transfer(
            transfer_id=None,
            sku=var_1,
            quantity=var_2,
            from_warehouse=var_1,
            to_warehouse=var_1,
        )
        var_4 = var_3.__eq__(other=-481)
        var_5 = transfers_.Store(
            categories=set(), batches=var_0, movements=var_4
        )
        with self.assertRaises(TypeError):
            transfers_.transfer_stock(
                store=var_5,
                sku=b"\x9d\xa1\xefV\xa6\x1f\xf8\xae\xb6\x9fK\xc9\xd9 \xf5",
                quantity=b"\t\xc8dq_\xc10",
                from_warehouse=var_5,
                to_warehouse=var_0,
                action={},
                transfer_id=415.33,
                date=b"\xbb\xf4\x07\xcar",
            )

    def test_6(self):
        def var_0(*args, **kwargs):
            return []

        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=False,
                sku=var_0,
                quantity=var_0,
                from_warehouse=var_0,
                to_warehouse=2159,
                transfer_id=var_0,
                date=(),
            )

    def test_7(self):
        def var_0(*args, **kwargs):
            return "Pn\x0bRTmvWH%iJX="

        with self.assertRaises(ValueError):
            transfers_.transfer_stock(
                store=var_0,
                sku={"(:jS{\nYb]"},
                quantity=True,
                from_warehouse=var_0,
                to_warehouse=var_0,
                action=None,
                transfer_id=var_0,
                user=var_0,
                date="P \x0czBUL+=hkf`fMP.",
            )

    def test_8(self):
        var_0 = "6"

        def var_1(*args, **kwargs):
            return ":O*sWoH"

        var_2 = '91W"}U6Q"WUfaauc\r'
        var_3 = transfers_.Transfer(
            transfer_id=var_0,
            sku=var_1,
            quantity={-1, "w]~ CD"},
            from_warehouse=var_0,
            to_warehouse=var_2,
        )
        var_4 = var_3.__eq__(other=[])
        var_5 = transfers_.Store(
            warehouses={"create": -1, "create": True},
            suppliers=var_4,
            audit_log=1622.68,
        )
        with self.assertRaises(ValueError):
            transfers_.transfer_stock(
                store=var_5,
                sku=var_5,
                quantity=var_4,
                from_warehouse=var_2,
                to_warehouse=complex(13.0, 1675.943473),
                action=var_1,
                transfer_id=746.19,
            )

    def test_9(self):
        var_0 = bool
        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=var_0,
                sku=set(),
                quantity={-1321.68, -1097, True},
                from_warehouse=var_0,
                to_warehouse=var_0,
                transfer_id=var_0,
            )

    # Random input from Pynguin raises AttributeError
    def test_10(self):
        var_0 = complex
        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=None,
                sku="\r5+fQNl0#h<[$~",
                quantity=b"?\xf2\x05\xf4\xce\xe5",
                from_warehouse=var_0,
                to_warehouse=("create", -3641, -310.67),
                user=True,
                date=1129.06,
            )

    # Random input from Pynguin raises AttributeError
    def test_11(self):
        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=2267,
                sku=False,
                quantity=3250.25,
                from_warehouse=complex(387.55, 473.04448),
                to_warehouse={False, "m&l8[>k-", -1944},
                date=-543.88,
            )

    # Random input from Pynguin raises AttributeError
    def test_12(self):
        var_0 = "K08o|e\\(Y5E"

        def var_1(*args, **kwargs):
            return False

        var_2 = float
        var_3 = transfers_.Transfer(
            transfer_id=var_0,
            sku=var_0,
            quantity=var_0,
            from_warehouse=var_1,
            to_warehouse=var_2,
            status=[1, "x%Wj\nV)j"],
        )
        var_4 = var_3.__eq__(
            other=b'\x9c=\xcfu\x85(\xb5U\xe9\xa7"y\xc5\x8e\x0e'
        )
        var_5 = transfers_.Store(
            products=1551.78,
            categories=var_4,
            batches=var_0,
            purchase_orders=var_1,
            audit_log=var_1,
        )
        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=var_5,
                sku=var_5,
                quantity=complex(107.1, -1850.8219),
                from_warehouse=complex(1203.7113, 740.84578),
                to_warehouse=var_1,
            )

    # Random input from Pynguin raises ValueError
    def test_13(self):
        def var_0(*args, **kwargs):
            return 1888

        with self.assertRaises(ValueError):
            transfers_.transfer_stock(
                store=">^v<G",
                sku=[],
                quantity=var_0,
                from_warehouse=var_0,
                to_warehouse=var_0,
                action=var_0,
                transfer_id=None,
                user=var_0,
                date=[-1255.24, "9gQ+[IcTTvYM"],
            )

    # Random input from Pynguin raises KeyError
    def test_14(self):
        var_0 = "'_iM \t*DuM"
        var_1 = "M"
        var_2 = "5Z<dy#!)?OYxnt"
        var_3 = transfers_.Movement(
            movement_id=var_0,
            sku=["d`\x0c?`q/?:$ey_~;l", -2973.78, 963],
            movement_type=-2137.65,
            quantity=b"\xeb\xe2+\x06\xd3\xa4\xd9*\xe0\xfe\x84h\x9b\xa95p\xb5",
            warehouse=var_0,
            date=var_1,
            user=var_2,
        )
        var_4 = var_3.__eq__(other=var_1)
        var_5 = transfers_.Store(
            warehouses=(), suppliers=var_4, product_suppliers=677.18
        )
        var_6 = list
        with self.assertRaises(KeyError):
            transfers_.transfer_stock(
                store=var_5,
                sku=var_6,
                quantity=var_6,
                from_warehouse={-1579, -550.51},
                to_warehouse=None,
                user={"create": True, "create": 1353},
            )

    # Random input from Pynguin raises AttributeError
    def test_15(self):
        var_0 = hash
        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=(-1773.62,),
                sku=None,
                quantity={"create": 149, "create": "3t51M'0ge::"},
                from_warehouse=set(),
                to_warehouse=var_0,
                date=var_0,
            )

    def test_16(self):
        var_0 = bytes
        with self.assertRaises(ValueError):
            transfers_.transfer_stock(
                store="$VY",
                sku=var_0,
                quantity=var_0,
                from_warehouse=var_0,
                to_warehouse=var_0,
                action=var_0,
                transfer_id=var_0,
            )

    def test_17(self):
        var_0 = repr
        var_1 = "Ht.xb5jE=-+!8&ZT"
        var_2 = transfers_.Transfer(
            transfer_id=var_0,
            sku=var_0,
            quantity=var_0,
            from_warehouse=var_0,
            to_warehouse=var_0,
            status=var_1,
        )
        var_3 = var_2.__eq__(other=var_0)
        var_4 = transfers_.Store(
            product_suppliers=b"\xf3v\xb5\x8a5\xe4^\xb4\x0b\x05g5\x16",
            purchase_orders=var_3,
            users=var_0,
        )
        with self.assertRaises(KeyError):
            transfers_.transfer_stock(
                store=var_4,
                sku=b"\x9d\xcd\xa30\xbe\xd3\x8a\x8a\x0fV\x83\x8d",
                quantity=var_0,
                from_warehouse=var_2,
                to_warehouse=b"\x85\x13\xdc\xff",
                date=complex(2007.7580931, -490.41806),
            )

    def test_18(self):
        def var_0(*args, **kwargs):
            return [1, -3014]

        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=var_0,
                sku=var_0,
                quantity=var_0,
                from_warehouse=(),
                to_warehouse=[],
                user=var_0,
            )

    def test_19(self):
        def var_0(*args, **kwargs):
            return "vV{\x0c\r[h/=$B1/i"

        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store={"create": ""},
                sku={},
                quantity="\"dgb'1a1\tv\tOV]zQ",
                from_warehouse=936.57,
                to_warehouse=var_0,
                user=complex(-750.083, -1447.5582),
            )

    # Random input from Pynguin raises AttributeError
    def test_20(self):
        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=-1176,
                sku={"create": 1, "create": "create"},
                quantity=True,
                from_warehouse=331.67,
                to_warehouse=b"\xb3\x06\xc4,",
            )

    # Random input from Pynguin raises AttributeError
    def test_21(self):
        var_0 = set
        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=True,
                sku=var_0,
                quantity=b"\xe5\x1b\x83B\x8f\xb6",
                from_warehouse=var_0,
                to_warehouse=var_0,
                transfer_id=complex(3798.1166941, -907.408745),
                date=var_0,
            )

    def test_22(self):
        def var_0(*args, **kwargs):
            return 1

        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store="i*g?q.lb,YAywrP^1",
                sku="create",
                quantity=var_0,
                from_warehouse=var_0,
                to_warehouse=var_0,
            )

    # Random input from Pynguin raises AttributeError
    def test_23(self):
        def var_0(*args, **kwargs):
            return "(3%#e5+"

        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=set(),
                sku=(),
                quantity=False,
                from_warehouse=3182,
                to_warehouse=var_0,
                transfer_id=var_0,
                date=var_0,
            )

    # Random input from Pynguin raises KeyError
    def test_24(self):
        var_0 = str
        var_1 = "RE]\t``N6e7Gk\ry;"
        var_2 = transfers_.Movement(
            movement_id=var_0,
            sku=var_1,
            movement_type=var_1,
            quantity=var_1,
            warehouse=b"\xda",
            date=b"\x05\n\xc9\x18\xd2\xee\xbaO",
        )
        var_3 = var_2.__eq__(other={})
        var_4 = 1555
        var_5 = "t@>~z]{ocI!yJ'"
        var_6 = transfers_.Transfer(
            transfer_id=var_1,
            sku=var_0,
            quantity=var_4,
            from_warehouse=var_5,
            to_warehouse=var_5,
        )
        var_7 = var_6.__eq__(other=None)
        var_8 = transfers_.Store(
            warehouses=var_3,
            transfers=var_0,
            reservations=var_0,
            product_suppliers=var_7,
            purchase_orders=var_7,
            audit_log=var_0,
        )
        with self.assertRaises(KeyError):
            transfers_.transfer_stock(
                store=var_8,
                sku=var_5,
                quantity=var_0,
                from_warehouse=";U%\r,RqXq",
                to_warehouse=var_1,
            )

    def test_25(self):
        var_0 = list
        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=var_0,
                sku=set(),
                quantity=2017,
                from_warehouse=None,
                to_warehouse=var_0,
                user=complex(-2246.46, -2495.6),
            )

    def test_26(self):
        var_0 = ".}"
        var_1 = "{G|+"
        var_2 = "u?x\x0cDaLi"
        var_3 = transfers_.Movement(
            movement_id=False,
            sku=var_0,
            movement_type=var_0,
            quantity=var_0,
            warehouse=var_1,
            date=var_2,
        )
        var_4 = var_3.__eq__(other={"create", True, -2311.94})
        var_5 = var_3.__eq__(other=var_3)
        var_6 = transfers_.Store(
            categories=complex(-1690.0, -2332.198),
            movements=var_4,
            reservations=var_1,
            suppliers=1589,
            purchase_orders=var_5,
            users=var_3,
        )
        var_7 = object
        with self.assertRaises(ValueError):
            transfers_.transfer_stock(
                store=var_6,
                sku=False,
                quantity=var_5,
                from_warehouse=None,
                to_warehouse=complex(-2579.55586, -439.0),
                action=var_7,
            )

    # Random input from Pynguin raises TypeError
    def test_27(self):
        var_0 = ""
        var_1 = "V{$`A84bIM?QM"
        var_2 = -946
        var_3 = "]!jP]TO|\x0b"
        var_4 = transfers_.Transfer(
            transfer_id=var_0,
            sku=var_1,
            quantity=var_2,
            from_warehouse=var_3,
            to_warehouse=var_2,
        )
        var_5 = var_4.__eq__(other=var_1)
        var_6 = ")qM8S55bL"
        var_7 = transfers_.Movement(
            movement_id=var_3,
            sku=var_2,
            movement_type=var_4,
            quantity=var_2,
            warehouse=var_5,
            date=[],
            user=None,
            reason=var_6,
        )
        var_8 = var_7.__eq__(other=var_0)
        var_9 = transfers_.Store(
            products=var_5,
            warehouses=var_8,
            movements=False,
            reservations=b"\xef|n\x14",
            product_suppliers=b"\xba\xd9l\x82!\x14\xa0\x81\xf5\x08\xba\xe1",
            audit_log=(" AJ#L210iw ", "create"),
        )
        var_10 = var_9.__eq__(other=complex(-1149.39035, 700.6))
        var_11 = transfers_.Store(products=var_10)
        var_12 = set
        with self.assertRaises(TypeError):
            transfers_.transfer_stock(
                store=var_9,
                sku=None,
                quantity=var_5,
                from_warehouse=var_12,
                to_warehouse=None,
                action=var_11,
                date=complex(-1669.7, 650.6),
            )

    # Random input from Pynguin raises AttributeError
    def test_28(self):
        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=True,
                sku={"create": 1200, "create": 1624.97, "create": 2623.82},
                quantity={},
                from_warehouse=(),
                to_warehouse=complex(722.2532, 1051.675468),
                transfer_id=(),
            )

    # Random input from Pynguin raises AttributeError
    def test_29(self):
        var_0 = bytes
        var_1 = "G"
        var_2 = 'Kn\x0b0[\nYPP>rbRy!T\\"'
        var_3 = transfers_.Movement(
            movement_id=var_0,
            sku=var_1,
            movement_type=var_2,
            quantity=var_0,
            warehouse=var_0,
            date=var_0,
        )
        var_4 = dict
        var_5 = var_3.__eq__(other=var_4)
        var_6 = transfers_.Store(products=var_5, users=var_4)
        with self.assertRaises(AttributeError):
            transfers_.transfer_stock(
                store=var_6,
                sku=1263.9,
                quantity=var_1,
                from_warehouse=[2290.67, "create"],
                to_warehouse=(False,),
            )


if __name__ == "__main__":
    unittest.main()
