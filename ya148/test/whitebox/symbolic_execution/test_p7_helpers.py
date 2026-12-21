"""P7 _round_up_to_penny - white-box: symbolic execution
(Lecture 11, research).

Tools: unittest, coverage.py; tree and path conditions in docs/research.
"""
import unittest

from stock_control.products.pricing import _round_up_to_penny


class TestRoundUpToPennySymbolic(unittest.TestCase):

    # The helper has no if or loop, so there is one leaf with the path
    # condition "true". The three tests are one value from each class of
    # V * 100: not whole, whole and float noise just above a whole number.

    def test_leaf_1_fraction_of_a_penny_goes_up(self):
        # PC: true, V * 100 = 752.25 so ceil gives 753
        self.assertEqual(7.53, _round_up_to_penny(7.5225))

    def test_leaf_1_exact_penny_stays(self):
        # PC: true, V * 100 = 500.0 so ceil gives 500
        self.assertEqual(5.0, _round_up_to_penny(5.0))

    def test_leaf_1_float_noise_is_cleared(self):
        # PC: true, V * 100 = 700.0000000000001, round(.., 6) gives 700.0
        self.assertEqual(7.0, _round_up_to_penny(7.000000000000001))


if __name__ == "__main__":
    unittest.main()
