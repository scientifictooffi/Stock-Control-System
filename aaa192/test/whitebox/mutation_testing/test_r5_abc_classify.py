"""R5 abc_classify - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30, changed from pytest to unittest.
"""
import unittest

import stock_control.reporting.analysis as analysis_
from aaa192.test.r5_fixtures import classes, tools_store
from stock_control.reporting.analysis import abc_classify


class TestAbcClassifyMutationTesting(unittest.TestCase):

    def test_8(self):
        def var_0(*args, **kwargs):
            return False

        with self.assertRaises(ValueError):
            analysis_.abc_classify(store=True, yearly_sales=var_0,
                                   a_limit=(210.16, False, ""))

    def test_27(self):
        def var_0(*args, **kwargs):
            return -3641

        with self.assertRaises(ValueError):
            analysis_.abc_classify(store={1048.23, -1097, True},
                                   yearly_sales=var_0, a_limit=var_0)

    def test_m1(self):
        sales = {"DRL-0001": 4, "SAW-0001": 28}
        self.assertEqual("B", classes(tools_store(), sales,
                                      a_limit=50)[1][1])

    def test_m2(self):
        self.assertEqual(4, len(abc_classify(tools_store(), {},
                                             a_limit=85, b_limit=15)))

    def test_m3(self):
        self.assertEqual("C", classes(tools_store(),
                                      {"DRL-0001": 0})[0][1])


if __name__ == "__main__":
    unittest.main()
