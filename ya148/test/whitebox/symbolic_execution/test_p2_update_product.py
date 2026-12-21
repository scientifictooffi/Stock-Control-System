"""P2 update_product - white-box: symbolic execution (Lecture 11, research).

Tools: unittest, coverage.py; tree and path conditions in docs/research.
"""
import unittest

from stock_control.models import Category, Movement, Product
from stock_control.products.catalogue import (
    _check_change, _has_stock_history, update_product)
from stock_control.store import Store
from ya148.test.p2_orders import add_order


def make_store():
    store = Store()
    store.categories["Plumbing"] = Category("Plumbing")
    store.categories["Tools"] = Category("Tools")
    store.products["PIP-0001"] = Product("PIP-0001", "Copper pipe",
                                         "Plumbing", 4.5, 2.0, 10)
    store.products["TAP-0001"] = Product("TAP-0001", "Brass tap",
                                         "Plumbing", 12.0)
    store.products["OLD-0001"] = Product("OLD-0001", "Old valve",
                                         "Plumbing", 3.0, status="archived")
    store.movements.append(Movement("MV-1", "PIP-0001", "receipt", 10,
                                    "Main", "2026-11-03"))
    return store


class TestUpdateProductSymbolicExecution(unittest.TestCase):

    def test_leaf_5b_open_order_without_history(self):
        # SKU exists, active, editable, no movement, open order contains SKU.
        store = make_store()
        add_order(store)
        with self.assertRaisesRegex(ValueError, "open purchase order"):
            update_product(store, "TAP-0001", {"sku": "NEW-0001"})

    def test_leaf_1_sku_not_in_products(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "NOP-0000", {"name": "x"})

    def test_leaf_2_status_archived(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "OLD-0001", {"name": "x"})

    def test_leaf_3_changes_empty(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {})

    def test_leaf_4_field_not_editable(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {"box_size": 2})

    def test_leaf_5_sku_and_history(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "PIP-0001", {"sku": "PIP-0002"})

    def test_leaf_6_sku_and_not_valid(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {"sku": "TAP-1"})

    def test_leaf_7_sku_and_in_products(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {"sku": "PIP-0001"})

    def test_leaf_8_sku_valid_new(self):
        product = update_product(make_store(), "TAP-0001",
                                 {"sku": "TAP-0003"})
        self.assertEqual("TAP-0003", product.sku)

    def test_leaf_9_name_blank(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {"name": "\t"})

    def test_leaf_10_name_ok(self):
        product = update_product(make_store(), "TAP-0001", {"name": "N"})
        self.assertEqual("N", product.name)

    def test_leaf_11_category_unknown(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {"category": "Z"})

    def test_leaf_12_category_ok(self):
        product = update_product(make_store(), "TAP-0001",
                                 {"category": "Tools"})
        self.assertEqual("Tools", product.category)

    def test_leaf_13_price_le_zero(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {"price": -3})

    def test_leaf_14_price_gt_zero(self):
        product = update_product(make_store(), "TAP-0001", {"price": 3})
        self.assertEqual(3, product.price)

    def test_leaf_15_cost_lt_zero(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {"cost": -3})

    def test_leaf_16_cost_ge_zero(self):
        product = update_product(make_store(), "TAP-0001", {"cost": 0})
        self.assertEqual(0, product.cost)


class TestHasStockHistorySymbolic(unittest.TestCase):

    def test_leaf_1_no_movements(self):
        # PC: MOVEMENTS is empty
        store = make_store()
        store.movements.clear()
        self.assertFalse(_has_stock_history(store, "PIP-0001"))

    def test_leaf_2_movement_has_sku(self):
        # PC: MOVEMENTS[0].sku == SKU
        self.assertTrue(_has_stock_history(make_store(), "PIP-0001"))

    def test_leaf_3_movement_has_other_sku(self):
        # PC: MOVEMENTS non-empty and no movement.sku == SKU
        self.assertFalse(_has_stock_history(make_store(), "TAP-0001"))


class TestCheckChangeSymbolic(unittest.TestCase):

    def test_leaf_1b_no_history_open_order(self):
        # The replacement is valid and unused. Only the order blocks it.
        store = make_store()
        add_order(store)
        with self.assertRaisesRegex(ValueError, "open purchase order"):
            _check_change(store, store.products["TAP-0001"], "sku", "NEW-0001")

    def check(self, sku, field, value):
        store = make_store()
        return _check_change(store, store.products[sku], field, value)

    def test_leaf_1_sku_has_history(self):
        # PC: FIELD == "sku" and history(product.sku)
        with self.assertRaises(ValueError):
            self.check("PIP-0001", "sku", "NEW-0001")

    def test_leaf_2_sku_bad_format(self):
        # PC: FIELD == "sku" and !history and !valid(VALUE)
        with self.assertRaises(ValueError):
            self.check("TAP-0001", "sku", "tap2")

    def test_leaf_3_sku_already_used(self):
        # PC: FIELD == "sku" and !history and valid(VALUE) and
        #     VALUE in PRODUCTS
        with self.assertRaises(ValueError):
            self.check("TAP-0001", "sku", "PIP-0001")

    def test_leaf_4_sku_ok(self):
        # PC: FIELD == "sku" and !history and valid(VALUE) and
        #     VALUE not in PRODUCTS
        self.assertEqual("NEW-0001", self.check("TAP-0001", "sku",
                                                "NEW-0001"))

    def test_leaf_5_name_blank(self):
        # PC: FIELD == "name" and strip(VALUE) == ""
        with self.assertRaises(ValueError):
            self.check("TAP-0001", "name", "   ")

    def test_leaf_6_name_ok(self):
        # PC: FIELD == "name" and isinstance(VALUE, str) and
        #     strip(VALUE) != ""
        self.assertEqual("Tap", self.check("TAP-0001", "name", " Tap "))

    def test_leaf_7_category_unknown(self):
        # PC: FIELD == "category" and VALUE not in CATEGORIES
        with self.assertRaises(ValueError):
            self.check("TAP-0001", "category", "Garden")

    def test_leaf_8_category_ok(self):
        # PC: FIELD == "category" and VALUE in CATEGORIES
        self.assertEqual("Tools", self.check("TAP-0001", "category",
                                             "Tools"))

    def test_leaf_9_price_not_positive(self):
        # PC: FIELD == "price" and VALUE <= 0
        with self.assertRaises(ValueError):
            self.check("TAP-0001", "price", 0)

    def test_leaf_10_price_ok(self):
        # PC: FIELD == "price" and VALUE > 0
        self.assertEqual(9.0, self.check("TAP-0001", "price", 9.0))

    def test_leaf_11_cost_negative(self):
        # PC: FIELD not in (sku, name, category, price) and VALUE < 0
        with self.assertRaises(ValueError):
            self.check("TAP-0001", "cost", -1.0)

    def test_leaf_12_cost_ok(self):
        # PC: FIELD not in (sku, name, category, price) and VALUE >= 0
        self.assertEqual(0, self.check("TAP-0001", "cost", 0))


if __name__ == "__main__":
    unittest.main()
