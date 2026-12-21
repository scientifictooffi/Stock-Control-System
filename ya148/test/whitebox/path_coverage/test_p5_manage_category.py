"""P5 manage_category - white-box: path coverage (Lecture 9, basis paths).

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


class TestManageCategoryPathCoverage(unittest.TestCase):

    def test_path_12b_rename_updates_descendants_one_level_only(self):
        store = make_store()
        store.categories["Bits"] = Category("Bits", "Drills")
        manage_category(store, "rename", "Tools", new_name="Hardware")
        self.assertEqual("Hardware", store.categories["Drills"].parent)
        self.assertEqual("Drills", store.categories["Bits"].parent)
        self.assertNotIn("Tools", store.categories)

    def test_path_1_bad_action(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "", "Tools")

    def test_path_2_bad_name(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "\t")

    def test_path_3_add_exists(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "plumbing")

    def test_path_4_add_no_parent_ok(self):
        self.assertIn("Garden", manage_category(make_store(), "add",
                                                "Garden").name)

    def test_path_5_add_parent_missing(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "Saws", "Garden")

    def test_path_6_add_parent_self(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "Saws", "saws")

    def test_path_7_add_with_parent_ok(self):
        self.assertEqual("Tools", manage_category(make_store(), "add",
                                                  "Saws", "Tools").parent)

    def test_path_8_not_found(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "move", "Garden")

    def test_path_9_rename_bad_new_name(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "rename", "Tools", new_name=3)

    def test_path_10_rename_sibling_clash(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "rename", "Hand tools",
                            new_name="drills")

    def test_path_11_rename_global_clash(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "rename", "Hand tools",
                            new_name="Plumbing")

    def test_path_12_rename_ok(self):
        store = make_store()
        cat = manage_category(store, "rename", "Drills", new_name="Bits")
        self.assertEqual("Bits", store.products["DRL-0001"].category)
        self.assertIs(cat, store.categories["Bits"])

    def test_path_13_move_to_root(self):
        self.assertIsNone(manage_category(make_store(), "move",
                                          "Drills").parent)

    def test_path_14_move_parent_missing(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "move", "Drills", "Garden")

    def test_path_15_move_cycle(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "move", "Tools", "Hand tools")

    def test_path_16_move_sibling_clash(self):
        store = make_store()
        store.categories["DRILLS"] = Category("DRILLS", "Plumbing")
        with self.assertRaises(ValueError):
            manage_category(store, "move", "Drills", "Plumbing")

    def test_path_17_move_ok(self):
        self.assertEqual("Plumbing",
                         manage_category(make_store(), "move", "Drills",
                                         "Plumbing").parent)

    def test_path_18_delete_in_use(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "delete", "Plumbing")

    def test_path_19_delete_has_children(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "delete", "Tools")

    def test_path_20_delete_ok(self):
        store = make_store()
        manage_category(store, "delete", "Hand tools")
        self.assertNotIn("Hand tools", store.categories)


if __name__ == "__main__":
    unittest.main()
