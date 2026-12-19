"""R3 stock_level_report - black-box: category partition (CP).

Spec r3_stock_level_report.tsl, 21 frames in
r3_stock_level_report.frames.txt (TSLgenerator). One test per frame.
Stock used (min 5, max 50): zero 0, below the minimum 3,
between 20, above the maximum 80. A second product in Paint
shows the category filter.

Tools: TSLgenerator, unittest, coverage.py.
"""
import unittest

from aaa192.test.r3_fixtures import make_product
from stock_control.models import Category, Product, Warehouse
from stock_control.reporting.reports import stock_level_report
from stock_control.store import Store

STOCK = {"zero": (0, "out"), "below": (3, "low"),
         "between": (20, "in stock"), "above": (80, "overstocked")}


def make_store(stock="between", max_level=50, status="active"):
    """TLS-0001 in Tools with the given stock in WH1, and PNT-0001 in
    Paint with 20 in WH1."""
    quantity = STOCK[stock][0]
    store = Store()
    store.categories["Tools"] = Category("Tools")
    store.categories["Paint"] = Category("Paint")
    store.warehouses["WH1"] = Warehouse("WH1", "Main depot")
    store.products["TLS-0001"] = make_product(
        "TLS-0001", quantity, max_level=max_level, status=status,
        stock_by_warehouse={"WH1": quantity})
    store.products["PNT-0001"] = Product(
        "PNT-0001", "Paint", "Paint", 12.0, quantity=20, min_level=5,
        max_level=50, stock_by_warehouse={"WH1": 20})
    return store


class TestStockLevelReportCategoryPartition(unittest.TestCase):

    def check(self, group_by, category, stock):
        lines = stock_level_report(make_store(stock), group_by, category)
        quantity, status = STOCK[stock]
        line = {"sku": "TLS-0001", "name": "TLS-0001",
                "quantity": quantity, "status": status}
        if group_by == "warehouse":
            line = {"warehouse": "WH1", **line}
        self.assertEqual(line, lines[-1])
        self.assertEqual(1 if category else 2, len(lines))

    # Frame 1: other grouping -> ValueError
    def test_frame_1(self):
        with self.assertRaises(ValueError):
            stock_level_report(make_store(), "supplier")

    # Frame 2: unknown category -> ValueError
    def test_frame_2(self):
        with self.assertRaises(ValueError):
            stock_level_report(make_store(), "product", "Garden")

    # Frame 3: no products -> empty report
    def test_frame_3(self):
        self.assertEqual([], stock_level_report(Store()))

    # Frame 4: no maximum set (max 0) -> 80 is still in stock
    def test_frame_4(self):
        lines = stock_level_report(make_store("above", max_level=0))
        self.assertEqual("in stock", lines[-1]["status"])

    # Frame 5: archived product -> left out
    def test_frame_5(self):
        lines = stock_level_report(make_store(status="archived"))
        self.assertEqual(["PNT-0001"], [line["sku"] for line in lines])

    # Frames 6-9: by product, no filter
    def test_frame_6(self):
        self.check("product", None, "zero")

    # CP: frame 7, expected status "low"
    def test_frame_7(self):
        self.check("product", None, "below")

    # CP: frame 8, expected status "in stock"
    def test_frame_8(self):
        self.check("product", None, "between")

    # CP: frame 9, expected status "overstocked"
    def test_frame_9(self):
        self.check("product", None, "above")

    # Frames 10-13: by product, category Tools
    def test_frame_10(self):
        self.check("product", "Tools", "zero")

    # CP: frame 11, expected status "low"
    def test_frame_11(self):
        self.check("product", "Tools", "below")

    # CP: frame 12, expected status "in stock"
    def test_frame_12(self):
        self.check("product", "Tools", "between")

    # CP: frame 13, expected status "overstocked"
    def test_frame_13(self):
        self.check("product", "Tools", "above")

    # Frames 14-17: by warehouse, no filter
    def test_frame_14(self):
        self.check("warehouse", None, "zero")

    # CP: frame 15, expected status "low"
    def test_frame_15(self):
        self.check("warehouse", None, "below")

    # CP: frame 16, expected status "in stock"
    def test_frame_16(self):
        self.check("warehouse", None, "between")

    # CP: frame 17, expected status "overstocked"
    def test_frame_17(self):
        self.check("warehouse", None, "above")

    # Frames 18-21: by warehouse, category Tools
    def test_frame_18(self):
        self.check("warehouse", "Tools", "zero")

    # CP: frame 19, expected status "low"
    def test_frame_19(self):
        self.check("warehouse", "Tools", "below")

    # CP: frame 20, expected status "in stock"
    def test_frame_20(self):
        self.check("warehouse", "Tools", "between")

    # CP: frame 21, expected status "overstocked"
    def test_frame_21(self):
        self.check("warehouse", "Tools", "above")


if __name__ == "__main__":
    unittest.main()
