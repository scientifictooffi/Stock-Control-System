"""R3 stock_level_report - black-box: random testing with Pynguin.

Pynguin: --algorithm RANDOM --assertion_generation NONE --seed 0
--maximum_iterations 30.

Tools: Pynguin, unittest, coverage.py.
"""

import unittest

import stock_control.reporting.reports as reports_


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
        with self.assertRaises(ValueError):
            reports_.stock_level_report(store=var_0, group_by=False)

    # Pynguin test_5
    def test_pynguin_5(self):
        with self.assertRaises(AttributeError):
            reports_.stock_level_report(store=(), category=None)

    # Pynguin test_7
    def test_pynguin_7(self):
        var_0 = str
        with self.assertRaises(ValueError):
            reports_.stock_level_report(store=var_0, group_by=var_0)

    # Pynguin test_9
    def test_pynguin_9(self):
        with self.assertRaises(AttributeError):
            reports_.stock_level_report(store=(2119.16, False, ""))


if __name__ == "__main__":
    unittest.main()
