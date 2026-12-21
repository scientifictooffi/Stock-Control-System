"""P2 update_product - white-box: condition testing (Lecture 9).

Tools: unittest, coverage.py.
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
                                         "Plumbing", 12.0)
    store.products["OLD-0001"] = Product("OLD-0001", "Old valve",
                                         "Plumbing", 3.0, status="archived")
    store.movements.append(Movement("MV-1", "PIP-0001", "receipt", 10,
                                    "Main", "2026-11-03"))
    return store


class TestUpdateProductConditions(unittest.TestCase):

    def test_open_order_restricts_only_the_sku_field(self):
        store = make_store()
        add_order(store)
        product = update_product(store, "TAP-0001", {"name": "New tap"})
        self.assertEqual("New tap", product.name)
        with self.assertRaisesRegex(ValueError, "open purchase order"):
            update_product(store, "TAP-0001", {"sku": "TAP-0002"})

    # sku not in store.products: ("NOP-0000") -> T, ("TAP-0001") -> F
    def test_product_missing(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "NOP-0000", {"name": "x"})

    def test_product_exists(self):
        self.assertEqual("x",
                         update_product(make_store(), "TAP-0001",
                                        {"name": "x"}).name)

    # product.status == "archived": (archived) -> T, (active) -> F
    def test_product_archived(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "OLD-0001", {"name": "x"})

    def test_product_active(self):
        self.assertEqual("active",
                         update_product(make_store(), "TAP-0001",
                                        {"name": "x"}).status)

    # not changes: ({}) -> T, ({"name": "x"}) -> F
    def test_changes_empty(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {})

    def test_changes_given(self):
        self.assertEqual(9.0,
                         update_product(make_store(), "TAP-0001",
                                        {"price": 9.0}).price)

    # field not in EDITABLE_FIELDS: ("status") -> T, ("price") -> F
    def test_field_not_editable(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {"status": "x"})

    def test_field_editable(self):
        self.assertEqual("Tools",
                         update_product(make_store(), "TAP-0001",
                                        {"category": "Tools"}).category)

    # field == "sku" and _has_stock_history: PIP-0001 has a movement
    # (A = field is sku, B = product has history)
    # (T, T) -> rejected
    # (T, F) -> goes on to the format check
    # (F, -) -> history is not looked at, other field is checked
    def test_sku_with_history_tt(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "PIP-0001", {"sku": "NEW-0001"})

    def test_sku_without_history_tf(self):
        self.assertEqual("NEW-0001",
                         update_product(make_store(), "TAP-0001",
                                        {"sku": "NEW-0001"}).sku)

    def test_other_field_with_history_f(self):
        self.assertEqual("Pipe",
                         update_product(make_store(), "PIP-0001",
                                        {"name": "Pipe"}).name)

    # not _is_valid_sku(value): ("bad") -> T, ("NEW-0001") -> F
    def test_new_sku_bad_format(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {"sku": "bad"})

    def test_new_sku_good_format(self):
        self.assertIn("NEW-0001",
                      [update_product(make_store(), "TAP-0001",
                                      {"sku": "NEW-0001"}).sku])

    # value in store.products (new sku): ("PIP-0001") -> T, ("NEW-0001") -> F
    def test_new_sku_already_used(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {"sku": "PIP-0001"})

    def test_new_sku_moves_product_in_store(self):
        store = make_store()
        update_product(store, "TAP-0001", {"sku": "NEW-0001"})
        self.assertNotIn("TAP-0001", store.products)
        self.assertIn("NEW-0001", store.products)

    # not isinstance(value, str) or value.strip() == "" (field name)
    # (A = value is not text, B = value is blank)
    # (T, -) -> rejected, B is not looked at
    # (F, T) -> rejected
    # (F, F) -> accepted and trimmed
    # (T, T) cannot happen, a value that is not text has no strip()
    def test_name_not_text_tx(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {"name": 5})

    def test_name_blank_ft(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {"name": "  "})

    def test_name_filled_ff(self):
        self.assertEqual("Mixer tap",
                         update_product(make_store(), "TAP-0001",
                                        {"name": " Mixer tap "}).name)

    # value not in store.categories: ("Zoo") -> T, ("Tools") -> F
    def test_category_missing(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {"category": "Zoo"})

    # value <= 0 (price): (0) -> T, (-1) -> T, (0.01) -> F
    def test_price_zero(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {"price": 0})

    def test_price_negative(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {"price": -1})

    def test_price_just_above_zero(self):
        self.assertEqual(0.01,
                         update_product(make_store(), "TAP-0001",
                                        {"price": 0.01}).price)

    # value < 0 (cost): (-1) -> T, (0) -> F
    def test_cost_negative(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "TAP-0001", {"cost": -1})

    def test_cost_zero(self):
        self.assertEqual(0,
                         update_product(make_store(), "TAP-0001",
                                        {"cost": 0}).cost)

    # "sku" in cleaned: (sku changed) -> T, (name changed) -> F
    def test_sku_in_cleaned_rekeys_store(self):
        store = make_store()
        update_product(store, "TAP-0001", {"sku": "NEW-0001"})
        self.assertEqual(3, len(store.products))
        self.assertIn("NEW-0001", store.products)

    def test_sku_not_in_cleaned_keeps_key(self):
        store = make_store()
        update_product(store, "TAP-0001", {"name": "x"})
        self.assertIn("TAP-0001", store.products)
