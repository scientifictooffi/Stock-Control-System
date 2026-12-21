"""P6 set_stock_levels - black-box: random testing with Pynguin
(Lab 9, pynguin 0.48, --algorithm RANDOM --seed 0).

Tools: Pynguin 0.48, unittest, coverage.py.
"""
import unittest

from stock_control.products import levels


class LevelsPynguinTest(unittest.TestCase):

    # test_0
    def test_pynguin_0_set_stock_levels_bad_store(self):
        with self.assertRaises(AttributeError):
            levels.set_stock_levels(
                store='Dc~9',
                sku={-880.16, -1069.71},
                min_level=None,
                max_level=b'\xb5\xd3\xc8\xab\xa0\x00',
                reorder_level={'R7 (Me': 'E$'},
                user=-695.16,
            )

    # test_2
    def test_pynguin_2_set_stock_levels_bad_store(self):
        with self.assertRaises(AttributeError):
            levels.set_stock_levels(
                store=89.0,
                sku='pxJ~Y+l`]q\x0b7',
                min_level=complex(-2483.45439, -1005.1657412),
                max_level=None,
                reorder_level='[wj*_1W aG 5',
            )

    # test_3
    def test_pynguin_3_set_stock_levels_bad_store(self):
        with self.assertRaises(AttributeError):
            levels.set_stock_levels(
                store=True,
                sku=None,
                min_level={-188, False, 505},
                max_level=b'\xfc\x03f\xf3\xad',
                reorder_level=None,
            )

    # test_13
    def test_pynguin_13_set_stock_levels_bad_store(self):
        with self.assertRaises(AttributeError):
            levels.set_stock_levels(
                store=3,
                sku='W!w{Yr',
                min_level=None,
                max_level={' is no': ':aE', 'total': 1051.38},
                reorder_level={},
            )

    # test_17
    def test_pynguin_17_set_stock_levels_bad_store(self):
        with self.assertRaises(AttributeError):
            levels.set_stock_levels(
                store='Gu',
                sku={'sale date': 'd<=W{j'},
                min_level=set(),
                max_level=[],
                reorder_level=[],
            )

    # test_18
    def test_pynguin_18_set_stock_levels_bad_store(self):
        with self.assertRaises(AttributeError):
            levels.set_stock_levels(
                store=263.39,
                sku=-3463.15,
                min_level={'rating': True, 'search': False, 'admin': -1874},
                max_level=(),
                reorder_level=complex(2175.1326357, 3316.4182969),
                user=3351.94,
            )

    # test_24
    def test_pynguin_24_set_stock_levels_bad_store(self):
        with self.assertRaises(AttributeError):
            levels.set_stock_levels(
                store=b'>xa9\xeae',
                sku=' canno',
                min_level=(),
                max_level=b'$\xb6',
                reorder_level=[-639.07, 'link,.'],
            )
