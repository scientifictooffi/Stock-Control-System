"""P1 add_product - white-box: mutation testing (Lecture 10).

One test per hand-checked mutant in README_p1.md, each test fails when
its mutant is applied. Tools: unittest, mutmut commands in the README.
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


class TestAddProductMutants(unittest.TestCase):

    # Mutant 1: `not isinstance(sku, str)` to `isinstance(sku, str)`
    def test_m1_sku_type_check(self):
        product = add_product(make_store(), "TAP-0001", "Tap", "Plumbing", 1.0)
        self.assertEqual("TAP-0001", product.sku)
        with self.assertRaisesRegex(ValueError, "invalid SKU"):
            add_product(make_store(), 5, "Tap", "Plumbing", 1.0)

    # Mutant 2: `sku in store.products` to `sku not in store.products`
    def test_m2_duplicate_sku(self):
        with self.assertRaisesRegex(ValueError, "already exists"):
            add_product(make_store(), "PIP-0001", "Tap", "Plumbing", 1.0)

    # Mutant 3: `name.strip() == ""` to `name.strip() == " "`
    def test_m3_blank_name(self):
        with self.assertRaisesRegex(ValueError, "name is required"):
            add_product(make_store(), "TAP-0001", "   ", "Plumbing", 1.0)

    # Mutant 4: `not isinstance(name, str) or` to `and`
    def test_m4_name_not_text(self):
        with self.assertRaisesRegex(ValueError, "name is required"):
            add_product(make_store(), "TAP-0001", 5, "Plumbing", 1.0)

    # Mutant 5: `price <= 0` to `price < 0`
    def test_m5_price_zero(self):
        with self.assertRaisesRegex(ValueError, "price must be more"):
            add_product(make_store(), "TAP-0001", "Tap", "Plumbing", 0)

    # Mutant 6: `quantity < 0` to `quantity <= 0`
    def test_m6_quantity_zero_allowed(self):
        product = add_product(make_store(), "TAP-0001", "Tap", "Plumbing",
                              1.0, quantity=0)
        self.assertEqual(0, product.quantity)

    # Mutant 7: `category not in store.categories` to `in`
    def test_m7_unknown_category(self):
        with self.assertRaisesRegex(ValueError, "does not exist"):
            add_product(make_store(), "TAP-0001", "Tap", "Garden", 1.0)

    # Mutant 8: `name=name.strip()` to `name=name`
    def test_m8_name_is_stripped(self):
        product = add_product(make_store(), "TAP-0001", "  Tap  ",
                              "Plumbing", 1.0)
        self.assertEqual("Tap", product.name)

    # Mutant 9: `cost=cost` to `cost=0.0`
    def test_m9_cost_is_kept(self):
        product = add_product(make_store(), "TAP-0001", "Tap", "Plumbing",
                              5.0, cost=2.5)
        self.assertEqual(2.5, product.cost)

    # Mutant 10: `quantity=quantity` to `quantity=0`
    def test_m10_quantity_is_kept(self):
        product = add_product(make_store(), "TAP-0001", "Tap", "Plumbing",
                              5.0, quantity=7)
        self.assertEqual(7, product.quantity)

    # Mutant 11: `store.products[sku] = product` to `pass`
    def test_m11_product_is_stored(self):
        store = make_store()
        product = add_product(store, "TAP-0001", "Tap", "Plumbing", 1.0)
        self.assertIs(product, store.products["TAP-0001"])

    # Mutant 12: `[0-9]{4}` to `[0-9]{3}` in `SKU_PATTERN`
    def test_m12_three_digit_sku(self):
        with self.assertRaisesRegex(ValueError, "invalid SKU"):
            add_product(make_store(), "TAP-001", "Tap", "Plumbing", 1.0)

    # Mutant 13: `^[A-Z]` to `[A-Z]` in `SKU_PATTERN`
    # Equivalent mutant: re.match only looks at the start of the string, so
    # this test passes with and without the `^`. It only documents that.
    def test_m13_equivalent_leading_text(self):
        with self.assertRaisesRegex(ValueError, "invalid SKU"):
            add_product(make_store(), "1TAP-0001", "Tap", "Plumbing", 1.0)
