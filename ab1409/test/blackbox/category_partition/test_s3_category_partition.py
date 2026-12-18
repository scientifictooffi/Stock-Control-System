import unittest
from ab1409.test.s1_s3_category_fixtures import make_order_store
from stock_control.purchasing.orders import create_purchase_order


class TestS3Categories(unittest.TestCase):
    def test_valid_order_and_vat(self):
        store = make_order_store()
        order = create_purchase_order(store, "SUP3", [("SKU1", 1)], "2026-12-18")
        self.assertEqual(order.po_id, "PO0001")
        self.assertEqual(order.status, "draft")
        self.assertEqual(order.total_ex_vat, 12.5)
        self.assertEqual(order.total_inc_vat, 15.0)

    def test_supplier_and_empty_lines(self):
        with self.assertRaises(KeyError):
            create_purchase_order(make_order_store(), "MISSING", [("SKU1", 1)], "2026-12-18")
        with self.assertRaises(ValueError):
            create_purchase_order(make_order_store(), "SUP2", [("SKU1", 1)], "2026-12-18")
        with self.assertRaises(ValueError):
            create_purchase_order(make_order_store(), "SUP3", [], "2026-12-18")

    def test_malformed_unsold_and_duplicate_lines(self):
        cases = [[("SKU1",)], ["SKU1"], [("SKU1", 1), ("SKU1", 2)], [("SKU1", 1), ("SKU2", 1)]]
        for lines in cases:
            with self.subTest(lines=lines), self.assertRaises(ValueError):
                create_purchase_order(make_order_store(), "SUP1", lines, "2026-12-18")

    def test_quantity_partitions(self):
        for quantity in (0, -1, 1.5, True):
            with self.subTest(quantity=quantity), self.assertRaises(ValueError):
                create_purchase_order(make_order_store(), "SUP3", [("SKU1", quantity)], "2026-12-18")

    def test_date_partitions(self):
        for date in ("18-12-2026", "20261218", "2026-02-30", None):
            with self.subTest(date=date), self.assertRaises(ValueError):
                create_purchase_order(make_order_store(), "SUP3", [("SKU1", 1)], date)

    def test_minimum_order_boundary(self):
        order = create_purchase_order(make_order_store(), "SUP3", [("SKU2", 2)], "2026-12-18")
        self.assertEqual(order.total_ex_vat, 10.0)
        store = make_order_store()
        with self.assertRaises(ValueError):
            create_purchase_order(store, "SUP3", [("SKU2", 1)], "2026-12-18")
        self.assertEqual(store.purchase_orders, {})


if __name__ == "__main__":
    unittest.main()
