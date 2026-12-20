"""M6 check_expiry - black-box: random testing with Pynguin (Lab 9).

Pynguin: --algorithm RANDOM --assertion_generation NONE --seed 0
--maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Branch coverage 26%: random inputs
are not a real Store, so each test expects an error or checks a value.

Tools: Pynguin, unittest, coverage.py.
"""

import sys
import unittest

import stock_control.movements.batches

batches_ = sys.modules["stock_control.movements.batches"]


class TestCheckExpiryPynguinRandom(unittest.TestCase):

    # Random input from Pynguin raises ValueError
    def test_0(self):
        with self.assertRaises(ValueError):
            batches_.check_expiry(
                store={"'{:iDc~9": True, '>q)ZU%x7)1b}P{\\=0;"': True},
                today={"VbaE$!dC)B{f)G(q:": True},
                days=(),
            )

    # Random input from Pynguin raises ValueError
    def test_1(self):
        with self.assertRaises(ValueError):
            batches_.check_expiry(
                store='z%ur].R-zV"[?`Ja',
                today=("LlGS7ci",),
                days=(-2106, -1661.99, 0),
            )

    # Random input from Pynguin raises ValueError
    def test_2(self):
        var_0 = batches_.Store(
            categories=1790, movements=set(), suppliers=2577.64
        )
        with self.assertRaises(ValueError):
            batches_.check_expiry(store=var_0, today=var_0, days=var_0)

    # Random input from Pynguin raises ValueError
    def test_3(self):
        var_0 = bool
        with self.assertRaises(ValueError):
            batches_.check_expiry(store=None, today=var_0, days=var_0)

    # Random input from Pynguin raises ValueError
    def test_4(self):
        def var_0(*args, **kwargs):
            return [772.51, "-\x0clToJe8"]

        var_1 = batches_.Store(
            transfers=2,
            product_suppliers=(),
            purchase_orders=None,
            audit_log=var_0,
        )
        with self.assertRaises(ValueError):
            batches_.check_expiry(
                store=var_1, today={}, days={'jd/!i+P>^S%"]F"">': ""}
            )

    # Random input from Pynguin raises ValueError
    def test_5(self):
        var_0 = dict
        with self.assertRaises(ValueError):
            batches_.check_expiry(store=var_0, today=var_0, days=var_0)

    def test_6(self):
        with self.assertRaises(ValueError):
            batches_.check_expiry(store="eiS+SadR8", today=None, days=False)

    # Random input from Pynguin raises ValueError
    def test_7(self):
        with self.assertRaises(ValueError):
            batches_.check_expiry(
                store=1877.21,
                today=b"N(`\xe5%\xf2 \xcd9P\x82><\xc1/J_k\xa9",
                days=None,
            )

    def test_8(self):
        var_0 = tuple
        var_1 = -1798
        var_2 = '"@7UCi\t"6<'
        var_3 = batches_.Movement(
            movement_id=var_0,
            sku="P \x0czBUL+=hkf`fMP.",
            movement_type=var_0,
            quantity=var_1,
            warehouse=var_2,
            date=var_2,
            reason=var_0,
        )
        var_4 = var_3.__eq__(other=var_3)
        var_5 = batches_.Store(
            transfers={"(:jS{\nYb]"},
            suppliers=True,
            product_suppliers=var_4,
            audit_log=(),
        )
        with self.assertRaises(ValueError):
            batches_.check_expiry(store=var_5, today=var_0, days=var_2)

    # Random input from Pynguin raises ValueError
    def test_9(self):
        def var_0(*args, **kwargs):
            return 2

        with self.assertRaises(ValueError):
            batches_.check_expiry(store=set(), today=var_0, days=var_0)

    # Random input from Pynguin raises ValueError
    def test_10(self):
        var_0 = str
        var_1 = ""
        var_2 = " +J"
        var_3 = batches_.Movement(
            movement_id=var_0,
            sku=-2271.77,
            movement_type=var_0,
            quantity=var_0,
            warehouse=var_1,
            date=var_2,
            reason=var_1,
        )
        var_4 = var_3.__eq__(other=var_2)
        var_5 = batches_.Store(
            categories={-1, "w]~ CD"}, transfers=var_0, purchase_orders=var_4
        )
        with self.assertRaises(ValueError):
            batches_.check_expiry(store=var_5, today=var_0, days=[])

    def test_11(self):
        def var_0(*args, **kwargs):
            return []

        with self.assertRaises(ValueError):
            batches_.check_expiry(store="2!=73u51s@F", today=var_0, days=var_0)

    def test_12(self):
        var_0 = "G'_iM \t*DuMINY$D"
        var_1 = "L-`w\\!\x0ctk*)9\x0c$"
        var_2 = batches_.Movement(
            movement_id=var_0,
            sku=complex(-4118.5, -969.277),
            movement_type=var_0,
            quantity=var_0,
            warehouse=var_0,
            date=var_1,
            user=var_0,
        )
        var_4 = float
        var_6 = var_2.__eq__(other=var_4)
        var_7 = batches_.Store(
            products=var_6,
            movements=-1685.96,
            purchase_orders={"tE%^0bYEOtT6,\x0b5", 215.92, "`K3t5"},
        )
        with self.assertRaises(ValueError):
            batches_.check_expiry(store=var_7, today=var_4, days=[True])

    # Random input from Pynguin raises ValueError
    def test_13(self):
        var_0 = 'N]oQ"olO6\x0bH\r^%'
        var_1 = hash
        var_2 = "057hvU"
        var_3 = 'S?>A^H"^okL*J|UO'
        var_4 = batches_.Movement(
            movement_id=b"W\tU\xde\x9f",
            sku=var_0,
            movement_type=var_1,
            quantity=var_1,
            warehouse=None,
            date=var_2,
            user=var_3,
        )
        var_5 = var_4.__eq__(other=var_1)

        def var_6(*args, **kwargs):
            return False

        var_7 = var_4.__eq__(other=var_1)
        var_8 = var_4.__eq__(other=var_1)
        var_9 = batches_.Store(
            batches=var_1,
            movements=var_6,
            suppliers=var_7,
            product_suppliers=var_8,
            users=True,
        )
        with self.assertRaises(ValueError):
            batches_.check_expiry(store=var_9, today=var_6, days=var_5)

    # Random input from Pynguin raises ValueError
    def test_14(self):
        with self.assertRaises(ValueError):
            batches_.check_expiry(
                store=b"\xffR,K=\xa0o\xac\xb2I\x08\x05\xd5\x02\xa3",
                today=None,
                days="_%hx/7N",
            )

    # Random input from Pynguin raises ValueError
    def test_15(self):
        var_0 = batches_.Store(
            products=-3014.26,
            warehouses=complex(-3929.71, -1555.097),
            movements=False,
            transfers=None,
        )

        def var_1(*args, **kwargs):
            return "\tOV]zQI"

        with self.assertRaises(ValueError):
            batches_.check_expiry(
                store=var_0, today=var_1, days=complex(-235.0, -4039.7)
            )

    def test_16(self):
        var_4 = batches_.Store()

        def var_5(*args, **kwargs):
            return [True, 3, -1750]

        with self.assertRaises(ValueError):
            batches_.check_expiry(
                store=var_4,
                today=var_5,
                days=(-761.17, "KH$0v,9YeLT\x0b", "5+J"),
            )

    # Random input from Pynguin raises ValueError
    def test_17(self):
        var_0 = object
        with self.assertRaises(ValueError):
            batches_.check_expiry(store=[], today=var_0, days=var_0)

    # Random input from Pynguin raises ValueError
    def test_18(self):
        def var_0(*args, **kwargs):
            return []

        with self.assertRaises(ValueError):
            batches_.check_expiry(store=True, today=var_0, days=var_0)

    def test_19(self):
        var_0 = "@>~z]{o"
        var_1 = str
        var_2 = batches_.Movement(
            movement_id=var_0,
            sku=var_0,
            movement_type=var_0,
            quantity=var_0,
            warehouse=var_0,
            date=set(),
            reason=var_1,
        )
        var_3 = var_2.__eq__(other=var_0)
        var_4 = var_2.__eq__(other="c$g:o)")
        var_5 = batches_.Store(
            warehouses=b"\xf9\xf3.2\xde\x96\x04Y\x89\xa8z\xad \xc1",
            batches=var_3,
            movements=";U%\r,RqXq",
            users=var_4,
        )
        with self.assertRaises(ValueError):
            batches_.check_expiry(store=var_5, today=-2842.44, days=var_2)

    # Random input from Pynguin raises ValueError
    def test_20(self):
        var_0 = batches_.Store(
            transfers=-820.27,
            users="",
            audit_log=complex(-639.094083, -2921.959),
        )
        with self.assertRaises(ValueError):
            batches_.check_expiry(store=var_0, today=var_0, days=-2913)

    def test_21(self):
        with self.assertRaises(ValueError):
            batches_.check_expiry(store=[1123.75], today=None, days=None)

    def test_22(self):
        def var_0(*args, **kwargs):
            return 1

        with self.assertRaises(ValueError):
            batches_.check_expiry(store={}, today=1913.65, days=var_0)

    def test_23(self):
        var_2 = -792
        with self.assertRaises(ValueError):
            batches_.check_expiry(store=-694.28, today=var_2, days=1918.53)

    def test_24(self):
        var_0 = "w:E"
        var_1 = 'JqDT8scl:W=g"EU_j!w'
        var_2 = batches_.Movement(
            movement_id=[],
            sku=var_0,
            movement_type=var_0,
            quantity=var_0,
            warehouse=var_0,
            date=[-2528, -540.66],
            user=var_1,
        )
        var_3 = var_2.__eq__(other=var_0)
        var_4 = var_2.__eq__(other=var_1)
        var_5 = batches_.Store(products=var_3, movements=var_4)
        var_6 = var_5.__eq__(other=var_2)
        var_8 = var_5.__eq__(other=var_6)
        with self.assertRaises(ValueError):
            batches_.check_expiry(
                store=var_5,
                today={"kYua|&x{d6M\tbOX![": "j=f", "Aa,": -1232},
                days=var_8,
            )

    # Random input from Pynguin raises ValueError
    def test_25(self):
        def var_3(*args, **kwargs):
            return []

        with self.assertRaises(ValueError):
            batches_.check_expiry(
                store=var_3, today={2991, "U", True}, days=var_3
            )

    def test_26(self):
        with self.assertRaises(ValueError):
            batches_.check_expiry(
                store="w1\rKh5$r|U\\;y",
                today=False,
                days=b"}_\xd4K\x0e\xfeC\xb2\x1b",
            )

    def test_27(self):
        with self.assertRaises(ValueError):
            batches_.check_expiry(
                store=3,
                today=b"\x82L\xbc\x15\xe6\xf7\x1a",
                days=["m!Bv'-_u9", -1019.04],
            )

    # Random input from Pynguin raises ValueError
    def test_28(self):
        with self.assertRaises(ValueError):
            batches_.check_expiry(
                store=1259.0,
                today=b"\x11\xc3\x1c\xded;",
                days=(-128, "e':", "T\x0cj//nH"),
            )

    # Random input from Pynguin raises ValueError
    def test_29(self):
        with self.assertRaises(ValueError):
            batches_.check_expiry(
                store={-2491.32, -2021, True},
                today=b"\xcc \t\xab\x18p\xef\xb5G\xfc\xc3UAq\x04",
                days={
                    "p2O=-'DP:2(f": True,
                    "[": False,
                    "a\rs\\TE?>`=A28Wz=Mr": "0l,^6",
                },
            )


if __name__ == "__main__":
    unittest.main()
