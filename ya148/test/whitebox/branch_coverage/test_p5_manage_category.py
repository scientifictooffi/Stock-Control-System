"""P5 manage_category - white-box: branch coverage (Lecture 10, coverage.py).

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


class TestManageCategoryBranchCoverage(unittest.TestCase):

    def test_existing_parent_resolves_to_canonical_name(self):
        store = make_store()
        child = manage_category(store, "add", "Saws", parent="tools")
        self.assertEqual("Tools", child.parent)

    def test_action_invalid_true(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "x", "Tools")

    def test_name_invalid_true(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "")

    def test_add_existing_true(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "Drills")

    def test_add_parent_none_false_branch(self):
        self.assertIsNone(manage_category(make_store(), "add",
                                          "Garden").parent)

    def test_add_parent_missing_true(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "Saws", "Nope")

    def test_add_parent_is_self_true(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "add", "Saws", "SAWS")

    def test_add_sibling_exists_true(self):
        # same name under same parent, found by the sibling loop
        store = make_store()
        store.categories["bits"] = Category("bits", "Tools")
        with self.assertRaises(ValueError):
            manage_category(store, "add", "Bits", "Tools")

    def test_existing_none_true(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "delete", "Garden")

    def test_rename_new_name_invalid_true(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "rename", "Tools", new_name=None)

    def test_rename_sibling_true(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "rename", "Drills",
                            new_name="Hand tools")

    def test_rename_other_exists_true(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "rename", "Drills",
                            new_name="Plumbing")

    def test_rename_loops_both_outcomes(self):
        store = make_store()
        manage_category(store, "rename", "Tools", new_name="Hardware")
        self.assertEqual("Hardware", store.categories["Drills"].parent)
        self.assertEqual("Plumbing", store.products["PIP-0001"].category)

    def test_move_parent_none_true(self):
        self.assertIsNone(manage_category(make_store(), "move",
                                          "Drills").parent)

    def test_move_parent_missing_true(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "move", "Drills", "Nope")

    def test_move_cycle_true(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "move", "Tools", "Drills")

    def test_move_sibling_true(self):
        store = make_store()
        store.categories["drills"] = Category("drills", "Plumbing")
        with self.assertRaises(ValueError):
            manage_category(store, "move", "Drills", "Plumbing")

    def test_move_all_false(self):
        self.assertEqual("Plumbing",
                         manage_category(make_store(), "move", "Drills",
                                         "Plumbing").parent)

    def test_delete_in_use_true(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "delete", "Drills")

    def test_delete_children_true(self):
        with self.assertRaises(ValueError):
            manage_category(make_store(), "delete", "Tools")

    def test_delete_all_false(self):
        store = make_store()
        manage_category(store, "delete", "Hand tools")
        self.assertNotIn("Hand tools", store.categories)


if __name__ == "__main__":
    unittest.main()
