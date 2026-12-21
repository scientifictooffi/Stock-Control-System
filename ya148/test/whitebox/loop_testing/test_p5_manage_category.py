"""P5 manage_category - white-box: loop testing (Lecture 9).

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


class TestManageCategoryLoopTesting(unittest.TestCase):
    # Loop testing (Lecture 9): each loop is run zero times, once and
    # several times, the same way cleanup() was tested in Lab 9.

    # Loop A: _ancestors walks up the parent chain during a move
    # Case 1: zero iterations, parent is top level
    def test_ancestors_zero_iterations(self):
        self.assertEqual("Plumbing",
                         manage_category(make_store(), "move", "Hand tools",
                                         "Plumbing").parent)

    # Case 2: one iteration, parent has one ancestor
    def test_ancestors_one_iteration(self):
        store = make_store()
        store.categories["Taps"] = Category("Taps", "Plumbing")
        self.assertEqual("Taps",
                         manage_category(store, "move", "Hand tools",
                                         "Taps").parent)

    # Case 3: several iterations, chain of three, and the loop finds a cycle
    def test_ancestors_many_iterations(self):
        store = make_store()
        store.categories["Bits"] = Category("Bits", "Drills")
        store.categories["Tiny bits"] = Category("Tiny bits", "Bits")
        with self.assertRaises(ValueError):
            manage_category(store, "move", "Tools", "Tiny bits")

    # Loop B: products re-pointed on rename
    def test_rename_zero_products(self):
        store = make_store()
        store.products.clear()
        manage_category(store, "rename", "Tools", new_name="Hardware")
        self.assertIn("Hardware", store.categories)

    def test_rename_one_product(self):
        store = make_store()
        manage_category(store, "rename", "Drills", new_name="Bits")
        self.assertEqual("Bits", store.products["DRL-0001"].category)

    def test_rename_many_products(self):
        store = make_store()
        for i in range(2, 6):
            store.products[f"DRL-000{i}"] = Product(f"DRL-000{i}", "Drill",
                                                    "Drills", 1.0)
        manage_category(store, "rename", "Drills", new_name="Bits")
        self.assertTrue(all(p.category == "Bits"
                            for p in store.products.values()
                            if p.sku.startswith("DRL")))

    # Loop C: children re-pointed on rename
    def test_rename_zero_children(self):
        store = make_store()
        manage_category(store, "rename", "Plumbing", new_name="Pipes")
        self.assertEqual(0, sum(c.parent == "Pipes"
                                for c in store.categories.values()))

    def test_rename_one_child(self):
        store = make_store()
        del store.categories["Hand tools"]
        manage_category(store, "rename", "Tools", new_name="Hardware")
        self.assertEqual("Hardware", store.categories["Drills"].parent)

    def test_rename_many_children(self):
        store = make_store()
        store.categories["Saws"] = Category("Saws", "Tools")
        manage_category(store, "rename", "Tools", new_name="Hardware")
        self.assertEqual(3, sum(c.parent == "Hardware"
                                for c in store.categories.values()))

    # Loop D: products counted before delete
    def test_delete_zero_products_in_store(self):
        store = make_store()
        store.products.clear()
        manage_category(store, "delete", "Hand tools")
        self.assertNotIn("Hand tools", store.categories)

    def test_delete_one_product_in_store(self):
        store = make_store()
        del store.products["DRL-0001"]
        with self.assertRaises(ValueError):
            manage_category(store, "delete", "Plumbing")

    def test_delete_many_products_in_store(self):
        store = make_store()
        store.products["PIP-0002"] = Product("PIP-0002", "Pipe", "Plumbing",
                                             1.0)
        with self.assertRaises(ValueError):
            manage_category(store, "delete", "Plumbing")


if __name__ == "__main__":
    unittest.main()
