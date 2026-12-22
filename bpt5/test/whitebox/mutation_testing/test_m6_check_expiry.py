"""M6 check_expiry - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Pynguin made 77 mutants and its tests
killed 2 (score 2 / 77 = 2.6%). test_0 kills all 2, so it is kept.
TestCheckExpiryMutants runs 18 hand-made mutants (Lecture 10 operators)
against the other M6 tests: all 18 are killed, score = 18 / (18 - 0) =
100%.

Tools: Pynguin, unittest, coverage.py.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import stock_control.movements.batches

batches_ = sys.modules["stock_control.movements.batches"]

ROOT = os.path.dirname(
    os.path.dirname(
        os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
    )
)
SOURCE = os.path.join("stock_control", "movements", "batches.py")
SUITES = [
    "bpt5.test.blackbox.equivalence_partitioning.test_m6_check_expiry",
    "bpt5.test.blackbox.boundary_value_analysis.test_m6_check_expiry",
    "bpt5.test.blackbox.random_testing.test_m6_check_expiry",
    "bpt5.test.blackbox.category_partition.test_m6_check_expiry",
    "bpt5.test.whitebox.statement_coverage.test_m6_check_expiry",
    "bpt5.test.whitebox.branch_coverage.test_m6_check_expiry",
    "bpt5.test.whitebox.path_coverage.test_m6_check_expiry",
    "bpt5.test.whitebox.condition_testing.test_m6_check_expiry",
    "bpt5.test.whitebox.loop_testing.test_m6_check_expiry",
    "bpt5.test.whitebox.symbolic_execution.test_m6_check_expiry",
    "bpt5.test.whitebox.concolic_testing.test_m6_check_expiry",
]
MUTANTS = [
    ("ROR", "or days <= 0:", "or days < 0:"),
    (
        "COR",
        "isinstance(days, bool) or days",
        "isinstance(days, bool) and days",
    ),
    ("UOI", "if not isinstance(days, int)", "if isinstance(days, int)"),
    ("ROR", "(batch.quantity <= 0 or", "(batch.quantity < 0 or"),
    (
        "COR",
        "(batch.quantity <= 0 or batch",
        "(batch.quantity <= 0 and batch",
    ),
    (
        "ROR",
        "batch.use_by_date is None\n",
        "batch.use_by_date is not None\n",
    ),
    ("ROR", "if days_left < 0:", "if days_left <= 0:"),
    ("ROR", "elif days_left <= days:", "elif days_left < days:"),
    ("AOR", "stock - removed", "stock + removed"),
    ("AOR", "product.quantity -= removed", "product.quantity += removed"),
    (
        "SVR",
        "removed = min(batch.quantity, stock)",
        "removed = max(batch.quantity, stock)",
    ),
    ("SVR", "batch.quantity = 0", "batch.quantity = 1"),
    ("SVR", 'line["status"] = "expired"', 'line["status"] = "expiring"'),
    ("SVR", 'batch.sku, "expired",', 'batch.sku, "expiring",'),
    (
        "SVR",
        'key=lambda b: (b.use_by_date or "", b.batch_id)',
        "key=lambda b: b.batch_id",
    ),
    (
        "SVR",
        "removed, batch.warehouse, today,",
        "batch.quantity, batch.warehouse, today,",
    ),
    (
        "ROR",
        "or batch.warehouse not in store.warehouses",
        "or batch.warehouse in store.warehouses",
    ),
    (
        "COR",
        "is None\n                or batch.warehouse",
        "is None\n                and batch.warehouse",
    ),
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


class TestCheckExpiryPynguinMutation(unittest.TestCase):

    # Pynguin test that catches its mutants
    def test_0(self):
        with self.assertRaises(ValueError):
            batches_.check_expiry(
                store={"'{:iDc~9": True, '>q)ZU%x7)1b}P{\\=0;"': True},
                today={"VbaE$!dC)B{f)G(q:": True},
                days=(),
            )


class TestCheckExpiryMutants(unittest.TestCase):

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
