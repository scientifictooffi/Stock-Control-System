"""P5 manage_category - black-box: boundary value analysis
(Lecture 8, Lab 8).

Tools: unittest, coverage.py.
"""
import unittest

from stock_control.models import Category, Product
from stock_control.products.categories import manage_category
from stock_control.store import Store


def make_store():
    # two top-level categories, Tools has two children, two products in use
    store = Store()
    store.categories["Plumbing"] = Category("Plumbing")
    store.categories["Tools"] = Category("Tools")
    store.categories["Drills"] = Category("Drills", "Tools")
    store.categories["Hand tools"] = Category("Hand tools", "Tools")
    store.products["PIP-0001"] = Product("PIP-0001", "Copper pipe",
                                         "Plumbing", 8.5)
    store.products["DRL-0001"] = Product("DRL-0001", "Cordless drill",
                                         "Drills", 89.0)
    return store


class TestManageCategoryBoundaryValues(unittest.TestCase):

    # name length: 0 is invalid, 1 is the first valid value
    def test_name_length_zero(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "")

    def test_name_only_spaces_counts_as_zero(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", " ")

    def test_name_length_one(self):
        self.assertEqual("X", manage_category(make_store(), "add", "X").name)

    def test_name_is_trimmed(self):
        cat = manage_category(make_store(), "add", "  Saws  ")
        self.assertEqual("Saws", cat.name)

    # products attached: 0 can be deleted, 1 cannot
    def test_delete_with_zero_products(self):
        store = make_store()
        manage_category(store, "delete", "Hand tools")
        self.assertNotIn("Hand tools", store.categories)

    def test_delete_with_one_product(self):
        store = make_store()
        store.products["SAW-0001"] = Product("SAW-0001", "Saw",
                                             "Hand tools", 9.0)
        with self.assertRaises(ValueError):
            manage_category(store, "delete", "Hand tools")

    # depth of the parent chain when moving: 0, 1, 2 levels up
    def test_move_under_top_level_parent(self):
        store = make_store()
        self.assertEqual("Plumbing",
                         manage_category(store, "move", "Hand tools",
                                         "Plumbing").parent)

    def test_move_under_child_of_another_branch(self):
        store = make_store()
        store.categories["Taps"] = Category("Taps", "Plumbing")
        self.assertEqual("Taps",
                         manage_category(store, "move", "Hand tools",
                                         "Taps").parent)

    def test_move_under_grandchild_of_itself_rejected(self):
        store = make_store()
        store.categories["Bits"] = Category("Bits", "Drills")
        with self.assertRaises(ValueError):
            manage_category(store, "move", "Tools", "Bits")

    # new name boundaries for rename
    def test_rename_to_empty_rejected(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "rename", "Tools", new_name="")

    def test_rename_to_one_character(self):
        cat = manage_category(make_store(), "rename", "Tools", new_name="T")
        self.assertEqual("T", cat.name)

    def test_rename_to_same_name_different_case(self):
        cat = manage_category(make_store(), "rename", "Tools",
                              new_name="TOOLS")
        self.assertEqual("TOOLS", cat.name)

    # Lecture 8: random low (1 character) name length
    def test_random_low_name_length(self):
        name = "Q"
        cat = manage_category(make_store(), "add", name)
        self.assertEqual(name, cat.name)

    # Lecture 8: random mid-range (12 characters) name length
    def test_random_mid_name_length(self):
        name = "Garden hoses"
        cat = manage_category(make_store(), "add", name)
        self.assertEqual(name, cat.name)

    # Lecture 8: random high (250 characters) name length
    def test_random_high_name_length(self):
        name = "A" * 250
        cat = manage_category(make_store(), "add", name)
        self.assertEqual(name, cat.name)


if __name__ == "__main__":
    unittest.main()
