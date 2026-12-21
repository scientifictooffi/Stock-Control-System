"""P1-P9 menu wrappers in main.py - white-box: branch coverage
(Lecture 10, coverage.py).

Tools: unittest, unittest.mock, coverage.py.
"""
# input() is replaced with patch, see
# https://docs.python.org/3/library/unittest.mock.html#patch
import unittest
from unittest.mock import patch

import main
from stock_control.models import Category, Product
from stock_control.store import Store


def make_store():
    store = Store()
    store.categories["Plumbing"] = Category("Plumbing")
    store.products["PIP-0001"] = Product("PIP-0001", "Copper pipe",
                                         "Plumbing", 4.5, 2.0, 20,
                                         box_size=10)
    store.products["TAP-0002"] = Product("TAP-0002", "Brass tap",
                                         "Plumbing", 12.0, 5.0, 0)
    return store


def answers(*values):
    return patch("builtins.input", side_effect=list(values))


class TestAskBranches(unittest.TestCase):

    def test_empty_with_default_returns_default(self):
        # raw == "" and default is not None: the default is returned
        with answers(""):
            self.assertEqual(7, main.ask("Qty", int, 7))

    def test_value_given_with_default_is_cast(self):
        # raw != "": the default is skipped and the answer is cast
        with answers("3"):
            self.assertEqual(3, main.ask("Qty", int, 7))

    def test_empty_without_default_is_cast(self):
        # raw == "" but default is None: falls through to cast("")
        with answers(""):
            self.assertEqual("", main.ask("Name"))

    def test_empty_without_default_bad_cast_raises(self):
        # same branch as above, int("") raises ValueError
        with answers(""):
            with self.assertRaises(ValueError):
                main.ask("Qty", int)


class TestP1Branches(unittest.TestCase):

    def test_optional_answers_blank_use_defaults(self):
        # both ask() calls with a default take the default branch
        store = make_store()
        with answers("NEW-0001", "Elbow", "Plumbing", "3.0", "", ""):
            product = main.p1_add_product(store)
        self.assertEqual(0, product.quantity)
        self.assertEqual(0.0, product.cost)

    def test_optional_answers_given_are_cast(self):
        # both ask() calls with a default take the cast branch
        store = make_store()
        with answers("NEW-0001", "Elbow", "Plumbing", "3.0", "8", "1.5"):
            product = main.p1_add_product(store)
        self.assertEqual(8, product.quantity)
        self.assertEqual(1.5, product.cost)


class TestP2Branches(unittest.TestCase):

    def test_price_field_uses_float(self):
        # field in ("price", "cost") is true: kind is float
        store = make_store()
        with answers("PIP-0001", "price", "6"):
            main.p2_update_product(store)
        self.assertEqual(6.0, store.products["PIP-0001"].price)

    def test_cost_field_uses_float(self):
        # field in ("price", "cost") is true through the second value
        store = make_store()
        with answers("PIP-0001", "cost", "1.25"):
            main.p2_update_product(store)
        self.assertEqual(1.25, store.products["PIP-0001"].cost)

    def test_name_field_uses_str(self):
        # field in ("price", "cost") is false: kind is str
        store = make_store()
        with answers("PIP-0001", "name", "Pipe"):
            main.p2_update_product(store)
        self.assertEqual("Pipe", store.products["PIP-0001"].name)


class TestP3Branches(unittest.TestCase):

    def test_unknown_sku_raises(self):
        # wrapper has no branch, the error comes from remove_product
        with answers("NOP-0001"):
            with self.assertRaises(ValueError):
                main.p3_remove_product(make_store())


