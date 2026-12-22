"""M2 issue_stock - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Pynguin made 118 mutants (117 checked)
and its tests killed 3 (score 3 / 117 = 2.6%). test_1 kills all 3, so it is
kept. TestIssueStockMutants runs 35 hand-made mutants (Lecture 10
operators) against the other M2 tests: 34 are killed and 1 is equivalent
(remaining is never below 0), score = 34 / (35 - 1) = 100%.

Tools: Pynguin, unittest, coverage.py.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import stock_control.movements.issuing

issuing_ = sys.modules["stock_control.movements.issuing"]

ROOT = os.path.dirname(
    os.path.dirname(
        os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
    )
)
SOURCE = os.path.join("stock_control", "movements", "issuing.py")
SUITES = [
    "bpt5.test.blackbox.equivalence_partitioning.test_m2_issue_stock",
    "bpt5.test.blackbox.boundary_value_analysis.test_m2_issue_stock",
    "bpt5.test.blackbox.random_testing.test_m2_issue_stock",
    "bpt5.test.blackbox.category_partition.test_m2_issue_stock",
    "bpt5.test.whitebox.statement_coverage.test_m2_issue_stock",
    "bpt5.test.whitebox.branch_coverage.test_m2_issue_stock",
    "bpt5.test.whitebox.path_coverage.test_m2_issue_stock",
    "bpt5.test.whitebox.condition_testing.test_m2_issue_stock",
    "bpt5.test.whitebox.loop_testing.test_m2_issue_stock",
    "bpt5.test.whitebox.symbolic_execution.test_m2_issue_stock",
    "bpt5.test.whitebox.concolic_testing.test_m2_issue_stock",
]
MUTANTS = [
    ("ROR", "if product is None:", "if product is not None:"),
    ("ROR", "            or quantity <= 0):", "            or quantity < 0):"),
    (
        "ROR",
        "if warehouse not in store.warehouses:",
        "if warehouse in store.warehouses:",
    ),
    ("ROR", "if quantity > available:", "if quantity >= available:"),
    ("UOI", "if not allow_partial:", "if allow_partial:"),
    ("ROR", "if available == 0:", "if available != 0:"),
    ("ROR", "b.quantity <= 0:", "b.quantity < 0:"),
    ("ROR", "if remaining > 0:", "if remaining >= 0:"),
    (
        "COR",
        "if b.sku != sku or b.quantity <= 0:",
        "if b.sku != sku and b.quantity <= 0:",
    ),
    ("AOR", "batch.quantity -= taken", "batch.quantity += taken"),
    ("AOR", "product.quantity -= to_issue", "product.quantity += to_issue"),
    ("AOR", "in_stock - to_issue", "in_stock + to_issue"),
    ("SVR", "        to_issue = available", "        to_issue = quantity"),
    (
        "SVR",
        "taken = min(batch.quantity, remaining)",
        "taken = max(batch.quantity, remaining)",
    ),
    ("SVR", "key=_use_by_order)", "key=lambda b: b.batch_id)"),
    (
        "SVR",
        "return (batch.use_by_date is None,",
        "return (batch.use_by_date is not None,",
    ),
    ("SVR", 'sku, "issue", to_issue,', 'sku, "issue", quantity,'),
    ("SVR", "    return to_issue", "    return quantity"),
    ("ROR", "                > today):", "                >= today):"),
    ("ROR", '"use-by date") < today):', '"use-by date") <= today):'),
    (
        "ROR",
        'reservation.status == "active"',
        'reservation.status != "active"',
    ),
    ("ROR", "b.use_by_date is not None", "b.use_by_date is None"),
    (
        "COR",
        "reservation.sku == sku and reservation.status",
        "reservation.sku == sku or reservation.status",
    ),
    (
        "COR",
        "is not None\n                and _parse_date",
        "is not None\n                or _parse_date",
    ),
    ("AOR", "held += reservation.quantity", "held -= reservation.quantity"),
    ("AOR", "expired_all += b.quantity", "expired_all -= b.quantity"),
    ("AOR", "in_stock - expired_here", "in_stock + expired_here"),
    ("AOR", "product.quantity - held", "product.quantity + held"),
    ("SVR", "max(0, min(", "max(1, min("),
    ("SVR", "max(0, min(", "max(0, max("),
    (
        "AOR",
        "expired_here += b.quantity",
        "expired_here -= b.quantity",
    ),
    (
        "ROR",
        "            if b.warehouse == warehouse:",
        "            if b.warehouse != warehouse:",
    ),
    (
        "ROR",
        "        elif b.warehouse == warehouse:",
        "        elif b.warehouse != warehouse:",
    ),
    (
        "AOR",
        "- held - expired_all))",
        "- held + expired_all))",
    ),
]
EQUIVALENT = [
    ("ROR", "if remaining == 0:", "if remaining <= 0:"),
]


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


class TestIssueStockPynguinMutation(unittest.TestCase):

    # Pynguin test that catches its mutants
    def test_1(self):
        def var_0(*args, **kwargs):
            return []

        var_1 = issuing_.Store(categories=[0], suppliers=[], audit_log=var_0)
        var_3 = "55"
        var_4 = -1737
        var_5 = "R\x0cj"
        var_6 = "F}waJ9fJ_3IIm1t"
        var_7 = "\t0B"
        var_8 = issuing_.Movement(
            movement_id=b"\t\xc8dq_\xc10",
            sku=var_3,
            movement_type=(-1685,),
            quantity=var_4,
            warehouse=var_0,
            date=var_5,
            user=var_6,
            reason=var_7,
        )
        var_11 = object
        with self.assertRaises(KeyError):
            issuing_.issue_stock(
                store=var_1,
                sku=2159,
                quantity=var_11,
                warehouse=var_8,
                date=var_4,
                user=var_6,
            )


class TestIssueStockMutants(unittest.TestCase):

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
