"""M8 process_return - white-box: symbolic execution (12 leaves).

Tools: unittest, coverage.py.
"""
import unittest
from stock_control.movements.returns import _whole_above_zero
from stock_control.models import Product, Warehouse
from stock_control.movements.returns import process_return
from stock_control.store import Store


def make_store():
    store = Store()
    store.warehouses["MAIN"] = Warehouse("MAIN", "Main warehouse")
    store.products["DRL-0001"] = Product(
        "DRL-0001", "Drill", "Tools", 59.0, quantity=10,
        stock_by_warehouse={"MAIN": 10})
    return store


def run(store, sku="DRL-0001", quantity=1, sold=2, sale="2026-12-01",
        returned="2026-12-13", condition="good", warehouse="MAIN"):
    return process_return(store, sku, quantity, sold, sale, returned,
                          condition, warehouse)


class TestProcessReturnSymbolicExecution(unittest.TestCase):

    # Leaf 1, unknown product, rejected
    def test_leaf_l1_pc_unknown_product(self):
        with self.assertRaises(KeyError):
            run(make_store(), sku="NOPE")

    def test_leaf_l2_pc_unknown_warehouse(self):
        with self.assertRaises(ValueError):
            run(make_store(), warehouse="NORTH")

    def test_leaf_l3_pc_bad_quantity(self):
        with self.assertRaises(ValueError):
            run(make_store(), quantity=0)

    def test_leaf_l4_pc_bad_bought(self):
        with self.assertRaises(ValueError):
            run(make_store(), sold=-1)

    # Leaf 5, more than bought, rejected
    def test_leaf_l5_pc_more_than_bought(self):
        with self.assertRaises(ValueError):
            run(make_store(), quantity=3)

    def test_leaf_l6_pc_bad_condition(self):
        with self.assertRaises(ValueError):
            run(make_store(), condition="new")

    # Leaf 7, bad sale date, rejected
    def test_leaf_l7_pc_bad_sale_date(self):
        with self.assertRaises(ValueError):
            run(make_store(), sale=None)

    # Leaf 8, bad return date, rejected
    def test_leaf_l8_pc_bad_return_date(self):
        with self.assertRaises(ValueError):
            run(make_store(), returned="2026-13-01")

    # Leaf 9, before sale, rejected
    def test_leaf_l9_pc_before_sale(self):
        with self.assertRaises(ValueError):
            run(make_store(), sale="2026-12-14")

    # Leaf 10, after 30 days, rejected
    def test_leaf_l10_pc_after_30_days(self):
        with self.assertRaises(ValueError):
            run(make_store(), sale="2026-11-12")

    # Leaf 11, good
    def test_leaf_l11_pc_good(self):
        store = make_store()
        run(store, sale="2026-11-13")
        self.assertEqual(11, store.products["DRL-0001"].quantity)

    def test_leaf_l12_pc_damaged(self):
        store = make_store()
        self.assertEqual("return damaged",
                         run(store, condition="damaged").movement_type)
        self.assertEqual(10, store.products["DRL-0001"].quantity)


class TestWholeAboveZeroSymbolic(unittest.TestCase):

    def check(self, value, expected):
        self.assertIs(_whole_above_zero(value), expected)

    # Leaf L1, not an int
    def test_leaf_l1_not_int(self):
        self.check(2.5, False)

    def test_leaf_l2_bool(self):
        self.check(True, False)

    # Leaf L3, whole number above 0
    def test_leaf_l3_above_zero(self):
        self.check(1, True)

    def test_leaf_l4_zero_or_below(self):
        self.check(0, False)
        self.check(-1, False)


if __name__ == "__main__":
    unittest.main()
