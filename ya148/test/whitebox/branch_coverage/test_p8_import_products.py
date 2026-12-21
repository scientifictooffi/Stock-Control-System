"""P8 import_products - white-box: branch coverage (Lecture 10, coverage.py).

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


# branches of import_products
#   B1 fieldnames is None            T: empty file      F: has headings
#   B2 heading not in names          T: raise           F: all headings found
#   B3 for row in reader             T: one more row    F: no more rows
#   B4 sku already in store          T: skip            F: try the row
#   B5 cost column has a value       T: float(cost)     F: cost stays 0.0
#   B6 add_product / conversion fails  T: rejected      F: added
class TestImportProductsBranches(unittest.TestCase):

    def test_b1_true_empty_file(self):
        with self.assertRaises(ValueError):
            load("")

    def test_b1_false_b2_true_missing_heading(self):
        with self.assertRaises(ValueError):
            load("sku,name,category,quantity\n")

    def test_b2_false_b3_false_no_rows(self):
        self.assertEqual(counts(0, 0, 0), load(HEAD))

    def test_b3_true_b4_true_skip(self):
        text = HEAD + "EXS-0001,Old,Hardware,1,1\n"
        self.assertEqual(counts(0, 1, 0), load(text))

    def test_b4_false_b5_false_b6_false_added(self):
        self.assertEqual(counts(1, 0, 0), load(HEAD + GOOD))

    def test_b5_true_cost_given(self):
        text = "sku,name,category,price,quantity,cost\n" \
               "NEW-0001,Bolt,Hardware,2.5,10,0.5\n"
        store = make_store()
        self.assertEqual(counts(1, 0, 0), load(text, store))
        self.assertEqual(0.5, store.products["NEW-0001"].cost)

    def test_b5_false_cost_column_empty(self):
        text = "sku,name,category,price,quantity,cost\n" \
               "NEW-0001,Bolt,Hardware,2.5,10,\n"
        store = make_store()
        self.assertEqual(counts(1, 0, 0), load(text, store))
        self.assertEqual(0.0, store.products["NEW-0001"].cost)

    def test_b6_true_add_product_refuses(self):
        text = HEAD + "NEW-0001,Bolt,Garden,2.5,10\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_b6_true_conversion_fails(self):
        text = HEAD + "NEW-0001,Bolt,Hardware,x,10\n"
        self.assertEqual(counts(0, 0, 1), load(text))
