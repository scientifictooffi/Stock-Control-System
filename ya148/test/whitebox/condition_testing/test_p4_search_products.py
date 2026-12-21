"""P4 search_products - white-box: condition testing (Lecture 9).

Tools: unittest, coverage.py.
"""
import unittest

from stock_control.models import Category, Product
from stock_control.products.search import search_products
from stock_control.store import Store


def make_store():
    store = Store()
    store.categories["Plumbing"] = Category("Plumbing")
    store.categories["Tools"] = Category("Tools")
    store.products["PIP-0001"] = Product("PIP-0001", "Copper pipe",
                                         "Plumbing", 8.5, 4.0, 40,
                                         min_level=5)
    store.products["TAP-0001"] = Product("TAP-0001", "Brass tap",
                                         "Plumbing", 12.0, 6.0, 3,
                                         min_level=5)
    store.products["DRL-0001"] = Product("DRL-0001", "Cordless drill",
                                         "Tools", 89.0, 55.0, 0,
                                         min_level=1)
    store.products["CUT-0001"] = Product("CUT-0001", "Pipe cutter",
                                         "Tools", 15.0, 7.0, 10,
                                         min_level=5)
    store.products["OLD-0001"] = Product("OLD-0001", "Old pipe valve",
                                         "Plumbing", 3.0, 1.0, 9,
                                         status="archived")
    return store


def names(products):
    return [product.name for product in products]


