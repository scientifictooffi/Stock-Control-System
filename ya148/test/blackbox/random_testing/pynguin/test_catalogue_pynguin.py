"""P1-P3 catalogue - black-box: random testing with Pynguin
(Lab 9, pynguin 0.48, --algorithm RANDOM --seed 0).

Tools: Pynguin 0.48, unittest, coverage.py.
"""
import unittest

from stock_control.products import catalogue


class CataloguePynguinTest(unittest.TestCase):

    # test_0
    def test_pynguin_0_update_product_bad_store(self):
        with self.assertRaises(AttributeError):
            catalogue.update_product(
                store=complex(103.6459, -2840.78),
                sku=2,
                changes={'box': True, 'purcha': 30},
            )

    # test_2
    def test_pynguin_2_update_product_bad_store(self):
        with self.assertRaises(AttributeError):
            catalogue.update_product(
                store=b'\x0b\xd1\x92\xa2\xe8\xef\x88\x9a',
                sku=None,
                changes=(),
            )

    # test_3
    def test_pynguin_3_add_product_bad_value(self):
        var_0 = catalogue.update_product
        with self.assertRaises(ValueError):
            catalogue.add_product(
                store=[],
                sku=(),
                name=False,
                category=complex(-11.9209148, 2760.3),
                price=var_0,
                quantity='G ',
            )

    # test_4
    def test_pynguin_4_update_product_bad_store(self):
        with self.assertRaises(AttributeError):
            catalogue.update_product(
                store=[],
                sku=(),
                changes=None,
            )

    # test_5
    def test_pynguin_5_add_product_bad_value(self):
        var_0 = int
        with self.assertRaises(ValueError):
            catalogue.add_product(
                store=[],
                sku=var_0,
                name=var_0,
                category=complex(1251.0, -1635.0),
                price=0.8,
            )

    # test_6
    def test_pynguin_6_add_product_bad_value(self):
        var_0 = repr
        with self.assertRaises(ValueError):
            catalogue.add_product(
                store=803.48,
                sku=True,
                name=var_0,
                category=var_0,
                price='CRdc*ZYHHf',
            )

    # test_9
    def test_pynguin_9_remove_product_bad_store(self):
        with self.assertRaises(AttributeError):
            catalogue.remove_product(
                store={'admin': False},
                sku=200,
            )
