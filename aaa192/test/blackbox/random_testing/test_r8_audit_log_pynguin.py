"""R8 record - black-box: random testing with Pynguin.

Pynguin: --algorithm RANDOM --seed 0 --maximum_iterations 30,
changed from pytest to unittest. Each test: random values -> ValueError.
"""
import sys
import unittest

import stock_control.reporting.audit

audit_ = sys.modules["stock_control.reporting.audit"]


class TestRecordPynguin(unittest.TestCase):

    def test_2(self):
        var_0 = float
        with self.assertRaises(ValueError):
            audit_.record(
                store=var_0, user=45.0, action=var_0, entity=1000.0,
                old_value=set())

    def test_7(self):
        var_0 = bool
        with self.assertRaises(ValueError):
            audit_.record(
                store=True, user=var_0, action={-3132.19, 1171, -3244},
                entity=var_0, new_value=False)

    def test_14(self):
        with self.assertRaises(ValueError):
            audit_.record(
                store=362.5, user=(), action={"iV{i&EgqnUINS", 252.29},
                entity=False)

    def test_17(self):
        with self.assertRaises(ValueError):
            audit_.record(
                store="8%D]FtL", user=complex(1330.0, -1725.0),
                action=complex(-598.1, 917.3635961), entity={})


if __name__ == "__main__":
    unittest.main()
