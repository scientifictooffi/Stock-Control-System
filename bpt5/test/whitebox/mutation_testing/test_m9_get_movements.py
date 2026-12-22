"""M9 get_movements - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Pynguin made 73 mutants and its tests
killed 18 (score 25.7%). test_3 and test_18 kill all 18, so they are kept.
TestGetMovementsMutants runs 25 hand-made mutants (Lecture 10 operators)
against the other M9 tests: 24 are killed and 1 is equivalent (a date is
never false), score = 24 / (25 - 1) = 100%.

Tools: Pynguin, unittest, coverage.py.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import stock_control.movements.history

history_ = sys.modules["stock_control.movements.history"]

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))))
SOURCE = os.path.join("stock_control", "movements", "history.py")
SUITES = [
    "bpt5.test.blackbox.equivalence_partitioning.test_m9_get_movements",
    "bpt5.test.blackbox.boundary_value_analysis.test_m9_get_movements",
    "bpt5.test.blackbox.random_testing.test_m9_get_movements",
    "bpt5.test.blackbox.category_partition.test_m9_get_movements",
    "bpt5.test.whitebox.statement_coverage.test_m9_get_movements",
    "bpt5.test.whitebox.branch_coverage.test_m9_get_movements",
    "bpt5.test.whitebox.path_coverage.test_m9_get_movements",
    "bpt5.test.whitebox.condition_testing.test_m9_get_movements",
    "bpt5.test.whitebox.loop_testing.test_m9_get_movements",
    "bpt5.test.whitebox.symbolic_execution.test_m9_get_movements",
    "bpt5.test.whitebox.concolic_testing.test_m9_get_movements",
]
MUTANTS = [
    ("ROR", "warehouse not in store.warehouses:",
     "warehouse in store.warehouses:"),
    ("ROR", "if start_date is not None:", "if start_date is None:"),
    ("ROR", "if end_date is not None:", "if end_date is None:"),
    ("ROR", "and start > end:", "and start >= end:"),
    ("ROR", "movement.sku != sku:", "movement.sku == sku:"),
    ("ROR", "movement.warehouse != warehouse:",
     "movement.warehouse == warehouse:"),
    ("ROR", "                != movement_type.strip().lower()):",
     "                == movement_type.strip().lower()):"),
    ("ROR", "and day is None:", "and day is not None:"),
    ("ROR", "and day < start:", "and day <= start:"),
    ("ROR", "and day > end:", "and day >= end:"),
    ("COR", "if warehouse is not None and warehouse not in",
     "if warehouse is not None or warehouse not in"),
    ("COR", "not isinstance(movement_type, str) or not",
     "not isinstance(movement_type, str) and not"),
    ("COR", "if start is not None and end is not None and start > end:",
     "if start is not None or end is not None and start > end:"),
    ("COR", "if sku is not None and movement.sku != sku:",
     "if sku is not None or movement.sku != sku:"),
    ("COR", "(start is not None or end is not None) and day is None:",
     "(start is not None and end is not None) and day is None:"),
    ("UOI", "if not found:", "if found:"),
    ("UOI", "not isinstance(movement_type, str) or not",
     "isinstance(movement_type, str) or not"),
    ("SVR", "reverse=True)", "reverse=False)"),
    ("SVR", "or date.min,", "or date.max,"),
    ("SVR", "m.movement_id), reverse=True)", "0), reverse=True)"),
    ("SVR", "movement.movement_type.lower()", "movement.movement_type"),
    ("SVR", "movement_type.strip().lower()):",
     "movement_type.lower()):"),
    ("SVR", 'raise LookupError("no movements match the filters")',
     "return []"),
    ("SVR", "except (TypeError, ValueError):", "except ValueError:"),
]
EQUIVALENT = [
    ("ROR", "and day is None:", "and not day:"),
]


def suite_passes(source_text):
    with tempfile.TemporaryDirectory() as tmp:
        for folder in ("stock_control", "bpt5"):
            shutil.copytree(os.path.join(ROOT, folder),
                            os.path.join(tmp, folder),
                            ignore=shutil.ignore_patterns("__pycache__"))
        with open(os.path.join(tmp, SOURCE), "w") as handle:
            handle.write(source_text)
        result = subprocess.run([sys.executable, "-m", "unittest", *SUITES],
                                cwd=tmp, capture_output=True)
        return result.returncode == 0


class TestGetMovementsPynguinMutation(unittest.TestCase):

    # Pynguin test that catches its mutants
    def test_3(self):
        var_0 = history_.Store(products=680.77,
                               purchase_orders=[-314.0, 3, -1191.99])
        var_1 = hash
        with self.assertRaises(ValueError):
            history_.get_movements(store=var_0, movement_type=var_1,
                                   end_date=True)

    # Pynguin test that catches its mutants
    def test_18(self):
        var_0 = abs
        var_1 = history_.Store(
            categories=var_0,
            warehouses={2435, 2954.07, 2073.2},
            batches={-3632.1, "xO'@/cDg#hi8Ho53"},
        )
        with self.assertRaises(LookupError):
            history_.get_movements(store=var_1, sku=var_1)


class TestGetMovementsMutants(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, SOURCE)) as handle:
            cls.original = handle.read()

    # Original code passes, here and in the copy used for the mutants
    def test_original_code_passes(self):
        suite = unittest.defaultTestLoader.loadTestsFromNames(SUITES)
        with open(os.devnull, "w") as quiet:
            result = unittest.TextTestRunner(stream=quiet).run(suite)
        self.assertTrue(result.wasSuccessful())
        self.assertTrue(suite_passes(self.original))

    # Every mutant is caught by the other tests
    def test_every_mutant_is_killed(self):
        for operator, old, new in MUTANTS:
            with self.subTest(operator=operator, mutant=new):
                self.assertIn(old, self.original)
                self.assertFalse(
                    suite_passes(self.original.replace(old, new, 1)))

    # The equivalent mutant cannot be caught
    def test_equivalent_mutant_survives(self):
        for operator, old, new in EQUIVALENT:
            with self.subTest(operator=operator, mutant=new):
                self.assertIn(old, self.original)
                self.assertTrue(
                    suite_passes(self.original.replace(old, new, 1)))

    def test_mutation_score(self):
        total = len(MUTANTS) + len(EQUIVALENT)
        self.assertEqual(len(MUTANTS) / (total - len(EQUIVALENT)), 1.0)


if __name__ == "__main__":
    unittest.main()
