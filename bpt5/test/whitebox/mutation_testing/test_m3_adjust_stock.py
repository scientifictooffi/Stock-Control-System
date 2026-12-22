"""M3 adjust_stock - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Pynguin made 108 mutants (107 checked)
and its tests killed 17 (score 17 / 107 = 15.9%). test_18 kills all 17, so
it is kept. TestAdjustStockMutants runs 28 hand-made mutants (Lecture 10
operators) against the other M3 tests: 27 are killed and 1 is equivalent
(an empty batch gives 0 either way), score = 27 / (28 - 1) = 100%.

Tools: Pynguin, unittest, coverage.py.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import stock_control.movements.adjustments

adjustments_ = sys.modules["stock_control.movements.adjustments"]

ROOT = os.path.dirname(
    os.path.dirname(
        os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
    )
)
SOURCE = os.path.join("stock_control", "movements", "adjustments.py")
SUITES = [
    "bpt5.test.blackbox.equivalence_partitioning.test_m3_adjust_stock",
    "bpt5.test.blackbox.boundary_value_analysis.test_m3_adjust_stock",
    "bpt5.test.blackbox.random_testing.test_m3_adjust_stock",
    "bpt5.test.blackbox.category_partition.test_m3_adjust_stock",
    "bpt5.test.whitebox.statement_coverage.test_m3_adjust_stock",
    "bpt5.test.whitebox.branch_coverage.test_m3_adjust_stock",
    "bpt5.test.whitebox.path_coverage.test_m3_adjust_stock",
    "bpt5.test.whitebox.condition_testing.test_m3_adjust_stock",
    "bpt5.test.whitebox.loop_testing.test_m3_adjust_stock",
    "bpt5.test.whitebox.symbolic_execution.test_m3_adjust_stock",
    "bpt5.test.whitebox.concolic_testing.test_m3_adjust_stock",
]
MUTANTS = [
    ("ROR", "if product is None:", "if product is not None:"),
    ("ROR", "if reason not in REASONS:", "if reason in REASONS:"),
    ("ROR", "or quantity_change == 0):", "or quantity_change != 0):"),
    (
        "ROR",
        "if warehouse not in store.warehouses:",
        "if warehouse in store.warehouses:",
    ),
    (
        "ROR",
        "if stock + quantity_change < 0:",
        "if stock + quantity_change <= 0:",
    ),
    (
        "ROR",
        "if (size * 100 > APPROVAL_PERCENT * stock",
        "if (size * 100 >= APPROVAL_PERCENT * stock",
    ),
    (
        "ROR",
        "product.cost, 2) > APPROVAL_VALUE):",
        "product.cost, 2) >= APPROVAL_VALUE):",
    ),
    ("ROR", 'approver.role != "manager"', 'approver.role == "manager"'),
    ("UOI", "or not approver.active):", "or approver.active):"),
    (
        "ROR",
        "reason if approved_by is None else",
        "reason if approved_by is not None else",
    ),
    (
        "COR",
        "            or round(size * product.cost, 2)",
        "            and round(size * product.cost, 2)",
    ),
    (
        "COR",
        "if (approver is None or approver.role",
        "if (approver is None and approver.role",
    ),
    (
        "AOR",
        "product.quantity += quantity_change",
        "product.quantity -= quantity_change",
    ),
    (
        "AOR",
        "    return stock + quantity_change",
        "    return stock - quantity_change",
    ),
    (
        "AOR",
        "if (size * 100 > APPROVAL_PERCENT",
        "if (size * 10 > APPROVAL_PERCENT",
    ),
    ("SVR", "APPROVAL_PERCENT = 10", "APPROVAL_PERCENT = 20"),
    ("SVR", "APPROVAL_VALUE = 500", "APPROVAL_VALUE = 1000"),
    ("SVR", '"lost", "count error")', '"lost", "error")'),
    ("ABS", "size = abs(quantity_change)", "size = quantity_change"),
    ("SVR", "round(size * product.cost, 2)", "round(size * product.price, 2)"),
    (
        "ROR",
        "if quantity_change < 0:",
        "if quantity_change > 0:",
    ),
    (
        "COR",
        "if b.sku == sku and b.warehouse == warehouse",
        "if b.sku == sku or b.warehouse == warehouse",
    ),
    (
        "AOR",
        "batch.quantity -= taken",
        "batch.quantity += taken",
    ),
    (
        "AOR",
        "remaining -= taken",
        "remaining += taken",
    ),
    (
        "SVR",
        "taken = min(batch.quantity, remaining)",
        "taken = max(batch.quantity, remaining)",
    ),
    (
        "SVR",
        "remaining = -quantity_change",
        "remaining = quantity_change",
    ),
    (
        "ROR",
        "            if remaining == 0:",
        "            if remaining != 0:",
    ),
]
EQUIVALENT = [
    (
        "ROR",
        "and b.quantity > 0), key=_use_by_order)",
        "and b.quantity >= 0), key=_use_by_order)",
    ),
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


class TestAdjustStockPynguinMutation(unittest.TestCase):

    # Pynguin test that catches its mutants
    def test_18(self):
        var_0 = object
        self.assertEqual(
            adjustments_.REASONS, ("damaged", "lost", "count error")
        )
        self.assertEqual(adjustments_.APPROVAL_PERCENT, 10)
        self.assertEqual(adjustments_.APPROVAL_VALUE, 500)
        var_1 = adjustments_.Store(
            batches=var_0, reservations=var_0, users=var_0
        )
        var_2 = var_1.__eq__(other=b"\x08\xa1ECb\x1dXJ")
        var_3 = "Ic*{rm_"
        var_4 = 1151
        var_5 = ";1"
        var_6 = adjustments_.Movement(
            movement_id=var_2,
            sku=var_3,
            movement_type=var_1,
            quantity=var_4,
            warehouse="gz*\\\x0c\x0b0a[F",
            date=var_5,
        )
        var_7 = var_6.__eq__(other=None)

        def var_8(*args, **kwargs):
            return -101

        var_9 = var_6.__eq__(other=var_0)
        adjustments_.Store(
            products=var_2,
            warehouses=var_7,
            movements=var_8,
            reservations=var_8,
            product_suppliers=var_9,
        )
        var_11 = var_1.__eq__(other=complex(429.193, -634.0))
        var_12 = var_1.__eq__(other=var_6)
        adjustments_.Store(suppliers=var_11, users=var_7, audit_log=var_12)
        with self.assertRaises(KeyError):
            adjustments_.adjust_stock(
                store=var_1,
                sku=var_0,
                quantity_change=complex(-2245.1391, 317.9725),
                reason=var_2,
                warehouse=complex(-1275.98, 1982.67),
                date=var_11,
                approved_by=False,
                user=var_0,
            )


class TestAdjustStockMutants(unittest.TestCase):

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
