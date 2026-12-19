"""R6 turnover_ratio - white-box: concolic testing.

One test per iteration It1-It10 in docs/research/R6_turnover_ratio.md.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r6_fixtures import hammer_store, make_store, november
from stock_control.models import Movement
from stock_control.reporting.analysis import turnover_ratio


class TestTurnoverRatioConcolic(unittest.TestCase):

    # Concolic: iteration 1, expected ValueError
    def test_it1_bad_start(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "1 Nov", "2026-11-30")

    # Concolic: iteration 2, expected ValueError
    def test_it2_bad_end(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "2026-11-01", "30 Nov")

    # Concolic: iteration 3, expected ValueError
    def test_it3_start_after_end(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "2026-11-30",
                           "2026-11-01")

    # Concolic: iteration 4, expected ValueError
    def test_it4_unknown_product(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "XYZ-9999", "2026-11-01",
                           "2026-11-30")

    # Concolic: iteration 5, expected "not available"
    def test_it5_average_zero(self):
        self.assertEqual("not available", november(make_store(0))
                         ["turnover"])

    # Concolic: iteration 6, expected 0
    def test_it6_no_sales(self):
        self.assertEqual(0, november(make_store(10))["turnover"])

    # Concolic: iteration 7, expected 1.2
    def test_it7_sales(self):
        self.assertEqual(1.2, november(hammer_store())["turnover"])

    # Concolic: iteration 8, expected 0
    def test_it8_sale_after_end(self):
        result = turnover_ratio(hammer_store(), "TLS-0001", "2026-11-01",
                                "2026-11-10")
        self.assertEqual(0, result["turnover"])

    # Concolic: iteration 9, expected 0
    def test_it9_other_product(self):
        store = make_store(10)
        store.movements.append(Movement("MV0001", "TLS-0002", "issue", 4,
                                        "WH1", "2026-11-10"))
        self.assertEqual(0, november(store)["turnover"])

    # Concolic: iteration 10, expected (50, 0, "not available")
    def test_it10_before_start_and_transfer_after_end(self):
        store = make_store(10, 5.0, [("issue", 5, "2026-10-31"),
                                     ("transfer out", 2, "2026-12-05")])
        result = november(store)
        self.assertEqual((50, 0, "not available"),
                         (result["average_stock_value"], result["turnover"],
                          result["days_of_stock"]))


if __name__ == "__main__":
    unittest.main()
