"""R7 slow_moving_report - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30.
"""
import unittest

import stock_control.reporting.reports as reports_
from aaa192.test.r7_fixtures import TODAY, one_sale, statuses


class TestSlowMovingMutationTesting(unittest.TestCase):

    def test_3(self):
        var_0 = list
        self.assertEqual(reports_.GROUP_OPTIONS, ("product", "warehouse"))
        with self.assertRaises(ValueError):
            reports_.slow_moving_report(store=True, today=(),
                                        slow_threshold=var_0)

    def test_16(self):
        var_0 = object
        self.assertEqual(reports_.GROUP_OPTIONS, ("product", "warehouse"))
        with self.assertRaises(ValueError):
            reports_.slow_moving_report(store=var_0, today=var_0,
                                        slow_threshold=-476)

    def test_m1(self):
        self.assertEqual("not moving",
                         statuses(one_sale(1, "2026-09-12"))[0][1])

    def test_m2(self):
        self.assertEqual("slow", statuses(one_sale(1, TODAY))[0][1])

    def test_m3(self):
        self.assertEqual("active", statuses(one_sale(5, TODAY))[0][1])


if __name__ == "__main__":
    unittest.main()
