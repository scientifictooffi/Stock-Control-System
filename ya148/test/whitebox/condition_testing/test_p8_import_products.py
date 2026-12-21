"""P8 import_products - white-box: condition testing (Lecture 9).

Tools: unittest, coverage.py.
"""
# the csv files are written with tempfile, see
# https://docs.python.org/3/library/tempfile.html#tempfile.TemporaryDirectory
import os
import tempfile
import unittest

from stock_control.models import Category, Product
from stock_control.products.importer import import_products
from stock_control.store import Store

HEAD = "sku,name,category,price,quantity\n"
GOOD = "NEW-0001,Bolt,Hardware,2.5,10\n"


def make_store():
    store = Store()
    store.categories["Hardware"] = Category("Hardware")
    store.products["EXS-0001"] = Product("EXS-0001", "Old", "Hardware",
                                         1.0, 0.0, 5)
    return store


def load(text, store=None):
    # write the text to a temporary csv file and import it
    if store is None:
        store = make_store()
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "products.csv")
        with open(path, "w", newline="") as csv_file:
            csv_file.write(text)
        return import_products(store, path)


def counts(added, skipped, rejected):
    return {"added": added, "skipped": skipped, "rejected": rejected}


CSV_COST = "sku,name,category,price,quantity,cost\n"


class TestImportProductsConditions(unittest.TestCase):

    # reader.fieldnames or []
    # (A = fieldnames is None or empty)
    # (T) -> [] is used, every heading is missing -> ValueError
    # (F) -> the real list of headings is used
    def test_fieldnames_empty_true(self):
        with self.assertRaises(ValueError):
            load("")

    def test_fieldnames_given_false(self):
        self.assertEqual(counts(0, 0, 0), load(HEAD))

    # heading not in names, tried for every heading
    # (T) -> that heading is missing -> ValueError
    # (F) for all five -> file is read
    def test_sku_heading_missing(self):
        with self.assertRaises(ValueError):
            load("name,category,price,quantity\n")

    def test_name_heading_missing(self):
        with self.assertRaises(ValueError):
            load("sku,category,price,quantity\n")

    def test_category_heading_missing(self):
        with self.assertRaises(ValueError):
            load("sku,name,price,quantity\n")

    def test_price_heading_missing(self):
        with self.assertRaises(ValueError):
            load("sku,name,category,quantity\n")

    def test_quantity_heading_missing(self):
        with self.assertRaises(ValueError):
            load("sku,name,category,price\n")

    def test_all_headings_present(self):
        self.assertEqual(counts(1, 0, 0), load(HEAD + GOOD))

    # row["sku"] in store.products
    # (T) sku is in the store -> skipped
    # (F) sku is new -> checked by add_product
    def test_sku_in_store_true(self):
        text = HEAD + "EXS-0001,Old,Hardware,1,1\n"
        self.assertEqual(counts(0, 1, 0), load(text))

    def test_sku_in_store_false(self):
        self.assertEqual(counts(1, 0, 0), load(HEAD + GOOD))

    # row.get("cost")
    # (T) "1.5"            -> cost is read
    # (F) "" (empty cell)  -> cost stays 0.0
    # (F) no cost column   -> get returns None, cost stays 0.0
    def test_cost_text_true(self):
        store = make_store()
        load(CSV_COST + "NEW-0001,Bolt,Hardware,2.5,10,1.5\n", store)
        self.assertEqual(1.5, store.products["NEW-0001"].cost)

    def test_cost_empty_false(self):
        store = make_store()
        load(CSV_COST + "NEW-0001,Bolt,Hardware,2.5,10,\n", store)
        self.assertEqual(0.0, store.products["NEW-0001"].cost)

    def test_cost_column_absent_false(self):
        store = make_store()
        load(HEAD + GOOD, store)
        self.assertEqual(0.0, store.products["NEW-0001"].cost)

    def test_cost_not_a_number_rejected(self):
        text = CSV_COST + "NEW-0001,Bolt,Hardware,2.5,10,cheap\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    # except (ValueError, TypeError)
    # (ValueError) float("x") or add_product refuses -> rejected
    # (TypeError)  short row, price is None -> rejected
    # (neither)    row is fine -> added
    def test_value_error_rejected(self):
        text = HEAD + "NEW-0001,Bolt,Hardware,x,10\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_type_error_rejected(self):
        text = HEAD + "NEW-0001,Bolt,Hardware\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_no_error_added(self):
        self.assertEqual(counts(1, 0, 0), load(HEAD + GOOD))
