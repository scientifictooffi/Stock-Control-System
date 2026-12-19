"""R6 turnover_ratio - black-box: random testing with Pynguin.

Pynguin: --algorithm RANDOM --seed 0 --maximum_iterations 30.
Each test: random dates -> ValueError.

Tools: Pynguin, unittest, coverage.py.
"""
import unittest

import stock_control.reporting.analysis as analysis_


class TestTurnoverRatioPynguin(unittest.TestCase):

    # Random: expected ValueError
    def test_5(self):
        with self.assertRaises(ValueError):
            analysis_.turnover_ratio(
                store=True,
                sku="[wj*_1W aG 5",
                start_date=complex(1826.3528, -553.96369),
                end_date=(),
            )

    # Random: expected ValueError
    def test_6(self):
        var_0 = bool
        with self.assertRaises(ValueError):
            analysis_.turnover_ratio(
                store=[-314.0, 3, -1191.99], sku=None, start_date=var_0,
                end_date=var_0)

    # Random: expected ValueError
    def test_9(self):
        var_0 = repr
        with self.assertRaises(ValueError):
            analysis_.turnover_ratio(
                store=None, sku=(-1770.42, "jyGH", False), start_date=True,
                end_date=var_0)

    # Random: expected ValueError
    def test_13(self):
        var_0 = object
        with self.assertRaises(ValueError):
            analysis_.turnover_ratio(
                store=var_0, sku=(False, 8.5), start_date=var_0,
                end_date=var_0)

    # Random: expected ValueError
    def test_19(self):
        with self.assertRaises(ValueError):
            analysis_.turnover_ratio(store=365, sku=[], start_date=-79,
                                     end_date=None)

    # Random: expected ValueError
    def test_27(self):
        with self.assertRaises(ValueError):
            analysis_.turnover_ratio(store=set(), sku="categories",
                                     start_date=[], end_date="categories")


if __name__ == "__main__":
    unittest.main()
