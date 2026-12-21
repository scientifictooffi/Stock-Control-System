"""P4 search_products - black-box: random testing with Pynguin
(Lab 9, pynguin 0.48, --algorithm RANDOM --seed 0).

Tools: Pynguin 0.48, unittest, coverage.py.
"""
import unittest

from stock_control.products import search


class SearchPynguinTest(unittest.TestCase):

    # test_0
    def test_pynguin_0_search_products_bad_value(self):
        with self.assertRaises(ValueError):
            search.search_products(
                store='Dc~9',
                name=b'\x9c\xa3\xe94\xf7\x8dzq\xdd\x85B',
                min_price=None,
                max_price=False,
                availability=3,
            )

    # test_1
    def test_pynguin_1_search_products_bad_value(self):
        with self.assertRaises(ValueError):
            search.search_products(
                store=8.5,
                availability=b'\xaed\xd6\xb4\x86F',
            )

    # test_2
    def test_pynguin_2_search_products_bad_type(self):
        def var_0(*args, **kwargs):
            return 'manage'
        with self.assertRaises(TypeError):
            search.search_products(
                store=complex(735.9, 3703.0),
                min_price=var_0,
                max_price=var_0,
                availability=var_0,
            )

    # test_3
    def test_pynguin_3_search_products_bad_store(self):
        var_0 = complex
        with self.assertRaises(AttributeError):
            search.search_products(
                store=var_0,
            )

    # test_4
    def test_pynguin_4_search_products_bad_store(self):
        with self.assertRaises(AttributeError):
            search.search_products(
                store=('@a0/o`', 1000.0, -314.0),
                category='^[A-Z]',
                availability={'A': 'E0r1|\n', 'S1': 'cYO=a', 'Main': False},
            )

    # test_5
    def test_pynguin_5_search_products_bad_value(self):
        def var_0(*args, **kwargs):
            return -1192
        with self.assertRaises(ValueError):
            search.search_products(
                store=False,
                name={'', ' is on'},
                availability=var_0,
            )

    # test_6
    def test_pynguin_6_search_products_bad_value(self):
        def var_0(*args, **kwargs):
            return []
        with self.assertRaises(ValueError):
            search.search_products(
                store=complex(-1389.9, -1420.7),
                name=var_0,
            )
