"""P8 import_products - black-box: random testing with Pynguin
(Lab 9, pynguin 0.48, --algorithm RANDOM --seed 0).

Tools: Pynguin 0.48, unittest, coverage.py.
"""
import unittest

from stock_control.products import importer


class ImporterPynguinTest(unittest.TestCase):

    # test_0
    def test_pynguin_0_import_products_bad_type(self):
        with self.assertRaises(TypeError):
            importer.import_products(
                store={'only a': 4924, 'transf': 'Y*cJTE;>q)'},
                file_path=0.0,
            )

    # test_4
    def test_pynguin_4_import_products_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            importer.import_products(
                store=False,
                file_path=b'Yo.\x0f\x80w\n\x98\x19\xb3',
                user=-3136,
            )

    # test_5
    def test_pynguin_5_import_products_bad_type(self):
        with self.assertRaises(TypeError):
            importer.import_products(
                store=complex(-1839.6062, -3992.4381),
                file_path=complex(3358.84749, 263.0),
            )

    # test_7
    def test_pynguin_7_import_products_bad_type(self):
        with self.assertRaises(TypeError):
            importer.import_products(
                store=b'\xfc\x03f\xf3\xad',
                file_path=None,
            )

    # test_8
    def test_pynguin_8_import_products_bad_type(self):
        with self.assertRaises(TypeError):
            importer.import_products(
                store=[False],
                file_path=0.8,
            )

    # test_10
    def test_pynguin_10_import_products_bad_type(self):
        with self.assertRaises(TypeError):
            importer.import_products(
                store=[],
                file_path=set(),
                user=set(),
            )

    # test_11
    def test_pynguin_11_import_products_bad_type(self):
        with self.assertRaises(TypeError):
            importer.import_products(
                store=None,
                file_path={'new na': 10},
            )
