"""M9 get_movements - white-box: symbolic execution (13 leaves).

Tools: unittest, coverage.py.
"""
import unittest
from datetime import date
from stock_control.movements.history import _day
from stock_control.models import Movement, Warehouse
from stock_control.movements.history import get_movements
from stock_control.store import Store


def make_store(day="2026-12-05", empty=False):
    store = Store()
    store.warehouses["MAIN"] = Warehouse("MAIN", "Main warehouse")
    if not empty:
        store.movements.append(Movement("MV0001", "DRL-0001", "issue", 1,
                                        "MAIN", day))
    return store


class TestGetMovementsSymbolicExecution(unittest.TestCase):

    # Leaf 1, unknown warehouse, rejected
    def test_leaf_l1_pc_unknown_warehouse(self):
        with self.assertRaises(ValueError):
            get_movements(make_store(), warehouse="NORTH")

    # Leaf 2, bad type, rejected
    def test_leaf_l2_pc_bad_type(self):
        with self.assertRaises(ValueError):
            get_movements(make_store(), movement_type="")

    # Leaf 3, bad start, rejected
    def test_leaf_l3_pc_bad_start(self):
        with self.assertRaises(ValueError):
            get_movements(make_store(), start_date=5)

    # Leaf 4, bad end, rejected
    def test_leaf_l4_pc_bad_end(self):
        with self.assertRaises(ValueError):
            get_movements(make_store(), end_date="2026-02-30")

    # Leaf 5, start after end, rejected
    def test_leaf_l5_pc_start_after_end(self):
        with self.assertRaises(ValueError):
            get_movements(make_store(), start_date="2026-12-06",
                          end_date="2026-12-05")

    def test_leaf_l6_pc_other_product(self):
        with self.assertRaises(LookupError):
            get_movements(make_store(), sku="SAW-0001")

    def test_leaf_l7_pc_other_warehouse(self):
        store = make_store()
        store.warehouses["NORTH"] = Warehouse("NORTH", "North")
        with self.assertRaises(LookupError):
            get_movements(store, warehouse="NORTH")

    def test_leaf_l8_pc_other_type(self):
        with self.assertRaises(LookupError):
            get_movements(make_store(), movement_type="receive")

    # Leaf 9, no date, rejected
    def test_leaf_l9_pc_no_date(self):
        with self.assertRaises(LookupError):
            get_movements(make_store(day=""), start_date="2026-01-01")

    def test_leaf_l10_pc_before_start(self):
        with self.assertRaises(LookupError):
            get_movements(make_store(), start_date="2026-12-06")

    def test_leaf_l11_pc_after_end(self):
        with self.assertRaises(LookupError):
            get_movements(make_store(), end_date="2026-12-04")

    # Leaf 12, found
    def test_leaf_l12_pc_found(self):
        found = get_movements(make_store(), start_date="2026-12-05",
                              end_date="2026-12-05")
        self.assertEqual(["MV0001"], [m.movement_id for m in found])

    # Leaf 13, no movements, rejected
    def test_leaf_l13_pc_no_movements(self):
        with self.assertRaises(LookupError):
            get_movements(make_store(empty=True))


class TestDaySymbolic(unittest.TestCase):

    # Leaf L1, not text
    def test_leaf_l1_not_text(self):
        self.assertIsNone(_day(None))

    def test_leaf_l1_not_a_date(self):
        self.assertIsNone(_day(""))

    # Leaf L2, a date
    def test_leaf_l2_date(self):
        self.assertEqual(_day("2026-12-05"), date(2026, 12, 5))


if __name__ == "__main__":
    unittest.main()