class TestP4Branches(unittest.TestCase):

    def test_all_filters_empty(self):
        # every "or None" is false and every float() guard is false
        with answers("", "", "", "", ""):
            result = main.p4_search_products(make_store())
        self.assertEqual(2, len(result))

    def test_all_filters_given(self):
        # every "or None" is true and both float() guards are true
        with answers("pipe", "Plumbing", "1", "5", "in_stock"):
            result = main.p4_search_products(make_store())
        self.assertEqual(["PIP-0001 Copper pipe 4.5 qty=20"], result)

    def test_only_min_price_given(self):
        # min_price guard true, max_price guard false
        with answers("", "", "10", "", ""):
            result = main.p4_search_products(make_store())
        self.assertEqual(["TAP-0002 Brass tap 12.0 qty=0"], result)

    def test_only_max_price_given(self):
        # min_price guard false, max_price guard true
        with answers("", "", "", "5", ""):
            result = main.p4_search_products(make_store())
        self.assertEqual(["PIP-0001 Copper pipe 4.5 qty=20"], result)


class TestP5Branches(unittest.TestCase):

    def test_add_asks_for_parent(self):
        # action in ("add", "move") true, action == "rename" false
        store = make_store()
        with answers("add", "Taps", ""):
            category = main.p5_manage_category(store)
        self.assertIsNone(category.parent)

    def test_move_asks_for_parent(self):
        # action in ("add", "move") true through "move"
        store = make_store()
        store.categories["Taps"] = Category("Taps")
        with answers("move", "Taps", "Plumbing"):
            category = main.p5_manage_category(store)
        self.assertEqual("Plumbing", category.parent)

    def test_rename_asks_for_new_name(self):
        # action in ("add", "move") false, action == "rename" true
        store = make_store()
        with answers("rename", "Plumbing", "Pipes"):
            main.p5_manage_category(store)
        self.assertIn("Pipes", store.categories)

    def test_delete_asks_nothing_more(self):
        # both if conditions false
        store = make_store()
        store.categories["Empty"] = Category("Empty")
        with answers("delete", "Empty"):
            main.p5_manage_category(store)
        self.assertNotIn("Empty", store.categories)


class TestP6Branches(unittest.TestCase):

    def test_stock_below_minimum_gives_message(self):
        # set_stock_levels returns a warning string, not None
        store = make_store()
        with answers("TAP-0002", "5", "50", "10"):
            result = main.p6_set_stock_levels(store)
        self.assertIsInstance(result, str)

    def test_stock_above_minimum_gives_none(self):
        # set_stock_levels returns None
        with answers("PIP-0001", "5", "50", "10"):
            self.assertIsNone(main.p6_set_stock_levels(make_store()))


class TestP7Branches(unittest.TestCase):

    def test_without_offer(self):
        # offer == "" is true: price taken without the offer
        with answers("PIP-0001", "1", ""):
            price = main.p7_calculate_price(make_store())
        self.assertEqual(4.5, price)

    def test_with_offer(self):
        # offer == "" is false: offer price and two dates are asked for
        with answers("PIP-0001", "1", "4.0", "2000-01-01", "2999-12-31"):
            price = main.p7_calculate_price(make_store())
        self.assertEqual(4.0, price)

    def test_with_offer_outside_dates(self):
        # offer branch taken but the dates are in the past
        with answers("PIP-0001", "1", "4.0", "2000-01-01", "2000-01-31"):
            price = main.p7_calculate_price(make_store())
        self.assertEqual(4.5, price)


class TestP8Branches(unittest.TestCase):

    def test_missing_file_raises(self):
        # the path is passed straight on, so a bad path raises
        with answers("no_such_file.csv"):
            with self.assertRaises(FileNotFoundError):
                main.p8_import_products(make_store())


class TestP9Branches(unittest.TestCase):

    def test_box_to_each(self):
        # from_unit == "box": quantity multiplied by the box size
        with answers("PIP-0001", "3", "box", "each"):
            self.assertEqual(30, main.p9_convert_quantity(make_store()))

    def test_each_to_box(self):
        # from_unit == "each": quantity divided by the box size
        with answers("PIP-0001", "30", "each", "box"):
            self.assertEqual(3, main.p9_convert_quantity(make_store()))

    def test_same_unit(self):
        # from_unit == to_unit: quantity returned unchanged
        with answers("PIP-0001", "4", "each", "each"):
            self.assertEqual(4, main.p9_convert_quantity(make_store()))
