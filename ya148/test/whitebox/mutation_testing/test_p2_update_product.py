"""P2 update_product - white-box: mutation testing (Lecture 10).

Tools: unittest and the local mutation runner. Mutant IDs match README_p2.md.
"""
import unittest

from stock_control.models import Category, Movement, Product
from stock_control.products.catalogue import update_product
from stock_control.store import Store
from ya148.test.p2_orders import add_order


def make_store():
    store = Store()
    store.categories["Plumbing"] = Category("Plumbing")
    store.categories["Tools"] = Category("Tools")
    store.products["PIP-0001"] = Product("PIP-0001", "Copper pipe",
                                         "Plumbing", 4.5, 2.0, 10)
    store.products["TAP-0001"] = Product("TAP-0001", "Brass tap",
                                         "Plumbing", 12.0, 6.0, 3)
    store.products["OLD-0001"] = Product("OLD-0001", "Old valve",
                                         "Plumbing", 3.0, status="archived")
    store.movements.append(Movement("MV-1", "PIP-0001", "receive", 10,
                                    "Main", "2026-11-03"))
    return store


class TestUpdateProductMutants(unittest.TestCase):

    def test_m13_missing_open_order_guard(self):
        store = make_store()
        add_order(store)
        with self.assertRaisesRegex(ValueError, "open purchase order"):
            update_product(store, "TAP-0001", {"sku": "TAP-0002"})

    # Mutant 1: `sku not in store.products` to `sku in store.products`
    def test_m1_missing_product(self):
        with self.assertRaisesRegex(ValueError, "does not exist"):
            update_product(make_store(), "NOP-0000", {"price": 5.0})

    # Mutant 2: `product.status == "archived"` to `"active"`
    def test_m2_archived_product(self):
        with self.assertRaisesRegex(ValueError, "archived"):
            update_product(make_store(), "OLD-0001", {"price": 5.0})

    # Mutant 3: `not changes` to `changes`
    def test_m3_no_changes(self):
        with self.assertRaisesRegex(ValueError, "no changes"):
            update_product(make_store(), "TAP-0001", {})

    # Mutant 4: `field not in EDITABLE_FIELDS` to `field in EDITABLE_FIELDS`
    def test_m4_field_not_editable(self):
        with self.assertRaisesRegex(ValueError, "cannot be edited"):
            update_product(make_store(), "TAP-0001", {"quantity": 5})

    # Mutant 5: `_has_stock_history(...)` to `not _has_stock_history(...)`
    def test_m5_sku_with_history(self):
        with self.assertRaisesRegex(ValueError, "stock history"):
            update_product(make_store(), "PIP-0001", {"sku": "PIP-0002"})
        product = update_product(make_store(), "TAP-0001",
                                 {"sku": "TAP-0002"})
        self.assertEqual("TAP-0002", product.sku)

    # Mutant 6: `value in store.products` to `value not in store.products`
    def test_m6_new_sku_already_used(self):
        with self.assertRaisesRegex(ValueError, "already exists"):
            update_product(make_store(), "TAP-0001", {"sku": "OLD-0001"})

    # Mutant 7: `return value.strip()` to `return value`
    def test_m7_name_is_stripped(self):
        product = update_product(make_store(), "TAP-0001",
                                 {"name": "  Gold tap  "})
        self.assertEqual("Gold tap", product.name)

    # Mutant 8: `value not in store.categories` to `value in`
    def test_m8_unknown_category(self):
        with self.assertRaisesRegex(ValueError, "does not exist"):
            update_product(make_store(), "TAP-0001", {"category": "Garden"})

    # Mutant 9: `value <= 0` to `value < 0`
    def test_m9_price_zero(self):
        with self.assertRaisesRegex(ValueError, "price must be more"):
            update_product(make_store(), "TAP-0001", {"price": 0})

    # Mutant 10: `value < 0` to `value <= 0`
    def test_m10_cost_zero_allowed(self):
        product = update_product(make_store(), "TAP-0001", {"cost": 0})
        self.assertEqual(0, product.cost)

    # Mutant 11: `"sku" in cleaned` to `"sku" not in cleaned`
    def test_m11_new_key_added(self):
        store = make_store()
        update_product(store, "TAP-0001", {"sku": "TAP-0002"})
        self.assertIn("TAP-0002", store.products)

    # Mutant 12: `del store.products[sku]` to `pass`
    def test_m12_old_key_removed(self):
        store = make_store()
        update_product(store, "TAP-0001", {"sku": "TAP-0002"})
        self.assertNotIn("TAP-0001", store.products)
