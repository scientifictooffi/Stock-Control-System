"""P1 add_product - white-box: condition testing (Lecture 9).

Tools: unittest, coverage.py.
"""
import unittest

from stock_control.models import Category, Product
from stock_control.products.catalogue import add_product
from stock_control.store import Store


def make_store():
    store = Store()
    store.categories["Plumbing"] = Category("Plumbing")
    store.products["PIP-0001"] = Product("PIP-0001", "Pipe", "Plumbing", 4.5)
    return store


class TestAddProductConditions(unittest.TestCase):

    # not isinstance(sku, str) (in _is_valid_sku): (5) -> T, ("TAP-0001") -> F
    def test_sku_not_a_string(self):
        with self.assertRaises(ValueError):
            add_product(make_store(), 5, "Tap", "Plumbing", 1.0)

    def test_sku_is_a_string(self):
        self.assertEqual("TAP-0001",
                         add_product(make_store(), "TAP-0001", "Tap",
                                     "Plumbing", 1.0).sku)

    # SKU_PATTERN.fullmatch(sku) is not None: ("TAP-") -> F, ("TAP-0001") -> T
    def test_sku_pattern_does_not_match(self):
        with self.assertRaises(ValueError):
            add_product(make_store(), "TAP-", "Tap", "Plumbing", 1.0)

    def test_sku_pattern_matches(self):
        self.assertIn("TAP-0001",
                      [add_product(make_store(), "TAP-0001", "Tap",
                                   "Plumbing", 1.0).sku])

    # sku in store.products: ("PIP-0001") -> T, ("TAP-0001") -> F
    def test_sku_already_used(self):
        with self.assertRaises(ValueError):
            add_product(make_store(), "PIP-0001", "Tap", "Plumbing", 1.0)

    def test_sku_not_used(self):
        store = make_store()
        add_product(store, "TAP-0001", "Tap", "Plumbing", 1.0)
        self.assertEqual(2, len(store.products))

    # not isinstance(name, str) or name.strip() == ""
    # (A = name is not text, B = name is blank)
    # (T, -) -> rejected, B is not looked at
    # (F, T) -> rejected
    # (F, F) -> accepted
    # (T, T) cannot happen, a value that is not text has no strip()
    def test_name_not_text_tx(self):
        with self.assertRaises(ValueError):
            add_product(make_store(), "TAP-0001", None, "Plumbing", 1.0)

    def test_name_blank_ft(self):
        with self.assertRaises(ValueError):
            add_product(make_store(), "TAP-0001", "   ", "Plumbing", 1.0)

    def test_name_filled_ff(self):
        self.assertEqual("Tap",
                         add_product(make_store(), "TAP-0001", " Tap ",
                                     "Plumbing", 1.0).name)

    # price <= 0: (0) -> T, (-1) -> T, (0.01) -> F
    def test_price_zero(self):
        with self.assertRaises(ValueError):
            add_product(make_store(), "TAP-0001", "Tap", "Plumbing", 0)

    def test_price_negative(self):
        with self.assertRaises(ValueError):
            add_product(make_store(), "TAP-0001", "Tap", "Plumbing", -1)

    def test_price_just_above_zero(self):
        self.assertEqual(0.01,
                         add_product(make_store(), "TAP-0001", "Tap",
                                     "Plumbing", 0.01).price)

    # quantity < 0: (-1) -> T, (0) -> F
    def test_quantity_minus_one(self):
        with self.assertRaises(ValueError):
            add_product(make_store(), "TAP-0001", "Tap", "Plumbing", 1.0, -1)

    def test_quantity_zero(self):
        self.assertEqual(0,
                         add_product(make_store(), "TAP-0001", "Tap",
                                     "Plumbing", 1.0, 0).quantity)

    # category not in store.categories: ("Zoo") -> T, ("Plumbing") -> F
    def test_category_missing(self):
        with self.assertRaises(ValueError):
            add_product(make_store(), "TAP-0001", "Tap", "Zoo", 1.0)

    def test_category_exists(self):
        self.assertEqual("Plumbing",
                         add_product(make_store(), "TAP-0001", "Tap",
                                     "Plumbing", 1.0).category)
