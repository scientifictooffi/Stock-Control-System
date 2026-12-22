"""M8 process_return - white-box: concolic testing (12 iterations).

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


def run(sku="DRL-0001", quantity=1, sold=2, sale="2026-12-01",
        returned="2026-12-13", condition="good", warehouse="MAIN"):
    return process_return(make_store(), sku, quantity, sold, sale, returned,
                          condition, warehouse)


class TestProcessReturnConcolic(unittest.TestCase):

    def test_iteration_0_seed_input(self):
        self.assertEqual("IN", run().movement_type)

    def test_iteration_1_negate_d11_damaged(self):
        self.assertEqual("return damaged",
                         run(condition="damaged").movement_type)

    def test_iteration_2_negate_d10_after_30_days(self):
        with self.assertRaises(ValueError):
            run(sale="2026-11-01")

    # Reject iteration 3, negate D9 before sale
    def test_iteration_3_negate_d9_before_sale(self):
        with self.assertRaises(ValueError):
            run(sale="2026-12-20")

    # Reject iteration 4, negate D8 bad return date
    def test_iteration_4_negate_d8_bad_return_date(self):
        with self.assertRaises(ValueError):
            run(returned="tomorrow")

    # Reject iteration 5, negate D7 bad sale date
    def test_iteration_5_negate_d7_bad_sale_date(self):
        with self.assertRaises(ValueError):
            run(sale="yesterday")

    # Reject iteration 6, negate D6 bad condition
    def test_iteration_6_negate_d6_bad_condition(self):
        with self.assertRaises(ValueError):
            run(condition="scratched")

    # Reject iteration 7, negate D5 more than bought
    def test_iteration_7_negate_d5_more_than_bought(self):
        with self.assertRaises(ValueError):
            run(quantity=3)

    # Reject iteration 8, negate D4 bad bought
    def test_iteration_8_negate_d4_bad_bought(self):
        with self.assertRaises(ValueError):
            run(sold=0)

    def test_iteration_9_negate_d3_bad_quantity(self):
        with self.assertRaises(ValueError):
            run(quantity=0)

    # Reject iteration 10, negate D2 unknown warehouse
    def test_iteration_10_negate_d2_unknown_warehouse(self):
        with self.assertRaises(ValueError):
            run(warehouse="EAST")

    def test_iteration_11_negate_d1_unknown_product(self):
        with self.assertRaises(KeyError):
            run(sku="NOPE")


class TestWholeAboveZeroConcolic(unittest.TestCase):

    def check(self, value, expected):
        self.assertIs(_whole_above_zero(value), expected)

    # Iteration 0, seed input
    def test_iteration_0_seed(self):
        self.check(3, True)

    def test_iteration_1_negate_d3_zero(self):
        self.check(0, False)

    # Iteration 2, negate D2 so the value is a bool
    def test_iteration_2_negate_d2_bool(self):
        self.check(True, False)

    # Iteration 3, negate D1 so the value is not an int
    def test_iteration_3_negate_d1_text(self):
        self.check("3", False)


if __name__ == "__main__":
    unittest.main()
