"""R6 turnover_ratio - white-box: statement coverage."""
import unittest

from aaa192.test.r6_fixtures import hammer_store, make_store, november
from stock_control.reporting.analysis import turnover_ratio


class TestTurnoverRatioStatementCoverage(unittest.TestCase):

    def test_wrong_date(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "", "2026-11-30")

    def test_start_after_end(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "2026-11-30",
                           "2026-11-01")

    def test_unknown_product(self):
        with self.assertRaises(ValueError):
            turnover_ratio(make_store(0), "XYZ-9999", "2026-11-01",
                           "2026-11-30")

    def test_movement_after_end(self):
        store = make_store(15, 5.0, [("receive", 20, "2026-11-05"),
                                     ("transfer out", 3, "2026-11-08"),
                                     ("issue", 15, "2026-11-20")])
        result = turnover_ratio(store, "TLS-0001", "2026-11-01",
                                "2026-11-10")
        self.assertEqual(100, result["average_stock_value"])
        self.assertEqual(0, result["turnover"])

    def test_sales(self):
        self.assertEqual(304, november(hammer_store())["days_of_stock"])

    def test_average_stock_zero(self):
        self.assertEqual("not available", november(make_store(0))
                         ["turnover"])


if __name__ == "__main__":
    unittest.main()
