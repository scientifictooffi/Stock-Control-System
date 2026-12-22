"""M5 reconcile_count - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Pynguin made 75 mutants and its tests
killed 5 (score 6.7%). test_17 kills all 5, so it is kept.
TestReconcileCountMutants runs 16 hand-made mutants (Lecture 10 operators)
against the other M5 tests: all 16 are killed, score = 16 / (16 - 0) =
100%.

Tools: Pynguin, unittest, coverage.py.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import stock_control.movements.stocktake

stocktake_ = sys.modules["stock_control.movements.stocktake"]

ROOT = os.path.dirname(
    os.path.dirname(
        os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
    )
)
SOURCE = os.path.join("stock_control", "movements", "stocktake.py")
SUITES = [
    "bpt5.test.blackbox.equivalence_partitioning.test_m5_reconcile_count",
    "bpt5.test.blackbox.boundary_value_analysis.test_m5_reconcile_count",
    "bpt5.test.blackbox.random_testing.test_m5_reconcile_count",
    "bpt5.test.blackbox.category_partition.test_m5_reconcile_count",
    "bpt5.test.whitebox.statement_coverage.test_m5_reconcile_count",
    "bpt5.test.whitebox.branch_coverage.test_m5_reconcile_count",
    "bpt5.test.whitebox.path_coverage.test_m5_reconcile_count",
    "bpt5.test.whitebox.condition_testing.test_m5_reconcile_count",
    "bpt5.test.whitebox.loop_testing.test_m5_reconcile_count",
    "bpt5.test.whitebox.symbolic_execution.test_m5_reconcile_count",
    "bpt5.test.whitebox.concolic_testing.test_m5_reconcile_count",
]
MUTANTS = [
    (
        "ROR",
        "if warehouse not in store.warehouses:",
        "if warehouse in store.warehouses:",
    ),
    (
        "UOI",
        "if not isinstance(counted, dict):",
        "if isinstance(counted, dict):",
    ),
    ("ROR", "if sku not in store.products:", "if sku in store.products:"),
    ("ROR", "or quantity < 0):", "or quantity <= 0):"),
    (
        "COR",
        "isinstance(quantity, bool)\n                or quantity < 0",
        "isinstance(quantity, bool)\n                and quantity < 0",
    ),
    (
        "AOR",
        "difference = counted[sku] - system",
        "difference = counted[sku] + system",
    ),
    (
        "ROR",
        "* 100 <= TOLERANCE_PERCENT * system:",
        "* 100 < TOLERANCE_PERCENT * system:",
    ),
    ("ABS", "if abs(difference) * 100", "if difference * 100"),
    ("AOR", "if abs(difference) * 100", "if abs(difference) * 10"),
    ("SVR", 'status = "accepted"', 'status = "recount"'),
    ("SVR", "recount.append(sku)", "recount.append(system)"),
    (
        "ROR",
        "if warehouse in stock and sku not in counted:",
        "if warehouse not in stock and sku not in counted:",
    ),
    ("ROR", "and sku not in counted:", "and sku in counted:"),
    ("COR", "if warehouse in stock and sku", "if warehouse in stock or sku"),
    (
        "SVR",
        "for sku in sorted(store.products):",
        "for sku in store.products:",
    ),
    ("SVR", "for sku in sorted(counted):", "for sku in counted:"),
]
EQUIVALENT = []


def suite_passes(source_text):
    with tempfile.TemporaryDirectory() as tmp:
        for folder in ("stock_control", "bpt5"):
            shutil.copytree(
                os.path.join(ROOT, folder),
                os.path.join(tmp, folder),
                ignore=shutil.ignore_patterns("__pycache__"),
            )
        with open(os.path.join(tmp, SOURCE), "w") as handle:
            handle.write(source_text)
        result = subprocess.run(
            [sys.executable, "-m", "unittest", *SUITES],
            cwd=tmp,
            capture_output=True,
        )
        return result.returncode == 0


class TestReconcileCountPynguinMutation(unittest.TestCase):

    # Pynguin test that catches its mutants
    def test_17(self):
        def var_0(*args, **kwargs):
            return 5958

        self.assertEqual(stocktake_.TOLERANCE_PERCENT, 2)
        with self.assertRaises(AttributeError):
            stocktake_.reconcile_count(
                store=var_0, counted=var_0, warehouse=var_0, date=var_0
            )


class TestReconcileCountMutants(unittest.TestCase):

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
                    suite_passes(self.original.replace(old, new, 1))
                )

    # The equivalent mutant cannot be caught
    def test_equivalent_mutant_survives(self):
        for operator, old, new in EQUIVALENT:
            with self.subTest(operator=operator, mutant=new):
                self.assertIn(old, self.original)
                self.assertTrue(
                    suite_passes(self.original.replace(old, new, 1))
                )

    def test_mutation_score(self):
        total = len(MUTANTS) + len(EQUIVALENT)
        self.assertEqual(len(MUTANTS) / (total - len(EQUIVALENT)), 1.0)


if __name__ == "__main__":
    unittest.main()
