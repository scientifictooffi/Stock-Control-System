"""P7 calculate_price - black-box: random testing with Pynguin
(Lab 9, pynguin 0.48, --algorithm RANDOM --seed 0).

Tools: Pynguin 0.48, unittest, coverage.py.
"""
import unittest

from stock_control.products import pricing


class PricingPynguinTest(unittest.TestCase):

    # test_0
    def test_pynguin_0_calculate_price_bad_store(self):
        with self.assertRaises(AttributeError):
            pricing.calculate_price(
                store=(-933, -2119),
                sku='7)1b}P{\\',
                quantity=916,
                order_date=complex(-969.5067987, 5438.2248964),
                offer_end='.AUb/N',
            )

    # test_4
    def test_pynguin_4_calculate_price_bad_store(self):
        with self.assertRaises(AttributeError):
            pricing.calculate_price(
                store=[False],
                sku=0.8,
                quantity=complex(586.1023, 68.71387),
                order_date=(2397.81,),
            )

    # test_7
    def test_pynguin_7_calculate_price_bad_store(self):
        with self.assertRaises(AttributeError):
            pricing.calculate_price(
                store=[],
                sku=-3132.19,
                quantity=set(),
                order_date=b'\xcf\xfcZi\t',
            )

    # test_8
    def test_pynguin_8_calculate_price_bad_store(self):
        with self.assertRaises(AttributeError):
            pricing.calculate_price(
                store=(),
                sku=[1334, 3316.92, '55'],
                quantity='tb\x0c=\x0c#',
                order_date=2632.59,
            )

    # test_11
    def test_pynguin_11_calculate_price_bad_store(self):
        with self.assertRaises(AttributeError):
            pricing.calculate_price(
                store=None,
                sku=(2113, 'file d'),
                quantity=b'\xe4\xeb\xc3)\x11j\xdcJ',
                order_date='>(P \x0cz',
            )

    # test_12
    def test_pynguin_12_calculate_price_bad_store(self):
        with self.assertRaises(AttributeError):
            pricing.calculate_price(
                store=b'\xaf\xf3\xbd',
                sku=200,
                quantity={},
                order_date=[],
            )

    # test_14
    def test_pynguin_14_calculate_price_bad_store(self):
        with self.assertRaises(AttributeError):
            pricing.calculate_price(
                store={},
                sku=None,
                quantity=False,
                order_date=set(),
                offer_end={0.95, 'method'},
            )
