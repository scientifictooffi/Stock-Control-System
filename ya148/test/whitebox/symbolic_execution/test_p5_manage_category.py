"""P5 manage_category - white-box: symbolic execution
(Lecture 11, research).

Tools: unittest, coverage.py; tree and path conditions in docs/research.
"""
import unittest

from stock_control.models import Category, Product
from stock_control.products.categories import (
    _ancestors, _find, _sibling_exists, manage_category)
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


class TestManageCategorySymbolicExecution(unittest.TestCase):

    def test_leaf_6_add_new_root(self):
        # !D1 & !D2 & D3 & !D4 & !D5 & !D6
        store = make_store()
        self.assertIsNone(manage_category(store, "add", "Saws").parent)
        self.assertIn("Saws", store.categories)

    def test_leaf_12_rename_parent(self):
        # L12 with at least one child whose parent equals the old key.
        store = make_store()
        manage_category(store, "rename", "Tools", new_name="Hardware")
        self.assertEqual("Hardware", store.categories["Drills"].parent)
        self.assertEqual("Hardware", store.categories["Hand tools"].parent)

    def test_leaf_1_action_not_in_set(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "drop", "Tools")

    def test_leaf_2_name_invalid(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "")

    def test_leaf_3_add_name_exists(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "Tools")

    def test_leaf_4_add_parent_missing(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "Saws", "Garden")

    def test_leaf_5_add_parent_self(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "Saws", "Saws")

    def test_leaf_6_add_sibling_clash(self):
        store = make_store()
        store.categories["saws"] = Category("saws", "Tools")
        with self.assertRaises(ValueError):
            manage_category(store, "add", "Saws", "Tools")

    def test_leaf_7_add_ok(self):
        self.assertEqual("Saws", manage_category(make_store(), "add",
                                                 "Saws", "Tools").name)

    def test_leaf_8_not_found(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "delete", "Saws")

    def test_leaf_9_rename_new_name_invalid(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "rename", "Tools", new_name="")

    def test_leaf_10_rename_sibling_clash(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "rename", "Drills",
                            new_name="Hand tools")

    def test_leaf_11_rename_other_clash(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "rename", "Drills",
                            new_name="Plumbing")

    def test_leaf_12_rename_ok(self):
        self.assertEqual("Bits", manage_category(make_store(), "rename",
                                                 "Drills",
                                                 new_name="Bits").name)

    def test_leaf_13_move_to_root(self):
        self.assertIsNone(manage_category(make_store(), "move",
                                          "Drills").parent)

    def test_leaf_14_move_parent_missing(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "move", "Drills", "Garden")

    def test_leaf_15_move_cycle(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "move", "Tools", "Drills")

    def test_leaf_16_move_sibling_clash(self):
        store = make_store()
        store.categories["drills"] = Category("drills", "Plumbing")
        with self.assertRaises(ValueError):
            manage_category(store, "move", "Drills", "Plumbing")

    def test_leaf_17_move_ok(self):
        self.assertEqual("Plumbing",
                         manage_category(make_store(), "move", "Drills",
                                         "Plumbing").parent)

    def test_leaf_18_delete_in_use(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "delete", "Drills")

    def test_leaf_19_delete_children(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "delete", "Tools")

    def test_leaf_20_delete_ok(self):
        store = make_store()
        manage_category(store, "delete", "Hand tools")
        self.assertNotIn("Hand tools", store.categories)


class TestFindSymbolic(unittest.TestCase):

    def test_leaf_1_no_categories(self):
        # PC: CATEGORIES is empty
        self.assertIsNone(_find(Store(), "Tools"))

    def test_leaf_2_key_matches_ignoring_case(self):
        # PC: CATEGORIES[0].lower() == NAME.lower()
        self.assertEqual("Tools", _find(make_store(), "tOOLS"))

    def test_leaf_3_key_does_not_match(self):
        # PC: CATEGORIES non-empty and no key.lower() == NAME.lower()
        self.assertIsNone(_find(make_store(), "Saws"))


class TestAncestorsSymbolic(unittest.TestCase):

    def test_leaf_1_name_not_a_category(self):
        # PC: CATEGORIES.get(NAME) is None
        self.assertEqual([], _ancestors(make_store(), "Saws"))

    def test_leaf_2_top_level_category(self):
        # PC: CATEGORIES.get(NAME) exists and its parent is None
        self.assertEqual([], _ancestors(make_store(), "Tools"))

    def test_leaf_3_one_parent_then_top_level(self):
        # PC: parent(NAME) = P and P exists with parent None
        # (one pass of the loop, stops when current.parent is None)
        self.assertEqual(["Tools"], _ancestors(make_store(), "Drills"))

    def test_leaf_4_parent_missing_from_categories(self):
        # PC: parent(NAME) = P and P not in CATEGORIES
        # (one pass of the loop, stops when current is None)
        store = make_store()
        store.categories["Lost"] = Category("Lost", "Gone")
        self.assertEqual(["Gone"], _ancestors(store, "Lost"))


class TestSiblingExistsSymbolic(unittest.TestCase):

    def test_leaf_1_no_categories(self):
        # PC: CATEGORIES is empty
        self.assertFalse(_sibling_exists(Store(), "Saws", "Tools"))

    def test_leaf_2_key_is_ignored(self):
        # PC: CATEGORIES[0] == IGNORE
        self.assertFalse(_sibling_exists(make_store(), "Drills", "Tools",
                                         ignore="Drills"))

    def test_leaf_3_name_differs(self):
        # PC: key != IGNORE and key.lower() != NAME.lower()
        self.assertFalse(_sibling_exists(make_store(), "Saws", "Tools"))

    def test_leaf_4_name_same_parent_differs(self):
        # PC: key.lower() == NAME.lower() and parent != PARENT
        self.assertFalse(_sibling_exists(make_store(), "drills", None))

    def test_leaf_5_name_and_parent_match(self):
        # PC: key != IGNORE and key.lower() == NAME.lower() and
        #     parent == PARENT
        self.assertTrue(_sibling_exists(make_store(), "drills", "Tools"))


if __name__ == "__main__":
    unittest.main()
