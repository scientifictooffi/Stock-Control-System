"""P5 manage_category - white-box: condition testing (Lecture 9).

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


class TestManageCategoryConditionTesting(unittest.TestCase):
    # Condition testing (Lecture 9): every simple condition inside a
    # compound condition takes both values, like the roots() example in
    # Lab 9. Three compound conditions in manage_category are covered.

    # C1: not isinstance(name, str) or not name.strip()
    # (T, -) -> name is not a string
    def test_c1_true_any(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", 7)

    # (F, T) -> string but blank
    def test_c1_false_true(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "   ")

    # (F, F) -> real name, condition false, call goes on
    def test_c1_false_false(self):
        self.assertEqual("Garden", manage_category(make_store(), "add",
                                                   "Garden").name)

    # C2 (rename): other is not None and other != existing
    # (T, T) -> new name belongs to a different category
    def test_c2_true_true(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "rename", "Drills",
                            new_name="Plumbing")

    # (T, F) -> new name is the same category in another case
    def test_c2_true_false(self):
        cat = manage_category(make_store(), "rename", "Drills",
                              new_name="DRILLS")
        self.assertEqual("DRILLS", cat.name)

    # (F, -) -> new name not used anywhere
    def test_c2_false_any(self):
        cat = manage_category(make_store(), "rename", "Drills",
                              new_name="Bits")
        self.assertEqual("Bits", cat.name)

    # C3 (move): parent_key == existing or existing in _ancestors(parent)
    # (T, -) -> moving a category under itself
    def test_c3_true_any(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "move", "Tools", "tools")

    # (F, T) -> moving a category under its own child
    def test_c3_false_true(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "move", "Tools", "Drills")

    # (F, F) -> ordinary move
    def test_c3_false_false(self):
        self.assertEqual("Plumbing",
                         manage_category(make_store(), "move", "Drills",
                                         "Plumbing").parent)

    # C4 (_ancestors loop guard): current is not None and
    #                             current.parent is not None
    # (T, T) -> walk one step up
    def test_c4_true_true(self):
        store = make_store()
        store.categories["Bits"] = Category("Bits", "Drills")
        with self.assertRaises(ValueError):
            manage_category(store, "move", "Tools", "Bits")

    # (T, F) -> parent is a top-level category, loop ends at once
    def test_c4_true_false(self):
        self.assertEqual("Plumbing",
                         manage_category(make_store(), "move", "Drills",
                                         "Plumbing").parent)

    # (F, -) -> parent chain points at a category that no longer exists
    def test_c4_false_any(self):
        store = make_store()
        store.categories["Orphan"] = Category("Orphan", "Gone")
        self.assertEqual("Orphan",
                         manage_category(store, "move", "Hand tools",
                                         "Orphan").parent)


if __name__ == "__main__":
    unittest.main()
