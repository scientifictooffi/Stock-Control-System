"""P5 manage_category - black-box: equivalence partitioning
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


class TestManageCategoryEquivalencePartitioning(unittest.TestCase):

    # valid classes, one per action
    def test_add_top_level(self):
        store = make_store()
        cat = manage_category(store, "add", "Electrical")
        self.assertIsNone(cat.parent)
        self.assertIn("Electrical", store.categories)

    def test_add_under_parent(self):
        store = make_store()
        cat = manage_category(store, "add", "Saws", "Tools")
        self.assertEqual("Tools", cat.parent)

    def test_rename_updates_products_and_children(self):
        store = make_store()
        manage_category(store, "rename", "Tools", new_name="Hardware")
        self.assertNotIn("Tools", store.categories)
        self.assertEqual("Hardware", store.categories["Drills"].parent)

    def test_rename_moves_products_too(self):
        store = make_store()
        manage_category(store, "rename", "Drills", new_name="Power drills")
        self.assertEqual("Power drills",
                         store.products["DRL-0001"].category)

    def test_move_to_another_parent(self):
        store = make_store()
        cat = manage_category(store, "move", "Drills", "Plumbing")
        self.assertEqual("Plumbing", cat.parent)

    def test_move_to_top_level(self):
        store = make_store()
        self.assertIsNone(manage_category(store, "move", "Drills").parent)

    def test_delete_empty_category(self):
        store = make_store()
        manage_category(store, "delete", "Hand tools")
        self.assertNotIn("Hand tools", store.categories)

    # invalid classes
    def test_unknown_action(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "archive", "Tools")

    def test_blank_name(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "   ")

    def test_name_not_text(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", 12)

    def test_add_duplicate_name_any_case(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "tools")

    def test_add_unknown_parent(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "Saws", "Garden")

    def test_add_inside_itself(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "Tools", "Tools")

    def test_rename_missing_category(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "rename", "Garden",
                            new_name="Outdoor")

    def test_rename_without_new_name(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "rename", "Tools")

    def test_rename_to_sibling_name(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "rename", "Drills",
                            new_name="hand tools")

    def test_move_into_own_child(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "move", "Tools", "Drills")

    def test_delete_category_with_products(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "delete", "Plumbing")

    def test_delete_category_with_children(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "delete", "Tools")

    def test_add_inside_itself_gives_rule_2_message(self):
        # found by mutation testing: only the exception type was checked
        with self.assertRaisesRegex(ValueError, "inside itself"):
            manage_category(make_store(), "add", "Tools", parent="tools")

    def test_move_to_current_parent_is_allowed(self):
        # found by mutation testing: the category must ignore itself in
        # the duplicate check for its own parent
        store = make_store()
        cat = manage_category(store, "move", "Drills", "Tools")
        self.assertEqual("Tools", cat.parent)


if __name__ == "__main__":
    unittest.main()
