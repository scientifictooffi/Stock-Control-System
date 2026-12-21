"""P9 convert_quantity - black-box: random testing with Pynguin
(Lab 9, pynguin 0.48, --algorithm RANDOM --seed 0).

Tools: Pynguin 0.48, unittest, coverage.py.
"""
import unittest

from stock_control.products import units


class UnitsPynguinTest(unittest.TestCase):

    # test_3
    def test_pynguin_3_convert_quantity_bad_store(self):
        with self.assertRaises(AttributeError):
            units.convert_quantity(
                store='[wj*_1W aG 5',
                sku=set(),
                quantity=(),
                from_unit=b'\xb2U(=9\xa3r',
                to_unit=(231.36,),
            )

    # test_7
    def test_pynguin_7_convert_quantity_bad_store(self):
        with self.assertRaises(AttributeError):
            units.convert_quantity(
                store={},
                sku=False,
                quantity=b'\\\x8b\xd3&\x1a\xfd',
                from_unit={-2759.13, 'value-'},
                to_unit=set(),
            )

    # test_13
    def test_pynguin_13_convert_quantity_bad_store(self):
        with self.assertRaises(AttributeError):
            units.convert_quantity(
                store=b'\x8b\xc3gG\xa1\xfb\x05\x1e',
                sku=True,
                quantity=[],
                from_unit=-771,
                to_unit=True,
            )

    # test_14
    def test_pynguin_14_convert_quantity_bad_store(self):
        with self.assertRaises(AttributeError):
            units.convert_quantity(
                store=[True, 'missin'],
                sku=-1067,
                quantity={},
                from_unit=False,
                to_unit=b'\x01\\\n\x1d\x9e\x00',
            )

    # test_15
    def test_pynguin_15_convert_quantity_bad_store(self):
        with self.assertRaises(AttributeError):
            units.convert_quantity(
                store=complex(391.965182, -2138.995),
                sku={' alrea': 0},
                quantity=complex(1051.3811, -2433.0298),
                from_unit=[],
                to_unit='W!w{Yr',
            )

    # test_20
    def test_pynguin_20_convert_quantity_bad_store(self):
        with self.assertRaises(AttributeError):
            units.convert_quantity(
                store=set(),
                sku=complex(-3336.58598, 1793.42798),
                quantity=[],
                from_unit=2917.74,
                to_unit=(-1972, 1363, False),
            )

    # test_22
    def test_pynguin_22_convert_quantity_bad_store(self):
        with self.assertRaises(AttributeError):
            units.convert_quantity(
                store='suppli',
                sku=-2531.19,
                quantity=['NKX4*Q'],
                from_unit={'Name o': ',V'},
                to_unit={-1, -613.92, True},
            )
