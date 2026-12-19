"""R6 turnover_ratio - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 on analysis.py.

Tools: Pynguin, unittest, coverage.py.
"""

import unittest

import stock_control.reporting.analysis as analysis_
from aaa192.test.r6_fixtures import hammer_store, make_store, november
from stock_control.models import Movement
from stock_control.reporting.analysis import turnover_ratio


class TestTurnoverRatioMutationTesting(unittest.TestCase):

    # whole result: opening 10, closing 15, 15 sold at 5
    def test_whole_result(self):
        self.assertEqual(
            {
                "sku": "TLS-0001",
                "cost_of_goods_sold": 75,
                "average_stock_value": 62.5,
                "turnover": 1.2,
                "days_of_stock": 304,
            },
            november(hammer_store()),
        )

    # a movement after the end date changes opening and closing:
    # 10 now, 5 sold on 5 Dec -> 15 at the end of November
    def test_movement_after_end(self):
        store = make_store(10, 1.0, [("issue", 5, "2026-12-05")])
        result = november(store)
        self.assertEqual(
            (15, 0),
            (result["average_stock_value"], result["cost_of_goods_sold"]),
        )

    # a movement before the start date is not counted
    def test_movement_before_start(self):
        store = make_store(10, 1.0, [("issue", 5, "2026-10-31")])
        self.assertEqual(10, november(store)["average_stock_value"])

    # movements on the first and the last day are counted
    def test_first_and_last_day(self):
        store = make_store(
            10, 1.0, [("issue", 2, "2026-11-01"), ("issue", 3, "2026-11-30")]
        )
        result = november(store)
        self.assertEqual(
            (5, 12.5),
            (result["cost_of_goods_sold"], result["average_stock_value"]),
        )

    # receive, IN and adjust add; issue and expired take away;
    # any other type (a transfer) changes nothing.
    # opening = 10 - 1 - 2 - 3 + 4 + 5 = 13
    def test_movement_types(self):
        store = make_store(
            10,
            1.0,
            [
                ("receive", 1, "2026-11-02"),
                ("IN", 2, "2026-11-03"),
                ("adjust", 3, "2026-11-04"),
                ("issue", 4, "2026-11-05"),
                ("expired", 5, "2026-11-06"),
                ("transfer out", 6, "2026-11-07"),
            ],
        )
        self.assertEqual(11.5, november(store)["average_stock_value"])

    # a movement of another product is not counted
    def test_other_product(self):
        store = make_store(10, 1.0)
        store.movements.append(
            Movement("MV0009", "TLS-0002", "issue", 4, "WH1", "2026-11-10")
        )
        self.assertEqual(
            (0, 10),
            (
                november(store)["cost_of_goods_sold"],
                november(store)["average_stock_value"],
            ),
        )

    # nothing in stock -> not available
    def test_no_stock(self):
        result = november(make_store(0))
        self.assertEqual(
            ("not available", "not available"),
            (result["turnover"], result["days_of_stock"]),
        )

    # stock but no sales -> turnover 0, days not available
    def test_no_sales(self):
        result = november(make_store(10))
        self.assertEqual(
            (0, "not available"), (result["turnover"], result["days_of_stock"])
        )

    # turnover 2 -> 365 / 2 = 182.5, .5 goes up to 183
    def test_days_half_up(self):
        store = make_store(
            10,
            1.0,
            [("receive", 20, "2026-11-02"), ("issue", 20, "2026-11-10")],
        )
        result = november(store)
        self.assertEqual(
            (2, 183), (result["turnover"], result["days_of_stock"])
        )

    # values rounded to 2 places: 1 / 8.5 = 0.1176 -> 0.12
    def test_rounding(self):
        store = make_store(8, 0.333, [("issue", 1, "2026-11-10")])
        result = november(store)
        self.assertEqual(
            (0.33, 2.83, 0.12),
            (
                result["cost_of_goods_sold"],
                result["average_stock_value"],
                result["turnover"],
            ),
        )

    # Mutation: unknown product, expected ValueError
    def test_unknown_product(self):
        with self.assertRaises(ValueError):
            turnover_ratio(
                make_store(1), "TLS-0009", "2026-11-01", "2026-11-30"
            )

    # Mutation: start after end, expected ValueError
    def test_start_after_end(self):
        with self.assertRaises(ValueError):
            turnover_ratio(
                make_store(1), "TLS-0001", "2026-11-30", "2026-11-01"
            )

    # the same day for start and end is allowed
    def test_one_day(self):
        self.assertEqual(
            5,
            turnover_ratio(
                make_store(1), "TLS-0001", "2026-11-01", "2026-11-01"
            )["average_stock_value"],
        )

    # the error says which date is wrong
    def test_wrong_dates(self):
        with self.assertRaisesRegex(ValueError, "^start date"):
            turnover_ratio(
                make_store(1), "TLS-0001", "2026-11-1", "2026-11-30"
            )
        with self.assertRaisesRegex(ValueError, "^end date"):
            turnover_ratio(make_store(1), "TLS-0001", "2026-11-01", None)


class TestTurnoverRatioPynguin(unittest.TestCase):

    # Pynguin test_0
    def test_pynguin_0(self):
        var_0 = object
        with self.assertRaises(ValueError):
            analysis_.turnover_ratio(
                store=complex(103.6459, -2840.78),
                sku=2,
                start_date={
                    " were bought": True,
                    ("P2 (Member 1): As a depot manager, I want to edit a pro"
                     "duct's details\n    so that I can fix a wrong price or "
                     "name.\n\n    Rules:\n        1. Product must exist\n   "
                     "     2. Each field is checked\n        3. SKU cannot ch"
                     "ange once the product has stock history\n        4. Arc"
                     "hived products cannot be edited\n    "): 50,
                },
                end_date=var_0,
            )

    # Pynguin test_2
    def test_pynguin_2(self):
        var_0 = bool
        with self.assertRaises(ValueError):
            analysis_.turnover_ratio(
                store=b"\x0b\xd1\x92\xa2\xe8\xef\x88\x9a",
                sku=None,
                start_date=(),
                end_date=var_0,
            )

    # Pynguin test_5
    def test_pynguin_5(self):
        def var_0(*args, **kwargs):
            return 1522

        with self.assertRaises(ValueError):
            analysis_.turnover_ratio(
                store=var_0, sku=3624.13, start_date=var_0, end_date=True
            )

    # Pynguin test_6
    def test_pynguin_6(self):
        with self.assertRaises(ValueError):
            analysis_.turnover_ratio(
                store=complex(1173.952751, -299.2832777),
                sku=b"\xa7\x85\xd1\xa6\xa5",
                start_date=-309.38,
                end_date=None,
            )

    # Pynguin test_7
    def test_pynguin_7(self):
        var_0 = tuple
        with self.assertRaises(ValueError):
            analysis_.turnover_ratio(
                store=1, sku=var_0, start_date=var_0, end_date=4.2
            )

    # Pynguin test_8
    def test_pynguin_8(self):
        var_0 = str
        with self.assertRaises(ValueError):
            analysis_.turnover_ratio(
                store=-458.61, sku=var_0, start_date=var_0, end_date=var_0
            )


if __name__ == "__main__":
    unittest.main()
