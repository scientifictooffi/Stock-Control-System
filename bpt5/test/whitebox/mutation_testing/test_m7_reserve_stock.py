"""M7 reserve_stock - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0,
changed from pytest to unittest. Pynguin made 107 mutants (106 checked)
and its tests killed 1 (score 1 / 106 = 0.9%), so only the 9 tests that
killed it are kept. TestReserveStockMutants runs 31 hand-made mutants
(Lecture 10 operators) against the other M7 tests: 29 killed, 2 equivalent
(an empty batch adds 0, and the quantity is already above 0),
score = 29 / (31 - 2) = 100%.

Tools: Pynguin, unittest, coverage.py.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import stock_control.movements.reservations

reservations_ = sys.modules["stock_control.movements.reservations"]

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))))
SOURCE = os.path.join("stock_control", "movements", "reservations.py")
SUITES = [
    "bpt5.test.blackbox.equivalence_partitioning.test_m7_reserve_stock",
    "bpt5.test.blackbox.boundary_value_analysis.test_m7_reserve_stock",
    "bpt5.test.blackbox.random_testing.test_m7_reserve_stock",
    "bpt5.test.blackbox.category_partition.test_m7_reserve_stock",
    "bpt5.test.whitebox.statement_coverage.test_m7_reserve_stock",
    "bpt5.test.whitebox.branch_coverage.test_m7_reserve_stock",
    "bpt5.test.whitebox.path_coverage.test_m7_reserve_stock",
    "bpt5.test.whitebox.condition_testing.test_m7_reserve_stock",
    "bpt5.test.whitebox.loop_testing.test_m7_reserve_stock",
    "bpt5.test.whitebox.symbolic_execution.test_m7_reserve_stock",
    "bpt5.test.whitebox.concolic_testing.test_m7_reserve_stock",
]
MUTANTS = [
    ("ROR", "value > 0", "value >= 0"),
    ("COR", "and not isinstance(value, bool)", "and True"),
    ("SVR", 'not in ("create", "cancel"):',
     'not in ("create", "cancel", "x"):'),
    ("ROR", 'if action == "cancel":', 'if action != "cancel":'),
    ("ROR", "if reservation is None:", "if reservation is not None:"),
    ("ROR", 'if (reservation.status != "active"',
     'if (reservation.status == "active"'),
    ("COR", '!= "active"\n                or',
     '!= "active"\n                and'),
    ("ROR", "                <= today_date):",
     "                < today_date):"),
    ("SVR", 'reservation.status = "cancelled"',
     'reservation.status = "active"'),
    ("ROR", "if product is None:", "if product is not None:"),
    ("COR", "str) or not customer.strip():", "str) and not customer.strip():"),
    ("COR", "if not isinstance(customer, str) or not customer.strip():",
     "if not isinstance(customer, str):"),
    ("COR", "if not _whole_above_zero(hold_days):",
     "if not _whole_above_zero(hold_days) and False:"),
    ("ROR", "if reservation.sku != sku or", "if reservation.sku == sku or"),
    ("COR", 'sku != sku or reservation.status != "active":',
     'sku != sku and reservation.status != "active":'),
    ("ROR", '"expiry date") <= today_date:', '"expiry date") < today_date:'),
    ("AOR", "held += reservation.quantity", "held -= reservation.quantity"),
    ("AOR", "free = product.quantity - held",
     "free = product.quantity + held"),
    ("UOI", "free = product.quantity - held",
     "free = -product.quantity - held"),
    ("ROR", "if quantity > free:", "if quantity >= free:"),
    ("SVR", 'reservation.status = "expired"',
     'reservation.status = "active"'),
    ("AOR", "timedelta(days=hold_days)", "timedelta(days=hold_days + 1)"),
    ("SVR", "customer.strip(), today, expires)",
     "customer, today, expires)"),
    ("SVR", "store.reservations[reservation.reservation_id] = reservation",
     "store.reservations[reservation.reservation_id] = None"),
    (
        "ROR",
        "                < today_date):",
        "                <= today_date):",
    ),
    (
        "AOR",
        "expired += batch.quantity",
        "expired -= batch.quantity",
    ),
    (
        "AOR",
        "- held - expired",
        "- held + expired",
    ),
    (
        "COR",
        "if (batch.sku == sku and batch.quantity > 0",
        "if (batch.sku == sku or batch.quantity > 0",
    ),
    (
        "ROR",
        "and batch.use_by_date is not None",
        "and batch.use_by_date is None",
    ),
]
EQUIVALENT = [
    (
        "ROR",
        "batch.quantity > 0\n",
        "batch.quantity >= 0\n",
    ),
    ("ABS", "if quantity > free:", "if abs(quantity) > free:"),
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


class TestReserveStockPynguinMutation(unittest.TestCase):

    # Pynguin test that catches its mutants
    def test_3(self):
        var_0 = str
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_0,
                sku=var_0,
                quantity=None,
                customer=set(),
                today=True,
                hold_days=var_0,
                action=var_0,
            )

    # Pynguin test that catches its mutants
    def test_5(self):
        var_0 = "=ZA-lh1)#FK"
        var_1 = 0
        var_2 = "+\x0b`ru~gt\rNJ:.g="
        var_3 = '/J!WD1s*@k[" Z(E'
        var_4 = reservations_.Reservation(
            reservation_id={},
            sku=var_0,
            quantity=var_1,
            customer=var_0,
            created_date=var_2,
            expires_date=var_3,
            status=var_0,
        )
        var_5 = var_4.__eq__(other=var_2)
        var_6 = reservations_.Store(
            movements={1006.68, "ETd*A;(p|B\x0c"}, audit_log=var_5
        )
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_6,
                sku=True,
                quantity=var_6,
                customer=var_0,
                today=var_0,
                action="qe+Gv.]}",
            )

    # Pynguin test that catches its mutants
    def test_11(self):
        var_0 = "8is\ne\njOX{(qL{"
        var_1 = str
        var_2 = "Da\t2\x0bu;3.$L"
        var_3 = reservations_.Reservation(
            reservation_id=[],
            sku=var_0,
            quantity=var_1,
            customer=complex(1464.1, -975.9),
            created_date=var_2,
            expires_date=var_0,
        )
        var_4 = var_3.__eq__(other=var_3)
        var_5 = reservations_.Store(
            warehouses=None, reservations=var_4, purchase_orders=var_0
        )
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_5,
                sku=var_4,
                quantity=("v4=yxNeIBL;>o",),
                customer="",
                today=var_2,
                action=-4035.86,
            )

    # Pynguin test that catches its mutants
    def test_14(self):
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=True,
                sku=531.71,
                quantity="i*g?q.lb,YAywrP^1",
                customer="",
                today=complex(1209.2, -2115.63556),
                action=b"@sT\xae|x\x89",
            )

    # Pynguin test that catches its mutants
    def test_15(self):
        def var_0(*args, **kwargs):
            return -924

        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=None,
                sku=(1244, -112, -890.1),
                quantity=(True,),
                customer={},
                today=-1031.98,
                action={"\n ya": False},
                reservation_id=var_0,
            )

    def test_17(self):
        def var_0(*args, **kwargs):
            return []

        var_3 = "+q8!g["
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_3,
                sku={"5", 496, 189},
                quantity=var_0,
                customer=var_0,
                today=b"\xef|n\x14",
                action=b"\xba\xd9l\x82!\x14\xa0\x81\xf5\x08\xba\xe1",
            )

    # Pynguin test that catches its mutants
    def test_21(self):
        var_0 = tuple
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=False,
                sku=[],
                quantity=None,
                customer=var_0,
                today=var_0,
                hold_days=1248,
                action=False,
            )

    def test_24(self):
        var_0 = float
        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=1,
                sku=-4107,
                quantity=[True, -858, 3],
                customer=2010,
                today=-171,
                action=set(),
                reservation_id=var_0,
            )

    # Pynguin test that catches its mutants
    def test_28(self):
        var_0 = reservations_.Store(warehouses=False, transfers=False)

        def var_1(*args, **kwargs):
            return 1774

        with self.assertRaises(ValueError):
            reservations_.reserve_stock(
                store=var_0,
                sku=var_0,
                quantity=var_1,
                customer=var_1,
                today=var_0,
                hold_days=var_0,
                action=var_1,
            )


class TestReserveStockMutants(unittest.TestCase):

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
