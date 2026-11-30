"""R6 turnover_ratio - white-box: concolic testing.

One test per iteration It1-It9 in docs/research/R6_turnover_ratio.md.
"""
import unittest

from aaa192.test.r6_fixtures import hammer_store, make_store, november
from stock_control.models import Movement
from stock_control.reporting.analysis import turnover_ratio


class TestTurnoverRatioConcolic(unittest.TestCase):

    def test_it1_bad_start(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "1 Nov", "2026-11-30")

    def test_it2_bad_end(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "2026-11-01", "30 Nov")

    def test_it3_start_after_end(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "TLS-0001", "2026-11-30",
                           "2026-11-01")

    def test_it4_unknown_product(self):
        with self.assertRaises(ValueError):
            turnover_ratio(hammer_store(), "XYZ-9999", "2026-11-01",
                           "2026-11-30")

    def test_it5_average_zero(self):
        self.assertEqual("not available", november(make_store(0))
                         ["turnover"])

    def test_it6_no_sales(self):
        self.assertEqual(0, november(make_store(10))["turnover"])

    def test_it7_sales(self):
        self.assertEqual(1.2, november(hammer_store())["turnover"])

    def test_it8_sale_after_end(self):
        result = turnover_ratio(hammer_store(), "TLS-0001", "2026-11-01",
                                "2026-11-10")
        self.assertEqual(0, result["turnover"])

    def test_it9_other_product(self):
        store = make_store(10)
        store.movements.append(Movement("MV0001", "TLS-0002", "issue", 4,
                                        "WH1", "2026-11-10"))
        self.assertEqual(0, november(store)["turnover"])


if __name__ == "__main__":
    unittest.main()
