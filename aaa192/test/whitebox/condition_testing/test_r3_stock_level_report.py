"""R3 stock_level_report - white-box: condition testing.

stock_level_report: A = group_by not in GROUP_OPTIONS,
B = category is not None, C = category not in store.categories,
D = product.status != "archived", E = category is None,
F = product.category == category, G = group_by == "product",
H = group_by == "warehouse" (sort).
_stock_status: S1 = quantity <= 0, S2 = quantity < min_level,
S3 = max_level > 0, S4 = quantity > max_level.
"B and C", "D and (E or F)" and "S3 and S4" are compound, so each
simple condition is made true and false inside them.

Tools: unittest, coverage.py.
"""
import unittest

from aaa192.test.r3_fixtures import make_product, make_store, statuses
from stock_control.reporting.reports import stock_level_report


def one_product(quantity, max_level=50):
    store = make_store()
    store.products = {"TLS-0001": make_product("TLS-0001", quantity,
                                               max_level=max_level)}
    return store


class TestStockLevelReportConditionTesting(unittest.TestCase):

    # 1. A = T -> ValueError
    def test_a_true(self):
        with self.assertRaises(ValueError):
            stock_level_report(make_store(), "supplier")

    # 2. A = F, B = T, C = T -> ValueError
    def test_b_true_c_true(self):
        with self.assertRaises(ValueError):
            stock_level_report(make_store(), category="Garden")

    # 3. B = T, C = F; F = T for Paint lines, F = F for Tools lines
    def test_b_true_c_false(self):
        lines = stock_level_report(make_store(), category="Paint")
        self.assertEqual(["PNT-0001", "PNT-0002"],
                         [line["sku"] for line in lines])

    # 4. B = F, E = T, D = T and D = F (TLS-0009 archived), G = T
    def test_b_false_e_true(self):
        skus = statuses(stock_level_report(make_store()))
        self.assertNotIn("TLS-0009", skus)
        self.assertEqual(5, len(skus))

    # 5. G = F, H = T -> lines sorted by warehouse then SKU
    def test_g_false_h_true(self):
        lines = stock_level_report(make_store(), "warehouse")
        self.assertEqual([("WH1", "PNT-0002"), ("WH1", "TLS-0002"),
                          ("WH1", "TLS-0003"), ("WH2", "PNT-0001"),
                          ("WH2", "TLS-0003")],
                         [(line["warehouse"], line["sku"]) for line in lines])

    # 6. S1 = T -> out
    def test_s1_true(self):
        self.assertEqual("out", stock_level_report(one_product(0))[0]
                         ["status"])

    # 7. S1 = F, S2 = T -> low
    def test_s1_false_s2_true(self):
        self.assertEqual("low", stock_level_report(one_product(4))[0]
                         ["status"])

    # 8. S2 = F, S3 = T, S4 = T -> overstocked
    def test_s3_true_s4_true(self):
        self.assertEqual("overstocked",
                         stock_level_report(one_product(51))[0]["status"])

    # 9. S3 = T, S4 = F -> in stock
    def test_s3_true_s4_false(self):
        self.assertEqual("in stock",
                         stock_level_report(one_product(50))[0]["status"])

    # 10. S3 = F -> in stock even with a big quantity
    def test_s3_false(self):
        self.assertEqual("in stock",
                         stock_level_report(one_product(500, 0))[0]
                         ["status"])


if __name__ == "__main__":
    unittest.main()
