"""P8 import_products - white-box: statement coverage
(Lecture 10, coverage.py).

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


# every statement of import_products runs in at least one of these tests
class TestImportProductsStatements(unittest.TestCase):

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            import_products(make_store(), "nothing_here.csv")

    def test_missing_heading_raises(self):
        with self.assertRaises(ValueError):
            load("sku,name,category,price\n")

    def test_row_added_without_cost(self):
        self.assertEqual(counts(1, 0, 0), load(HEAD + GOOD))

    def test_row_added_with_cost(self):
        text = "sku,name,category,price,quantity,cost\n" \
               "NEW-0001,Bolt,Hardware,2.5,10,1.5\n"
        store = make_store()
        self.assertEqual(counts(1, 0, 0), load(text, store))
        self.assertEqual(1.5, store.products["NEW-0001"].cost)

    def test_row_skipped(self):
        text = HEAD + "EXS-0001,Old,Hardware,1,1\n"
        self.assertEqual(counts(0, 1, 0), load(text))

    def test_row_rejected(self):
        text = HEAD + "NEW-0001,Bolt,Hardware,0,10\n"
        self.assertEqual(counts(0, 0, 1), load(text))
