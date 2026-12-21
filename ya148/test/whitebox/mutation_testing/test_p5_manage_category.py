"""P5 manage_category - white-box: mutation testing (Lecture 10).

One test per hand-checked mutant in README_p5.md, each test fails when
its mutant is applied. Tools: unittest, mutmut commands in the README.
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


class TestManageCategoryMutants(unittest.TestCase):

    # Mutant 1: `key.lower() == name.lower()` to `key == name` in `_find`
    def test_m1_names_ignore_case(self):
        with self.assertRaisesRegex(ValueError, "already exists"):
            manage_category(make_store(), "add", "tools")

    # Mutant 2: `continue` to `pass` in `_sibling_exists` (ignore key)
    def test_m2_rename_ignores_itself(self):
        store = make_store()
        manage_category(store, "rename", "Plumbing", new_name="PLUMBING")
        self.assertIn("PLUMBING", store.categories)

    # Mutant 3: `not isinstance(name, str) or not name.strip()` to `and`
    def test_m3_name_not_text(self):
        with self.assertRaisesRegex(ValueError, "name is required"):
            manage_category(make_store(), "add", 5)

    # Mutant 4: `parent.strip().lower() == name.lower()` to
    # `parent.strip() == name` (add, rule 2)
    def test_m4_inside_itself_ignores_case(self):
        with self.assertRaisesRegex(ValueError, "inside itself"):
            manage_category(make_store(), "add", "Paint", parent="paint")

    # Mutant 5: delete the `raise` for rule 2 in add (`raise ...` to `pass`)
    def test_m5_inside_itself_message(self):
        with self.assertRaisesRegex(ValueError, "inside itself"):
            manage_category(make_store(), "add", "Tools", parent="Tools")

    # Mutant 6: `existing is not None` to `existing is None` (add, duplicate)
    def test_m6_add_duplicate(self):
        store = make_store()
        with self.assertRaisesRegex(ValueError, "already exists"):
            manage_category(store, "add", "Plumbing")
        category = manage_category(store, "add", "Paint")
        self.assertIn("Paint", store.categories)
        self.assertEqual("Paint", category.name)

    # Mutant 7: rename: `ignore=existing` to `ignore=None`
    def test_m7_rename_to_other_case(self):
        store = make_store()
        category = manage_category(store, "rename", "Tools", new_name="TOOLS")
        self.assertEqual("TOOLS", category.name)

    # Mutant 8: rename: `other != existing` to `other == existing`
    def test_m8_rename_to_name_in_other_branch(self):
        store = make_store()
        with self.assertRaisesRegex(ValueError, "already exists"):
            manage_category(store, "rename", "Plumbing", new_name="drills")
        manage_category(store, "rename", "Plumbing", new_name="PLUMBING")
        self.assertIn("PLUMBING", store.categories)

    # Mutant 9: rename: `product.category == existing` to `!=`
    def test_m9_products_follow_rename(self):
        store = make_store()
        manage_category(store, "rename", "Plumbing", new_name="Pipes")
        self.assertEqual("Pipes", store.products["PIP-0001"].category)
        self.assertEqual("Drills", store.products["DRL-0001"].category)

    # Mutant 10: move: `parent_key == existing or` to `and`
    def test_m10_move_inside_itself(self):
        store = make_store()
        with self.assertRaisesRegex(ValueError, "inside itself"):
            manage_category(store, "move", "Tools", parent="Tools")
        self.assertIsNone(store.categories["Tools"].parent)

    # Mutant 11: move: `ignore=existing` to `ignore=None` in `_sibling_exists`
    def test_m11_move_to_current_parent(self):
        store = make_store()
        category = manage_category(store, "move", "Drills", parent="Tools")
        self.assertEqual("Tools", category.parent)

    # Mutant 12: delete: `if in_use` to `if not in_use`
    def test_m12_delete_with_products(self):
        store = make_store()
        with self.assertRaisesRegex(ValueError, "still has 1 product"):
            manage_category(store, "delete", "Plumbing")
        manage_category(store, "add", "Paint")
        manage_category(store, "delete", "Paint")
        self.assertNotIn("Paint", store.categories)
