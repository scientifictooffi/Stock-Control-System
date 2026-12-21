"""P7 _round_up_to_penny - white-box: concolic testing (Lecture 11, research).

Tools: unittest, coverage.py; iterations in docs/research.
"""
import unittest

from stock_control.products.pricing import _round_up_to_penny


class TestRoundUpToPennyConcolic(unittest.TestCase):

    def test_iteration_0_seed_fraction_of_a_penny(self):
        self.assertEqual(7.53, _round_up_to_penny(7.5225))

    def test_iteration_1_negate_value_has_fraction(self):
        self.assertEqual(5.0, _round_up_to_penny(5.0))

    def test_iteration_2_negate_no_float_noise(self):
        self.assertEqual(7.0, _round_up_to_penny(7.000000000000001))


if __name__ == "__main__":
    unittest.main()
