"""R3 stock_level_report - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 on reports.py.

Tools: Pynguin, unittest, coverage.py.
"""

import unittest

import stock_control.reporting.reports as reports_
from aaa192.test.r3_fixtures import make_product, make_store
from stock_control.reporting.reports import stock_level_report
from stock_control.store import Store


def status_of(quantity, min_level=5, max_level=50):
    store = Store()
    store.products["TLS-0001"] = make_product(
        "TLS-0001", quantity, min_level, max_level
    )
    return stock_level_report(store, "product")[0]["status"]


class TestStockLevelReportMutationTesting(unittest.TestCase):

    # quantity boundaries: <= 0, < min_level and > max_level
    def test_status_boundaries(self):
        self.assertEqual("out", status_of(0))
        self.assertEqual("low", status_of(1))
        self.assertEqual("low", status_of(4))
        self.assertEqual("in stock", status_of(5))
        self.assertEqual("in stock", status_of(50))
        self.assertEqual("overstocked", status_of(51))

    # max_level > 0: 0 means no maximum, 1 is a real maximum
    def test_max_level_boundaries(self):
        self.assertEqual("in stock", status_of(80, max_level=0))
        self.assertEqual("overstocked", status_of(2, min_level=0, max_level=1))

    # whole line checked, and group_by defaults to "product"
    def test_product_line(self):
        self.assertEqual(
            {
                "sku": "TLS-0002",
                "name": "Nails",
                "quantity": 3,
                "status": "low",
            },
            stock_level_report(make_store())[3],
        )

    # whole line checked, sorted by warehouse then SKU
    def test_warehouse_lines(self):
        lines = stock_level_report(make_store(), "warehouse")
        self.assertEqual(
            {
                "warehouse": "WH2",
                "sku": "PNT-0001",
                "name": "Paint",
                "quantity": 80,
                "status": "overstocked",
            },
            lines[3],
        )
        self.assertEqual(
            ["WH1", "WH1", "WH1", "WH2", "WH2"],
            [line["warehouse"] for line in lines],
        )

    # Mutation: unknown grouping, expected ValueError
    def test_unknown_grouping(self):
        with self.assertRaises(ValueError):
            stock_level_report(make_store(), "supplier")

    # Mutation: unknown category, expected ValueError
    def test_unknown_category(self):
        with self.assertRaises(ValueError):
            stock_level_report(make_store(), category="Garden")

    # category filter keeps only Paint, archived TLS-0009 is left out
    def test_filter_and_archived(self):
        paint = stock_level_report(make_store(), category="Paint")
        self.assertEqual(
            ["PNT-0001", "PNT-0002"], [line["sku"] for line in paint]
        )
        tools = stock_level_report(make_store(), category="Tools")
        self.assertEqual(
            ["TLS-0001", "TLS-0002", "TLS-0003"],
            [line["sku"] for line in tools],
        )


class TestStockLevelReportPynguin(unittest.TestCase):

    # Pynguin test_2
    def test_pynguin_2(self):
        with self.assertRaises(AttributeError):
            reports_.stock_level_report(
                store={
                    ('P8 (Member 1): As an office administrator, I want to im'
                     'port products\n    from a CSV file so that I can avoid '
                     'typing every product in by hand.\n\n    Rules:\n       '
                     ' 1. File must exist with the right headings\n        2.'
                     ' Each row checked like P1\n        3. Duplicates skippe'
                     'd\n        4. Shows how many rows were added, skipped a'
                     'nd rejected\n\n    Headings are sku, name, category, pr'
                     'ice, quantity and an optional cost.\n    Returns {"adde'
                     'd": n, "skipped": n, "rejected": n}. Raises\n    FileNo'
                     'tFoundError when the file is missing and ValueError whe'
                     'n a\n    heading is missing.\n    '): -2483.45,
                    "return date cannot be before the sale date": 4567.39,
                    "phone number is not valid": True,
                }
            )

    # Pynguin test_3
    def test_pynguin_3(self):
        with self.assertRaises(ValueError):
            reports_.stock_level_report(
                store=None, group_by=(30, -107, 120), category=False
            )

    # Pynguin test_4
    def test_pynguin_4(self):
        var_0 = reports_.stock_level_report
        self.assertEqual(reports_.GROUP_OPTIONS, ("product", "warehouse"))
        with self.assertRaises(ValueError):
            reports_.stock_level_report(store=var_0, group_by=False)

    # Pynguin test_5
    def test_pynguin_5(self):
        with self.assertRaises(AttributeError):
            reports_.stock_level_report(store=(), category=None)

    # Pynguin test_7
    def test_pynguin_7(self):
        var_0 = str
        self.assertEqual(reports_.GROUP_OPTIONS, ("product", "warehouse"))
        with self.assertRaises(ValueError):
            reports_.stock_level_report(store=var_0, group_by=var_0)

    # Pynguin test_9
    def test_pynguin_9(self):
        with self.assertRaises(AttributeError):
            reports_.stock_level_report(store=(2119.16, False, ""))


if __name__ == "__main__":
    unittest.main()
