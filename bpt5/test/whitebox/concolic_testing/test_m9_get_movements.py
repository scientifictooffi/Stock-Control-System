"""M9 get_movements - white-box: concolic testing (13 iterations).

Tools: unittest, coverage.py.
"""
import unittest
from datetime import date
from stock_control.movements.history import _day
from stock_control.models import Movement, Warehouse
from stock_control.movements.history import get_movements
from stock_control.store import Store


def run(day="2026-12-05", empty=False, **filters):
    store = Store()
    store.warehouses["MAIN"] = Warehouse("MAIN", "Main warehouse")
    store.warehouses["NORTH"] = Warehouse("NORTH", "North warehouse")
    if not empty:
        store.movements.append(Movement("MV0001", "DRL-0001", "issue", 1,
                                        "MAIN", day))
    return [m.movement_id for m in get_movements(store, **filters)]


class TestGetMovementsConcolic(unittest.TestCase):

    def test_iteration_0_seed_input(self):
        self.assertEqual(["MV0001"], run(sku="DRL-0001",
                                         start_date="2026-12-01",
                                         end_date="2026-12-31"))

    # Reject iteration 1, negate D11 after end
    def test_iteration_1_negate_d11_after_end(self):
        with self.assertRaises(LookupError):
            run(end_date="2026-12-04")

    # Reject iteration 2, negate D10 before start
    def test_iteration_2_negate_d10_before_start(self):
        with self.assertRaises(LookupError):
            run(start_date="2026-12-06")

    def test_iteration_3_negate_d9_no_date(self):
        with self.assertRaises(LookupError):
            run(day="", start_date="2026-12-01")

    # Reject iteration 4, negate D8 other type
    def test_iteration_4_negate_d8_other_type(self):
        with self.assertRaises(LookupError):
            run(movement_type="adjust")

    def test_iteration_5_negate_d7_other_warehouse(self):
        with self.assertRaises(LookupError):
            run(warehouse="NORTH")

    # Reject iteration 6, negate D6 other product
    def test_iteration_6_negate_d6_other_product(self):
        with self.assertRaises(LookupError):
            run(sku="SAW-0001")

    def test_iteration_7_negate_loop_entry_no_movements(self):
        with self.assertRaises(LookupError):
            run(empty=True)

    # Reject iteration 8, negate D5 start after end
    def test_iteration_8_negate_d5_start_after_end(self):
        with self.assertRaises(ValueError):
            run(start_date="2026-12-31", end_date="2026-12-01")

    def test_iteration_9_negate_d4_bad_end(self):
        with self.assertRaises(ValueError):
            run(end_date="end")

    # Reject iteration 10, negate D3 bad start
    def test_iteration_10_negate_d3_bad_start(self):
        with self.assertRaises(ValueError):
            run(start_date="start")

    # Reject iteration 11, negate D2 bad type
    def test_iteration_11_negate_d2_bad_type(self):
        with self.assertRaises(ValueError):
            run(movement_type="")

    # Reject iteration 12, negate D1 unknown warehouse
    def test_iteration_12_negate_d1_unknown_warehouse(self):
        with self.assertRaises(ValueError):
            run(warehouse="EAST")


class TestDayConcolic(unittest.TestCase):

    # Iteration 0, seed input
    def test_iteration_0_seed(self):
        self.assertEqual(_day("2026-12-05"), date(2026, 12, 5))

    def test_iteration_1_negate_d1_empty(self):
        self.assertIsNone(_day(""))

    # Iteration 2, negate D1 with a value that is not text
    def test_iteration_2_negate_d1_none(self):
        self.assertIsNone(_day(None))


if __name__ == "__main__":
    unittest.main()
