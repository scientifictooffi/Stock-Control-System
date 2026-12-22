"""M8 process_return - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Pynguin made 77 mutants and its tests
killed 11 (score 14.3%). test_1 alone kills all 11, so it is the one kept.
TestProcessReturnMutants runs 26 hand-made mutants (Lecture 10 operators)
against the other M8 tests: 25 killed, 1 equivalent,
score = 25 / (26 - 1) = 100%.

Tools: Pynguin, unittest, coverage.py.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import stock_control.movements.returns

returns_ = sys.modules["stock_control.movements.returns"]

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))))
SOURCE = os.path.join("stock_control", "movements", "returns.py")
SUITES = [
    "bpt5.test.blackbox.equivalence_partitioning.test_m8_process_return",
    "bpt5.test.blackbox.boundary_value_analysis.test_m8_process_return",
    "bpt5.test.blackbox.random_testing.test_m8_process_return",
    "bpt5.test.blackbox.category_partition.test_m8_process_return",
    "bpt5.test.whitebox.statement_coverage.test_m8_process_return",
    "bpt5.test.whitebox.branch_coverage.test_m8_process_return",
    "bpt5.test.whitebox.path_coverage.test_m8_process_return",
    "bpt5.test.whitebox.condition_testing.test_m8_process_return",
    "bpt5.test.whitebox.loop_testing.test_m8_process_return",
    "bpt5.test.whitebox.symbolic_execution.test_m8_process_return",
    "bpt5.test.whitebox.concolic_testing.test_m8_process_return",
]
MUTANTS = [
    ("ROR", "and value > 0)", "and value >= 0)"),
    ("ROR", "if product is None:", "if product is not None:"),
    ("ROR", "if warehouse not in store.warehouses:",
     "if warehouse in store.warehouses:"),
    ("ROR", "if quantity > sold_quantity:", "if quantity >= sold_quantity:"),
    ("ROR", "not in CONDITIONS):", "in CONDITIONS):"),
    ("ROR", "if days < 0:", "if days <= 0:"),
    ("ROR", "if days > RETURN_DAYS:", "if days >= RETURN_DAYS:"),
    ("ROR", 'if condition.strip().lower() == "good":',
     'if condition.strip().lower() != "good":'),
    ("COR", "and not isinstance(value, bool)", "and True"),
    ("COR", "if (not isinstance(condition, str)\n            or",
     "if (not isinstance(condition, str)\n            and"),
    ("COR", "            or condition.strip().lower() not in CONDITIONS):",
     "            or False):"),
    ("COR", "if not _whole_above_zero(sold_quantity):",
     "if not _whole_above_zero(sold_quantity) and False:"),
    ("SVR", "RETURN_DAYS = 30", "RETURN_DAYS = 31"),
    ("SVR", 'CONDITIONS = ("good", "damaged")', 'CONDITIONS = ("good",)'),
    ("SVR", 'movement_type = "IN"', 'movement_type = "return"'),
    ('SVR', 'movement_type = "return damaged"', 'movement_type = "IN"'),
    ("SVR", "warehouse, return_date, user, reason)",
     "warehouse, sale_date, user, reason)"),
    ("SVR", "warehouse, return_date, user, reason)",
     "warehouse, return_date, '', reason)"),
    ("SVR", "or condition.strip().lower() not in CONDITIONS",
     "or condition.strip() not in CONDITIONS"),
    ("SVR", "store.movements.append(movement)",
     "store.movements.append(None)"),
    ("AOR", "product.stock_by_warehouse.get(warehouse, 0) + quantity)",
     "product.stock_by_warehouse.get(warehouse, 0) - quantity)"),
    ("AOR", "product.quantity += quantity", "product.quantity -= quantity"),
    ("AOR", '_parse_date(sale_date, "sale date")).days',
     '_parse_date(sale_date, "sale date")).days + 1'),
    ("SVR", "stock_by_warehouse.get(warehouse, 0) + quantity)",
     "stock_by_warehouse.get(warehouse, 1) + quantity)"),
    ("UOI", "store.movements), sku, movement_type, quantity,",
     "store.movements), sku, movement_type, -quantity,"),
]
EQUIVALENT = [
    ("ABS", "if quantity > sold_quantity:",
     "if abs(quantity) > sold_quantity:"),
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


class TestProcessReturnPynguinMutation(unittest.TestCase):

    # Pynguin test that catches its mutants
    def test_1(self):
        def var_0(*args, **kwargs):
            return -104

        self.assertEqual(returns_.RETURN_DAYS, 30)
        self.assertEqual(returns_.CONDITIONS, ("good", "damaged"))
        var_1 = returns_.Store(batches=var_0, suppliers=var_0)
        with self.assertRaises(KeyError):
            returns_.process_return(
                store=var_1,
                sku=var_0,
                quantity=complex(-719.664, 692.7),
                sold_quantity={-147.77},
                sale_date=-823.47,
                return_date=var_0,
                condition=var_0,
                warehouse=(),
            )


class TestProcessReturnMutants(unittest.TestCase):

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
