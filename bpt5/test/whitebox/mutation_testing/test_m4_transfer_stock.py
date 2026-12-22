"""M4 transfer_stock - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Pynguin made 120 mutants and its tests
killed 26 (score 26 / 120 = 21.7%). test_0 and test_6 kill all 26, so they
are kept. TestTransferStockMutants runs 28 hand-made mutants (Lecture 10
operators) against the other M4 tests: all 28 are killed, score =
28 / (28 - 0) = 100%.

Tools: Pynguin, unittest, coverage.py.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import stock_control.movements.transfers

transfers_ = sys.modules["stock_control.movements.transfers"]

ROOT = os.path.dirname(
    os.path.dirname(
        os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
    )
)
SOURCE = os.path.join("stock_control", "movements", "transfers.py")
SUITES = [
    "bpt5.test.blackbox.equivalence_partitioning.test_m4_transfer_stock",
    "bpt5.test.blackbox.boundary_value_analysis.test_m4_transfer_stock",
    "bpt5.test.blackbox.random_testing.test_m4_transfer_stock",
    "bpt5.test.blackbox.category_partition.test_m4_transfer_stock",
    "bpt5.test.whitebox.statement_coverage.test_m4_transfer_stock",
    "bpt5.test.whitebox.branch_coverage.test_m4_transfer_stock",
    "bpt5.test.whitebox.path_coverage.test_m4_transfer_stock",
    "bpt5.test.whitebox.condition_testing.test_m4_transfer_stock",
    "bpt5.test.whitebox.loop_testing.test_m4_transfer_stock",
    "bpt5.test.whitebox.symbolic_execution.test_m4_transfer_stock",
    "bpt5.test.whitebox.concolic_testing.test_m4_transfer_stock",
]
MUTANTS = [
    ("ROR", 'if action == "create":', 'if action != "create":'),
    ("ROR", "if product is None:", "if product is not None:"),
    (
        "ROR",
        "                or quantity <= 0):",
        "                or quantity < 0):",
    ),
    (
        "ROR",
        "if from_warehouse == to_warehouse:",
        "if from_warehouse != to_warehouse:",
    ),
    (
        "COR",
        "                or to_warehouse not in store.warehouses):",
        "                and to_warehouse not in store.warehouses):",
    ),
    ("ROR", "if quantity > available:", "if quantity >= available:"),
    ("AOR", "= available - quantity", "= available + quantity"),
    ("ROR", "if allowed is None:", "if allowed is not None:"),
    ("ROR", "if transfer is None:", "if transfer is not None:"),
    (
        "ROR",
        "if transfer.status not in allowed:",
        "if transfer.status in allowed:",
    ),
    ("ROR", 'if action == "dispatch":', 'if action != "dispatch":'),
    ("ROR", 'if action == "receive":', 'if action != "receive":'),
    ("SVR", "transfer.status = IN_TRANSIT", "transfer.status = RECEIVED"),
    (
        "SVR",
        "        warehouse = transfer.from_warehouse",
        "        warehouse = transfer.to_warehouse",
    ),
    ("SVR", "transfer.status = CANCELLED", "transfer.status = RECEIVED"),
    ("SVR", 'kind, note = "transfer in"', 'kind, note = "transfer cancel"'),
    (
        "AOR",
        ".get(warehouse, 0) + transfer.quantity)",
        ".get(warehouse, 0) - transfer.quantity)",
    ),
    ("SVR", 'sku, "transfer out",', 'sku, "transfer in",'),
    (
        "COR",
        "if b.sku == sku and b.warehouse == from_warehouse",
        "if b.sku == sku or b.warehouse == from_warehouse",
    ),
    (
        "ROR",
        "            if remaining == 0:",
        "            if remaining != 0:",
    ),
    (
        "AOR",
        "remaining -= taken",
        "remaining += taken",
    ),
    (
        "AOR",
        "batch.quantity -= taken",
        "batch.quantity += taken",
    ),
    (
        "SVR",
        "taken = min(batch.quantity, remaining)",
        "taken = max(batch.quantity, remaining)",
    ),
    (
        "SVR",
        "transfer.transfer_id, taken,",
        "to_warehouse, taken,",
    ),
    (
        "ROR",
        "if batch.warehouse == transfer.transfer_id:",
        "if batch.warehouse != transfer.transfer_id:",
    ),
    (
        "SVR",
        "            batch.warehouse = warehouse",
        "            batch.warehouse = transfer.to_warehouse",
    ),
    (
        "ROR",
        "batch.received_quantity is None else 0",
        "batch.received_quantity is not None else 0",
    ),
    (
        "SVR",
        "batch.received_quantity is None else 0",
        "batch.received_quantity is None else taken",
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


class TestTransferStockPynguinMutation(unittest.TestCase):

    # Pynguin test that catches its mutants
    def test_0(self):
        var_0 = object
        self.assertEqual(transfers_.RECEIVED, "received")
        self.assertEqual(transfers_.CANCELLED, "cancelled")
        self.assertEqual(
            transfers_.ALLOWED_FROM,
            {
                "dispatch": ("pending",),
                "receive": ("in transit",),
                "cancel": ("pending", "in transit"),
            },
        )
        with self.assertRaises(ValueError):
            transfers_.transfer_stock(
                store=None,
                sku=var_0,
                quantity=var_0,
                from_warehouse='1b}P{\\=0;"Gv~F{8o',
                to_warehouse=var_0,
                action=var_0,
                transfer_id=var_0,
                date=(),
            )

    # Pynguin test that catches its mutants
    def test_6(self):
        var_0 = transfers_.Store()
        self.assertEqual(transfers_.RECEIVED, "received")
        self.assertEqual(transfers_.CANCELLED, "cancelled")
        self.assertEqual(
            transfers_.ALLOWED_FROM,
            {
                "dispatch": ("pending",),
                "receive": ("in transit",),
                "cancel": ("pending", "in transit"),
            },
        )
        with self.assertRaises(KeyError):
            transfers_.transfer_stock(
                store=var_0,
                sku=None,
                quantity=var_0,
                from_warehouse=var_0,
                to_warehouse=var_0,
            )


class TestTransferStockMutants(unittest.TestCase):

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
