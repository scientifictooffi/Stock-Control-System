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

    def test_parent_search_first_last_and_missing(self):
        for size in (1, 2, 19, 20, 21):
            with self.subTest(categories=size):
                store = Store()
                for i in range(size):
                    manage_category(store, "add", f"Root{i}")
                for i, index in enumerate((0, size - 1)):
                    result = manage_category(
                        store, "add", f"Child{i}", f"root{index}")
                    self.assertEqual(f"Root{index}", result.parent)
                with self.assertRaisesRegex(ValueError, "parent category"):
                    manage_category(store, "add", "Orphan", "Missing")
                self.assertNotIn("Orphan", store.categories)

    def test_name_conflict_at_end_of_sibling_scan(self):
        store = make_store()
        with self.assertRaisesRegex(ValueError, "already exists under"):
            manage_category(store, "rename", "Drills", new_name="hand tools")
        with self.assertRaisesRegex(ValueError, "already exists"):
            manage_category(store, "rename", "Drills", new_name="Plumbing")
        self.assertEqual("Drills", store.products["DRL-0001"].category)

    def test_last_child_blocks_deletion_until_moved_to_root(self):
        store = Store()
        manage_category(store, "add", "Root")
        for i in range(20):
            manage_category(store, "add", f"Other{i}")
        manage_category(store, "add", "Last", "Root")
        with self.assertRaisesRegex(ValueError, "subcategories"):
            manage_category(store, "delete", "Root")
        manage_category(store, "move", "Last")
        manage_category(store, "delete", "Root")
        self.assertNotIn("Root", store.categories)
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


# no fixed upper bound in the code, n = 20 is the chosen loop size
N = 20


class TestManageCategoryLoopSizeN(unittest.TestCase):

    def rename_products(self, count):
        store = make_store()
        for number in range(count - 1):
            sku = f"DRL-{number + 2:04d}"
            store.products[sku] = Product(sku, "Drill", "Drills", 1.0)
        manage_category(store, "rename", "Drills", new_name="Bits")
        drills = [p for p in store.products.values()
                  if p.sku.startswith("DRL")]
        self.assertEqual(count, len(drills))
        self.assertTrue(all(p.category == "Bits" for p in drills))
        self.assertEqual("Plumbing", store.products["PIP-0001"].category)

    def rename_children(self, count):
        store = make_store()
        for number in range(count - 2):
            store.categories[f"Sub {number}"] = Category(f"Sub {number}",
                                                         "Tools")
        manage_category(store, "rename", "Tools", new_name="Hardware")
        self.assertEqual(count, sum(c.parent == "Hardware"
                                    for c in store.categories.values()))
        self.assertEqual(0, sum(c.parent == "Tools"
                                for c in store.categories.values()))

    def delete_with_products(self, count):
        store = make_store()
        for number in range(count - 2):
            sku = f"PIP-{number + 2:04d}"
            store.products[sku] = Product(sku, "Pipe", "Plumbing", 1.0)
        self.assertEqual(count, len(store.products))
        manage_category(store, "delete", "Hand tools")
        self.assertNotIn("Hand tools", store.categories)
        self.assertEqual(count, len(store.products))

    def test_m_products_renamed(self):
        self.rename_products(10)

    def test_n_minus_one_products_renamed(self):
        self.rename_products(N - 1)

    def test_n_products_renamed(self):
        self.rename_products(N)

    def test_n_plus_one_products_renamed(self):
        self.rename_products(N + 1)

    def test_m_children_renamed(self):
        self.rename_children(10)

    def test_n_minus_one_children_renamed(self):
        self.rename_children(N - 1)

    def test_n_children_renamed(self):
        self.rename_children(N)

    def test_n_plus_one_children_renamed(self):
        self.rename_children(N + 1)

    def test_m_products_counted_on_delete(self):
        self.delete_with_products(10)

    def test_n_minus_one_products_counted_on_delete(self):
        self.delete_with_products(N - 1)

    def test_n_products_counted_on_delete(self):
        self.delete_with_products(N)

    def test_n_plus_one_products_counted_on_delete(self):
        self.delete_with_products(N + 1)


if __name__ == "__main__":
    unittest.main()