class TestSearchProductsConditions(unittest.TestCase):

    # not isinstance(name, str): (1) -> T, ("pipe") -> F
    def test_name_not_text(self):
        with self.assertRaises(ValueError):
            search_products(make_store(), 1)

    def test_name_text(self):
        self.assertEqual(["Copper pipe", "Pipe cutter"],
                         names(search_products(make_store(), "pipe")))

    # category is not None and category not in store.categories
    # (A = category given, B = category does not exist)
    # (T, T) -> rejected
    # (T, F) -> accepted
    # (F, -) -> no category filter, B is not looked at
    def test_category_given_missing_tt(self):
        with self.assertRaises(ValueError):
            search_products(make_store(), category="Zoo")

    def test_category_given_exists_tf(self):
        self.assertEqual(["Cordless drill", "Pipe cutter"],
                         names(search_products(make_store(),
                                               category="Tools")))

    def test_category_not_given_f(self):
        self.assertEqual(4, len(search_products(make_store())))

    # min_price is not None and min_price < 0
    # (A = min given, B = min negative)
    # (T, T) -> rejected, (T, F) -> accepted, (F, -) -> accepted
    def test_min_price_negative_tt(self):
        with self.assertRaises(ValueError):
            search_products(make_store(), min_price=-1)

    def test_min_price_zero_tf(self):
        self.assertEqual(4, len(search_products(make_store(), min_price=0)))

    def test_min_price_not_given_f(self):
        self.assertEqual(4, len(search_products(make_store())))

    # max_price is not None and max_price < 0
    # (A = max given, B = max negative)
    # (T, T) -> rejected, (T, F) -> accepted, (F, -) -> accepted
    def test_max_price_negative_tt(self):
        with self.assertRaises(ValueError):
            search_products(make_store(), max_price=-1)

    def test_max_price_zero_tf(self):
        with self.assertRaises(LookupError):
            search_products(make_store(), max_price=0)

    def test_max_price_not_given_f(self):
        self.assertEqual(4, len(search_products(make_store())))

    # min_price is not None and max_price is not None and min_price > max_price
    # (A = min given, B = max given, C = min > max)
    # (T, T, T) -> rejected
    # (T, T, F) -> accepted, min below max
    # (T, T, F) -> accepted, min equal to max
    # (T, F, -) -> accepted, only min given, C is not looked at
    # (F, -, -) -> accepted, no min, B and C are not looked at
    def test_min_above_max_ttt(self):
        with self.assertRaises(ValueError):
            search_products(make_store(), min_price=9, max_price=1)

    def test_min_below_max_ttf(self):
        self.assertEqual(["Brass tap", "Copper pipe"],
                         names(search_products(make_store(), min_price=8,
                                               max_price=12)))

    def test_min_equal_to_max_ttf(self):
        self.assertEqual(["Brass tap"],
                         names(search_products(make_store(), min_price=12,
                                               max_price=12)))

    def test_only_min_given_tf(self):
        self.assertEqual(["Cordless drill"],
                         names(search_products(make_store(), min_price=20)))

    def test_only_max_given_ft(self):
        self.assertEqual(["Copper pipe"],
                         names(search_products(make_store(), max_price=10)))

    # availability is not None and availability not in AVAILABILITY
    # (A = availability given, B = not a known value)
    # (T, T) -> rejected, (T, F) -> accepted, (F, -) -> accepted
    def test_availability_unknown_tt(self):
        with self.assertRaises(ValueError):
            search_products(make_store(), availability="bad")

    def test_availability_known_tf(self):
        self.assertEqual(["Cordless drill"],
                         names(search_products(make_store(),
                                               availability="out")))

    def test_availability_not_given_f(self):
        self.assertEqual(4, len(search_products(make_store())))

    # product.status == "archived": (archived) -> T, (active) -> F
    def test_archived_product_skipped(self):
        self.assertNotIn("Old pipe valve",
                         names(search_products(make_store(), "pipe")))

    def test_active_product_kept(self):
        self.assertIn("Copper pipe",
                      names(search_products(make_store(), "pipe")))

    # needle and needle not in product.name.lower()
    # (A = needle is not empty, B = needle is not in the name)
    # (T, T) -> product skipped
    # (T, F) -> product kept
    # (F, -) -> empty search, every active product kept
    def test_needle_missing_from_name_tt(self):
        self.assertNotIn("Brass tap",
                         names(search_products(make_store(), "pipe")))

    def test_needle_in_name_tf(self):
        self.assertIn("Copper pipe",
                      names(search_products(make_store(), "PIPE")))

    def test_needle_empty_f(self):
        self.assertEqual(4, len(search_products(make_store(), "   ")))

    # category is not None and product.category != category
    # (A = category given, B = product is in another category)
    # (T, T) -> skipped, (T, F) -> kept, (F, -) -> kept
    def test_product_in_other_category_tt(self):
        self.assertNotIn("Brass tap",
                         names(search_products(make_store(),
                                               category="Tools")))

    def test_product_in_same_category_tf(self):
        self.assertIn("Brass tap",
                      names(search_products(make_store(),
                                            category="Plumbing")))

    # min_price is not None and product.price < min_price
    # (A = min given, B = price below min)
    # (T, T) -> skipped, (T, F) -> kept (price equal to min), (F, -) -> kept
    def test_price_below_min_tt(self):
        self.assertNotIn("Copper pipe",
                         names(search_products(make_store(), min_price=10)))

    def test_price_equal_to_min_tf(self):
        self.assertIn("Copper pipe",
                      names(search_products(make_store(), min_price=8.5)))

    # max_price is not None and product.price > max_price
    # (A = max given, B = price above max)
    # (T, T) -> skipped, (T, F) -> kept (price equal to max), (F, -) -> kept
    def test_price_above_max_tt(self):
        self.assertNotIn("Cordless drill",
                         names(search_products(make_store(), max_price=20)))

    def test_price_equal_to_max_tf(self):
        self.assertIn("Pipe cutter",
                      names(search_products(make_store(), max_price=15)))

    # availability is not None and _availability(product) != availability
    # (A = availability given, B = product has another availability)
    # (T, T) -> skipped
    # (T, F) -> kept
    # (F, -) -> kept, _availability is not even called
    def test_other_availability_tt(self):
        self.assertNotIn("Brass tap",
                         names(search_products(make_store(),
                                               availability="in_stock")))

    def test_same_availability_tf(self):
        self.assertEqual(["Brass tap"],
                         names(search_products(make_store(),
                                               availability="low")))

    def test_availability_filter_off_f(self):
        self.assertIn("Brass tap", names(search_products(make_store())))

    # quantity <= 0 (in _availability): (0) -> T, (-1) -> T, (1) -> F
    def test_quantity_zero_is_out(self):
        self.assertEqual(["Cordless drill"],
                         names(search_products(make_store(),
                                               availability="out")))

    def test_quantity_negative_is_out(self):
        store = make_store()
        store.products["DRL-0001"].quantity = -1
        self.assertEqual(["Cordless drill"],
                         names(search_products(store, availability="out")))

    def test_quantity_one_is_not_out(self):
        store = make_store()
        store.products["DRL-0001"].quantity = 1
        self.assertIn("Cordless drill",
                      names(search_products(store,
                                            availability="in_stock")))

    # quantity < min_level: (4 < 5) -> T, (5 < 5) -> F
    def test_quantity_below_min_level_is_low(self):
        store = make_store()
        store.products["TAP-0001"].quantity = 4
        self.assertEqual(["Brass tap"],
                         names(search_products(store, availability="low")))

    def test_quantity_equal_to_min_level_is_in_stock(self):
        store = make_store()
        store.products["TAP-0001"].quantity = 5
        self.assertIn("Brass tap",
                      names(search_products(store,
                                            availability="in_stock")))

    # not found: (no match) -> T, (match) -> F
    def test_nothing_found(self):
        with self.assertRaises(LookupError):
            search_products(make_store(), "zzz")
