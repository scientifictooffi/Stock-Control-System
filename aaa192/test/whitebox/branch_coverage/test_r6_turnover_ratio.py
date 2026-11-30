"""R6 turnover_ratio - white-box: branch coverage."""
import unittest

from aaa192.test.r6_fixtures import hammer_store, make_store, november
from stock_control.models import Movement
from stock_control.reporting.analysis import turnover_ratio


class TestTurnoverRatioBranchCoverage(unittest.TestCase):

    def test_bad_date(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "1 Nov", "2026-11-30")

    def test_start_after_end(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "2026-11-30",
                           "2026-11-01")

    def test_unknown_product(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "XYZ-9999", "2026-11-01",
                           "2026-11-30")

    def test_other_product_and_before_start(self):
        store = hammer_store()
        store.movements.append(Movement("MV0003", "TLS-0002", "issue", 9,
                                        "WH1", "2026-11-10"))
        store.movements.append(Movement("MV0004", "TLS-0001", "receive", 5,
                                        "WH1", "2026-10-01"))
        self.assertEqual(1.2, november(store)["turnover"])

    def test_after_end_and_transfer(self):
        store = make_store(15, 5.0, [("receive", 20, "2026-11-05"),
                                     ("transfer out", 3, "2026-11-08"),
                                     ("issue", 15, "2026-11-20")])
        result = turnover_ratio(store, "TLS-0001", "2026-11-01",
                                "2026-11-10")
        self.assertEqual(100, result["average_stock_value"])
        self.assertEqual(0, result["turnover"])

    def test_adjust_and_expired(self):
        store = make_store(17, 2.0, [("receive", 10, "2026-11-02"),
                                     ("adjust", -2, "2026-11-03"),
                                     ("expired", 1, "2026-11-04")])
        self.assertEqual(27, november(store)["average_stock_value"])

    def test_average_zero(self):
        self.assertEqual("not available", november(make_store(0))
                         ["turnover"])

    def test_sales(self):
        self.assertEqual(304, november(hammer_store())["days_of_stock"])


if __name__ == "__main__":
    unittest.main()
