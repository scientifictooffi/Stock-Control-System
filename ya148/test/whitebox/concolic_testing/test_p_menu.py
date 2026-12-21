"""P1–P9 menu seeds and negations from docs/research/P_menu.md.

Tools: unittest, unittest.mock, coverage.py. Each pair starts in a fresh store.
"""
import tempfile
import unittest
from pathlib import Path

import main
from stock_control.models import Category
from ya148.test.menu_inputs import enter, make_store


class TestMenuConcolic(unittest.TestCase):

    def test_p1_negate_default_quantity(self):
        inputs = ("SAW-0001", "Saw", "Tools", "8")
        for raw, expected in (("", 0), ("3", 3)):
            item = enter(main.p1_add_product, make_store(), *inputs, raw, "")
            self.assertEqual(expected, item.quantity)

    def test_p2_negate_numeric_field(self):
        for field, expected in (("price", 7.5), ("name", "7.50")):
            item = enter(main.p2_update_product, make_store(),
                         "DRL-0001", field, "7.50")
            self.assertEqual(expected, getattr(item, field))

    def test_p3_negate_zero_stock(self):
        for qty, expected in ((0, "deleted"), (1, "archived")):
            store = make_store()
            store.products["DRL-0001"].quantity = qty
            self.assertEqual(
                expected, enter(main.p3_remove_product, store, "DRL-0001"))

    def test_p4_negate_optional_filters_one_at_a_time(self):
        search = main.p4_search_products
        store = make_store()
        store.categories["Bits"] = Category("Bits")
        self.assertEqual(1, len(enter(search, store, "", "", "", "", "")))
        for i, value in enumerate(("saw", "Bits", "11", "9", "out")):
            with self.subTest(filter=i):
                inputs = [""] * 5
                inputs[i] = value
                with self.assertRaises(LookupError):
                    enter(search, store, *inputs)

    def test_p5_negate_parent_then_action(self):
        for args, parent in ((("move", "Bits", ""), None),
                             (("move", "Bits", "Tools"), "Tools"),
                             (("rename", "Bits", "Tips"), None),
                             (("delete", "Bits"), None)):
            store = make_store()
            store.categories["Bits"] = Category("Bits")
            result = enter(main.p5_manage_category, store, *args)
            self.assertEqual(parent, result.parent)
            self.assertEqual(args[0] == "move", "Bits" in store.categories)
            self.assertEqual(args[0] == "rename", "Tips" in store.categories)

    def test_p6_negate_below_minimum(self):
        for low, warning in (("20", False), ("21", True)):
            result = enter(main.p6_set_stock_levels, make_store(), "DRL-0001",
                           low, "30", "25")
            self.assertEqual(warning, result is not None)

    def test_p7_negate_blank_then_date_condition(self):
        for offer, expected in ((("",), 10.0),
                                (("8", "2026-06-01", "2026-06-15"), 8.0),
                                (("8", "2026-06-01", "2026-06-14"), 10.0)):
            self.assertEqual(expected, enter(main.p7_calculate_price,
                                             make_store(),
                                             "DRL-0001", "1", *offer))

    def test_p8_negate_file_exists(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "items.csv"
            with self.assertRaises(FileNotFoundError):
                enter(main.p8_import_products, make_store(), str(path))
            path.write_text("sku,name,category,price,quantity\n",
                            encoding="utf-8")
            self.assertEqual(0, enter(main.p8_import_products, make_store(),
                                      str(path))["added"])

    def test_p9_negate_exact_division(self):
        self.assertEqual(1, enter(main.p9_convert_quantity, make_store(),
                                  "DRL-0001", "5", "each", "box"))
        with self.assertRaisesRegex(ValueError, "whole items"):
            enter(main.p9_convert_quantity, make_store(),
                  "DRL-0001", "6", "each", "box")
