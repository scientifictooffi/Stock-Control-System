"""P8 import_products - black-box: equivalence partitioning
(Lecture 8, Lab 8).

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


# one test per equivalence class of the file and of a single row
class TestImportProductsClasses(unittest.TestCase):

    def test_valid_row_is_added(self):
        store = make_store()
        self.assertEqual(counts(1, 0, 0), load(HEAD + GOOD, store))
        self.assertEqual("Bolt", store.products["NEW-0001"].name)
        self.assertEqual(10, store.products["NEW-0001"].quantity)

    def test_file_does_not_exist(self):
        with self.assertRaises(FileNotFoundError):
            import_products(make_store(), "no_such_folder/none.csv")

    def test_heading_missing(self):
        with self.assertRaises(ValueError):
            load("sku,name,category,price\nNEW-0001,Bolt,Hardware,2.5\n")

    def test_wrong_heading_name(self):
        with self.assertRaises(ValueError):
            load("code,name,category,price,quantity\n" + GOOD)

    def test_empty_file(self):
        with self.assertRaises(ValueError):
            load("")

    def test_only_headings(self):
        self.assertEqual(counts(0, 0, 0), load(HEAD))

    def test_sku_in_store_is_skipped(self):
        text = HEAD + "EXS-0001,Other,Hardware,3.0,1\n"
        store = make_store()
        self.assertEqual(counts(0, 1, 0), load(text, store))
        self.assertEqual("Old", store.products["EXS-0001"].name)

    def test_sku_twice_in_file_is_skipped(self):
        self.assertEqual(counts(1, 1, 0), load(HEAD + GOOD + GOOD))

    def test_bad_sku_format_rejected(self):
        text = HEAD + "bolt,Bolt,Hardware,2.5,10\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_blank_name_rejected(self):
        text = HEAD + "NEW-0001,,Hardware,2.5,10\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_negative_price_rejected(self):
        text = HEAD + "NEW-0001,Bolt,Hardware,-2.5,10\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_price_not_a_number_rejected(self):
        text = HEAD + "NEW-0001,Bolt,Hardware,cheap,10\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_negative_quantity_rejected(self):
        text = HEAD + "NEW-0001,Bolt,Hardware,2.5,-3\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_quantity_not_a_whole_number_rejected(self):
        text = HEAD + "NEW-0001,Bolt,Hardware,2.5,1.5\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_unknown_category_rejected(self):
        text = HEAD + "NEW-0001,Bolt,Garden,2.5,10\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_rejected_row_adds_nothing(self):
        store = make_store()
        load(HEAD + "NEW-0001,Bolt,Garden,2.5,10\n", store)
        self.assertEqual(["EXS-0001"], list(store.products))

    def test_cost_column_is_used(self):
        text = "sku,name,category,price,quantity,cost\n" \
               "NEW-0001,Bolt,Hardware,2.5,10,1.25\n"
        store = make_store()
        self.assertEqual(counts(1, 0, 0), load(text, store))
        self.assertEqual(1.25, store.products["NEW-0001"].cost)

    def test_mixed_file(self):
        text = (HEAD + GOOD + "EXS-0001,Old,Hardware,1,1\n"
                + "bad,Bolt,Hardware,2.5,10\n")
        self.assertEqual(counts(1, 1, 1), load(text))
