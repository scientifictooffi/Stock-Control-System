"""R7 slow_moving_report - black-box: random testing with Pynguin.

Pynguin: --algorithm RANDOM --seed 0 --maximum_iterations 30.
"""
import unittest

import stock_control.reporting.reports as reports_


class TestSlowMovingPynguin(unittest.TestCase):

    def test_0(self):
        with self.assertRaises(ValueError):
            reports_.slow_moving_report(store=complex(103.6459, -2840.78),
                                        today=2)

    def test_6(self):
        with self.assertRaises(ValueError):
            reports_.slow_moving_report(store=1000.0, today=False,
                                        slow_threshold=-107)


if __name__ == "__main__":
    unittest.main()
