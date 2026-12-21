"""P5 manage_category - black-box: category partition (Lab 8, TSLGenerator).

Tools: TSLGenerator (frames), unittest, coverage.py.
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


class TestManageCategoryCategoryPartition(unittest.TestCase):

    # error frames first, one per [error] choice
    def test_frame_action_unknown(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "copy", "Tools")

    def test_frame_name_blank(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "")

    def test_frame_name_not_string(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", None)

    def test_frame_parent_is_itself(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "Saws", "Saws")

    def test_frame_parent_unknown(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "move", "Drills", "Garden")

    def test_frame_new_name_blank(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "rename", "Tools", new_name=" ")

    def test_frame_new_name_is_sibling(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "rename", "Drills",
                            new_name="Hand tools")

    def test_frame_delete_has_products(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "delete", "Drills")

    def test_frame_delete_has_children(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "delete", "Tools")

    # single frames
    def test_frame_name_other_case(self):
        cat = manage_category(make_store(), "delete", "HAND TOOLS")
        self.assertEqual("Hand tools", cat.name)

    def test_frame_parent_child_category(self):
        cat = manage_category(make_store(), "add", "Bits", "Drills")
        self.assertEqual("Drills", cat.parent)

    # remaining combinations
    def test_frame_add_no_parent(self):
        self.assertIsNone(manage_category(make_store(), "add",
                                          "Garden").parent)

    def test_frame_add_top_level_parent(self):
        self.assertEqual("Tools", manage_category(make_store(), "add",
                                                  "Saws", "Tools").parent)

    def test_frame_rename_free_name(self):
        cat = manage_category(make_store(), "rename", "Plumbing",
                              new_name="Pipes")
        self.assertEqual("Pipes", cat.name)

    def test_frame_delete_unused(self):
        store = make_store()
        manage_category(store, "delete", "Hand tools")
        self.assertNotIn("Hand tools", store.categories)

    def test_frame_move_no_parent(self):
        self.assertIsNone(manage_category(make_store(), "move",
                                          "Drills").parent)

    def test_frame_move_top_level_parent(self):
        self.assertEqual("Plumbing",
                         manage_category(make_store(), "move", "Drills",
                                         "Plumbing").parent)


if __name__ == "__main__":
    unittest.main()
