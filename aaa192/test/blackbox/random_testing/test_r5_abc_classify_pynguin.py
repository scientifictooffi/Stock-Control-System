"""R5 abc_classify - black-box: random testing with Pynguin.

Pynguin: --algorithm RANDOM --seed 0 --maximum_iterations 30.
Each test: random limits -> ValueError.

Tools: Pynguin, unittest, coverage.py.
"""
import unittest

import stock_control.reporting.analysis as analysis_


class TestAbcClassifyPynguin(unittest.TestCase):

    # Random: expected ValueError
    def test_5(self):
        var_0 = set
        with self.assertRaises(ValueError):
            analysis_.abc_classify(store=True, yearly_sales=var_0,
                                   b_limit=())

    # Random: expected ValueError
    def test_7(self):
        var_0 = tuple
        with self.assertRaises(ValueError):
            analysis_.abc_classify(store=None, yearly_sales=var_0,
                                   b_limit=var_0)

    # Random: expected ValueError
    def test_14(self):
        with self.assertRaises(ValueError):
            analysis_.abc_classify(
                store=b"\t\xc8dq_\xc10", yearly_sales=b"|A",
                a_limit=(-1685,))

    # Random: expected ValueError
    def test_23(self):
        var_0 = dict
        with self.assertRaises(ValueError):
            analysis_.abc_classify(
                store="W!w{YrHy556kI0B@0h", yearly_sales=var_0,
                a_limit=var_0)


if __name__ == "__main__":
    unittest.main()
