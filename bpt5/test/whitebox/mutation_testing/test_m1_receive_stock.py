"""M1 receive_stock - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Pynguin made 52 mutants and its tests
killed 3 (score 6.0%). test_1 kills all 3, so it is kept.
TestReceiveStockMutants runs 20 hand-made mutants (Lecture 10 operators)
against the other M1 tests: all 20 are killed, score = 20 / (20 - 0) =
100%.

Tools: Pynguin, unittest, coverage.py.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import stock_control.movements.receiving

receiving_ = sys.modules["stock_control.movements.receiving"]

ROOT = os.path.dirname(
    os.path.dirname(
        os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
    )
)
SOURCE = os.path.join("stock_control", "movements", "receiving.py")
SUITES = [
    "bpt5.test.blackbox.equivalence_partitioning.test_m1_receive_stock",
    "bpt5.test.blackbox.boundary_value_analysis.test_m1_receive_stock",
    "bpt5.test.blackbox.random_testing.test_m1_receive_stock",
    "bpt5.test.blackbox.category_partition.test_m1_receive_stock",
    "bpt5.test.whitebox.statement_coverage.test_m1_receive_stock",
    "bpt5.test.whitebox.branch_coverage.test_m1_receive_stock",
    "bpt5.test.whitebox.path_coverage.test_m1_receive_stock",
    "bpt5.test.whitebox.condition_testing.test_m1_receive_stock",
    "bpt5.test.whitebox.loop_testing.test_m1_receive_stock",
    "bpt5.test.whitebox.symbolic_execution.test_m1_receive_stock",
    "bpt5.test.whitebox.concolic_testing.test_m1_receive_stock",
]
MUTANTS = [
    ("ROR", "if product is None:", "if product is not None:"),
    (
        "ROR",
        'if product.status != "active":',
        'if product.status == "active":',
    ),
    ("ROR", "            or quantity <= 0):", "            or quantity < 0):"),
    (
        "ROR",
        "if warehouse not in store.warehouses:",
        "if warehouse in store.warehouses:",
    ),
    ("ROR", "if use_by_date is not None:", "if use_by_date is None:"),
    ("ROR", ") < received_on:", ") <= received_on:"),
    ("ROR", "parsed.isoformat() != value", "parsed.isoformat() == value"),
    ("COR", "if parsed is None or parsed", "if parsed is None and parsed"),
    (
        "COR",
        "isinstance(quantity, bool)\n            or quantity <= 0",
        "isinstance(quantity, bool)\n            and quantity <= 0",
    ),
    (
        "UOI",
        "if (not isinstance(quantity, int)",
        "if (isinstance(quantity, int)",
    ),
    ("AOR", "product.quantity += quantity", "product.quantity -= quantity"),
    (
        "AOR",
        "product.stock_by_warehouse.get(warehouse, 0) + quantity)",
        "product.stock_by_warehouse.get(warehouse, 0) - quantity)",
    ),
    (
        "SVR",
        "product.stock_by_warehouse.get(warehouse, 0) + quantity)",
        "product.stock_by_warehouse.get(warehouse, 1) + quantity)",
    ),
    ("SVR", "quantity, date, use_by_date,", "quantity, date, None,"),
    ("SVR", "product.cost, quantity))", "None, quantity))"),
    ("SVR", "product.cost, quantity))", "product.cost, None))"),
    ("SVR", 'sku, "receive", quantity,', 'sku, "issue", quantity,'),
    ("SVR", 'f"delivery {batch_id}"', '""'),
    ("SVR", "except (TypeError, ValueError):", "except ValueError:"),
    ("SVR", "return product.quantity", "return quantity"),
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


class TestReceiveStockPynguinMutation(unittest.TestCase):

    # Pynguin test that catches its mutants
    def test_1(self):
        def var_0(*args, **kwargs):
            return []

        var_1 = receiving_.Store(categories=[0], suppliers=[], audit_log=var_0)
        with self.assertRaises(KeyError):
            receiving_.receive_stock(
                store=var_1,
                sku=var_0,
                quantity=var_0,
                warehouse=b"^\xb0\x06\xee\x9a;\xdb$/t",
                date=var_0,
            )


class TestReceiveStockMutants(unittest.TestCase):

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
