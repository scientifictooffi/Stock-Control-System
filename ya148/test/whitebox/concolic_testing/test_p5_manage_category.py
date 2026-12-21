"""P5 manage_category - white-box: concolic testing (Lecture 11, research).

Tools: unittest, coverage.py; iterations in docs/research.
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


class TestManageCategoryConcolic(unittest.TestCase):

    def test_iteration_0_seed_add_saws_under_tools(self):
        self.assertEqual("Tools", manage_category(make_store(), "add",
                                                  "Saws", "Tools").parent)

    def test_iteration_1_negate_sibling_free(self):
        store = make_store()
        store.categories["SAWS"] = Category("SAWS", "Tools")
        with self.assertRaises(ValueError):
            manage_category(store, "add", "Saws", "Tools")

    def test_iteration_2_negate_parent_not_self(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "Saws", "saws")

    def test_iteration_3_negate_parent_exists(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "Saws", "Garden")

    def test_iteration_4_negate_parent_given(self):
        self.assertIsNone(manage_category(make_store(), "add",
                                          "Saws").parent)

    def test_iteration_5_negate_name_is_new(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "Tools")

    def test_iteration_6_negate_action_is_add_rename_path(self):
        self.assertEqual("Bits", manage_category(make_store(), "rename",
                                                 "Drills",
                                                 new_name="Bits").name)

    def test_iteration_7_rename_negate_global_clash(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "rename", "Drills",
                            new_name="plumbing")

    def test_iteration_8_rename_negate_sibling_clash(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "rename", "Drills",
                            new_name="Hand tools")

    def test_iteration_9_rename_negate_new_name_valid(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "rename", "Drills")

    def test_iteration_10_move_path(self):
        self.assertEqual("Plumbing",
                         manage_category(make_store(), "move", "Drills",
                                         "Plumbing").parent)

    def test_iteration_11_move_negate_no_cycle(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "move", "Tools", "Hand tools")

    def test_iteration_12_move_negate_parent_exists(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "move", "Drills", "Garden")

    def test_iteration_13_move_negate_parent_given(self):
        self.assertIsNone(manage_category(make_store(), "move",
                                          "Drills").parent)

    def test_iteration_14_delete_path(self):
        store = make_store()
        manage_category(store, "delete", "Hand tools")
        self.assertNotIn("Hand tools", store.categories)

    def test_iteration_15_delete_negate_no_children(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "delete", "Tools")

    def test_iteration_16_delete_negate_no_products(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "delete", "Drills")

    def test_iteration_17_negate_category_exists(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "delete", "Garden")

    def test_iteration_18_negate_name_valid(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "delete", "")

    def test_iteration_19_negate_action_valid(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "purge", "Tools")


if __name__ == "__main__":
    unittest.main()
