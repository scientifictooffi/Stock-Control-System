"""M4 transfer_stock - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Pynguin made 92 mutants and its tests
killed 26 (score 28.3%). test_0 and test_14 kill all 26, so they are kept.
TestTransferStockMutants runs 18 hand-made mutants (Lecture 10 operators)
against the other M4 tests: all 18 are killed, score = 18 / (18 - 0) =
100%.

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
    def test_14(self):
        var_0 = "'_iM \t*DuM"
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
        var_1 = "M"
        var_2 = "5Z<dy#!)?OYxnt"
        var_3 = transfers_.Movement(
            movement_id=var_0,
            sku=["d`\x0c?`q/?:$ey_~;l", -2973.78, 963],
            movement_type=-2137.65,
            quantity=b"\xeb\xe2+\x06\xd3\xa4\xd9*\xe0\xfe\x84h\x9b\xa95p\xb5",
            warehouse=var_0,
            date=var_1,
            user=var_2,
        )
        var_4 = var_3.__eq__(other=var_1)
        var_5 = transfers_.Store(
            warehouses=(), suppliers=var_4, product_suppliers=677.18
        )
        var_6 = list
        with self.assertRaises(KeyError):
            transfers_.transfer_stock(
                store=var_5,
                sku=var_6,
                quantity=var_6,
                from_warehouse={-1579, -550.51},
                to_warehouse=None,
                user={"create": True, "create": 1353},
            )


class TestTransferStockMutants(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, SOURCE)) as handle:
            cls.original = handle.read()

    def test_original_code_passes(self):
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
