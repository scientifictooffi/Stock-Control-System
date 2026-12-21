"""P5 manage_category - black-box: random testing with Pynguin
(Lab 9, pynguin 0.48, --algorithm RANDOM --seed 0).

Tools: Pynguin 0.48, unittest, coverage.py.
"""
import unittest

from stock_control.products import categories


class CategoriesPynguinTest(unittest.TestCase):

    # test_0
    def test_pynguin_0_manage_category_bad_value(self):
        with self.assertRaises(ValueError):
            categories.manage_category(
                store=b'\xfc\xe8\x88\xfb\xb4\xcf\x9a\xe6%',
                action=2,
                name={'box': True, 'purcha': 30},
            )

    # test_1
    def test_pynguin_1_manage_category_bad_value(self):
        with self.assertRaises(ValueError):
            categories.manage_category(
                store=-695.16,
                action=(55.0, ' is al'),
                name=b'\xe0&\xec\t\xd7',
            )

    # test_2
    def test_pynguin_2_manage_category_bad_value(self):
        with self.assertRaises(ValueError):
            categories.manage_category(
                store=-2483,
                action={},
                name=380,
            )

    # test_3
    def test_pynguin_3_manage_category_bad_value(self):
        with self.assertRaises(ValueError):
            categories.manage_category(
                store=89.0,
                action='pxJ~Y+l`]q\x0b7',
                name=complex(-863.39793, -1005.1657412),
            )

    # test_4
    def test_pynguin_4_manage_category_bad_value(self):
        with self.assertRaises(ValueError):
            categories.manage_category(
                store=-188,
                action=complex(-1615.6, 1371.0),
                name=complex(-1298.52135, -1518.0),
                new_name=True,
            )

    # test_5
    def test_pynguin_5_manage_category_bad_value(self):
        var_0 = int
        with self.assertRaises(ValueError):
            categories.manage_category(
                store=[],
                action=var_0,
                name=var_0,
            )

    # test_6
    def test_pynguin_6_manage_category_bad_value(self):
        with self.assertRaises(ValueError):
            categories.manage_category(
                store=complex(586.1023, 68.71387),
                action=False,
                name={-1358.53, True},
            )
