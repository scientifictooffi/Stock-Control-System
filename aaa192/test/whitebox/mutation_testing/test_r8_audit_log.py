"""R8 query_audit_log and record - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30, changed from pytest to unittest.
Pynguin made 83 mutants and its tests killed 10.
test_m1 to test_m3 kill the mutants that change < or > in the dates.
"""
import sys
import unittest

import stock_control.reporting.audit
from aaa192.test.r8_fixtures import one_entry, view

audit_ = sys.modules["stock_control.reporting.audit"]


class TestAuditLogMutationTesting(unittest.TestCase):

    def test_5(self):
        def var_0(*args, **kwargs):
            return False

        self.assertEqual(audit_.ACTIONS, ("add", "edit", "delete"))
        with self.assertRaises(ValueError):
            audit_.record(
                store=complex(-14.64071, 889.0), user=var_0,
                action=(785.11, False, ""), entity=var_0, old_value=var_0)

    def test_6(self):
        var_0 = audit_.query_audit_log
        self.assertEqual(audit_.ACTIONS, ("add", "edit", "delete"))
        with self.assertRaises(ValueError):
            audit_.record(
                store=10000, user=complex(-1389.9, -1420.7), action={},
                entity=var_0, new_value=var_0)

    def test_28(self):
        var_0 = bool
        self.assertEqual(audit_.ACTIONS, ("add", "edit", "delete"))
        with self.assertRaises(ValueError):
            audit_.record(store=None, user=None, action=[], entity=var_0)

    def test_m1(self):
        self.assertEqual(["AU0001"], view(one_entry(),
                                          start_date="2026-12-05"))

    def test_m2(self):
        self.assertEqual(["AU0001"], view(one_entry(), end_date="2026-12-05"))

    def test_m3(self):
        self.assertEqual(["AU0001"], view(one_entry(),
                                          start_date="2026-12-05",
                                          end_date="2026-12-05"))


if __name__ == "__main__":
    unittest.main()
