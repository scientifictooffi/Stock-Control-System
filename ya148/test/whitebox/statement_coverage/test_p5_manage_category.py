"""P5 manage_category - white-box: statement coverage
(Lecture 10, coverage.py).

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


class TestManageCategoryStatementCoverage(unittest.TestCase):

    def test_create_root_without_parent_lookup(self):
        store = Store()
        root = manage_category(store, "add", "Tools")
        self.assertIsNone(root.parent)
        self.assertIs(root, store.categories["Tools"])

    def test_rename_propagates_to_products(self):
        store = make_store()
        manage_category(store, "rename", "Drills", new_name="Drivers")
        self.assertEqual("Drivers", store.products["DRL-0001"].category)
        self.assertEqual("Plumbing", store.products["PIP-0001"].category)

    def test_existing_sibling_prevents_move(self):
        # A legacy store can contain case variants under different parents.
        store = make_store()
        store.categories["drills"] = Category("drills", "Plumbing")
        with self.assertRaisesRegex(
                ValueError, "already exists under Plumbing"):
            manage_category(store, "move", "Drills", "Plumbing")
        self.assertEqual("Tools", store.categories["Drills"].parent)

    def test_add_path_statements(self):
        store = make_store()
        manage_category(store, "add", "Saws", "tools")
        self.assertEqual("Tools", store.categories["Saws"].parent)

    def test_rename_path_statements(self):
        store = make_store()
        manage_category(store, "rename", "Tools", new_name="Hardware")
        self.assertEqual("Hardware", store.categories["Drills"].parent)

    def test_move_path_statements(self):
        store = make_store()
        manage_category(store, "move", "Hand tools", "Plumbing")
        manage_category(store, "move", "Hand tools")
        self.assertIsNone(store.categories["Hand tools"].parent)

    def test_delete_path_statements(self):
        store = make_store()
        manage_category(store, "delete", "Hand tools")
        self.assertEqual(3, len(store.categories))

    def test_every_raise_statement(self):
        store = make_store()
        bad = [("copy", "Tools", None, None),
               ("add", "", None, None),
               ("add", "Tools", None, None),
               ("add", "Saws", "Garden", None),
               ("add", "Saws", "saws", None),
               ("rename", "Garden", None, "X"),
               ("rename", "Tools", None, ""),
               ("rename", "Drills", None, "hand tools"),
               ("rename", "Drills", None, "Plumbing"),
               ("move", "Drills", "Garden", None),
               ("move", "Tools", "Drills", None),
               ("delete", "Plumbing", None, None),
               ("delete", "Tools", None, None)]
        for action, name, parent, new_name in bad:
            with self.assertRaises(ValueError, msg=(action, name)):
                manage_category(store, action, name, parent, new_name)

    def test_sibling_check_with_ignore(self):
        store = make_store()
        store.categories["Taps"] = Category("Taps", "Plumbing")
        store.categories["Taps2"] = Category("Taps2", "Tools")
        with self.assertRaises(ValueError):
            manage_category(store, "rename", "Taps2", new_name="taps")


if __name__ == "__main__":
    unittest.main()
