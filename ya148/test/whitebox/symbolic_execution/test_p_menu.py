"""P1–P9 menu paths from docs/research/P_menu.md (symbolic execution).

Tools: unittest, unittest.mock, coverage.py.
"""
import tempfile
import unittest
from pathlib import Path

import main
from ya148.test.menu_inputs import enter, make_store


class TestMenuSymbolic(unittest.TestCase):

    def test_p1_blank_optional_values(self):
        item = enter(main.p1_add_product, make_store(),
                     "SAW-0001", "Saw", "Tools", "8.5", "", "")
        self.assertEqual((8.5, 0, 0.0), (item.price, item.quantity, item.cost))

    def test_p2_field_controls_cast(self):
        for field, raw, expected in (("cost", "2.50", 2.5),
                                     ("name", "002", "002")):
            with self.subTest(field=field):
                item = enter(main.p2_update_product, make_store(),
                             "DRL-0001", field, raw)
                self.assertEqual(expected, getattr(item, field))

    def test_p3_strip_sku_before_lookup(self):
        store = make_store()
        self.assertEqual(
            "archived", enter(main.p3_remove_product, store, " DRL-0001 "))
        self.assertEqual("archived", store.products["DRL-0001"].status)

    def test_p4_four_price_bound_paths(self):
        for low in ("", "10"):
            for high in ("", "10"):
                with self.subTest(low=low, high=high):
                    rows = enter(main.p4_search_products, make_store(),
                                 "dr", "",
                                 low, high, "")
                    self.assertEqual(["DRL-0001 Drill 10.0 qty=20"], rows)

    def test_p5_prompt_paths(self):
        store = make_store()
        manage = main.p5_manage_category
        self.assertEqual(
            "Tools", enter(manage, store, "add", "Bits", "Tools").parent)
        self.assertIsNone(enter(manage, store, "move", "Bits", "").parent)
        self.assertEqual(
            "Tips", enter(manage, store, "rename", "Bits", "Tips").name)
        enter(manage, store, "delete", "Tips")
        self.assertNotIn("Tips", store.categories)

    def test_p6_three_integers(self):
        store = make_store()
        enter(main.p6_set_stock_levels, store, "DRL-0001", "4", "30", "5")
        item = store.products["DRL-0001"]
        self.assertEqual(
            (4, 30, 5), (item.min_level, item.max_level, item.reorder_level))

    def test_p7_dates_only_with_offer(self):
        args = (main.p7_calculate_price, make_store(), "DRL-0001", "1")
        self.assertEqual(10.0, enter(*args, ""))
        self.assertEqual(8.0, enter(*args, "8", "2026-06-15", "2026-06-15"))

    def test_p8_path_is_trimmed(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "empty stock.csv"
            path.write_text("sku,name,category,price,quantity\n",
                            encoding="utf-8")
            result = enter(main.p8_import_products, make_store(), f" {path} ")
        self.assertEqual({"added": 0, "skipped": 0, "rejected": 0}, result)

    def test_p9_quantity_is_cast_before_conversion(self):
        result = enter(main.p9_convert_quantity, make_store(),
                       "DRL-0001", "2", "box", "each")
        self.assertEqual(10, result)
