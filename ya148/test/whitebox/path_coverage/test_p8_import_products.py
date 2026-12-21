"""P8 import_products - white-box: path coverage (Lecture 9, basis paths).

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


# paths through import_products (the row loop is counted as 0, 1 or 2 turns)
#   P1  open fails                                    FileNotFoundError
#   P2  empty file                                    ValueError
#   P3  heading missing                               ValueError
#   P4  all headings, 0 rows                          0 0 0
#   P5  1 row: skip
#   P6  1 row: added, no cost
#   P7  1 row: added, cost
#   P8  1 row: rejected
#   P9  2 rows: skip then added
#   P10 2 rows: added then skip (same sku)
#   P11 2 rows: rejected then added
#   P12 2 rows: added then rejected
class TestImportProductsPaths(unittest.TestCase):

    def test_p1_no_file(self):
        with self.assertRaises(FileNotFoundError):
            import_products(make_store(), "gone.csv")

    def test_p2_empty_file(self):
        with self.assertRaises(ValueError):
            load("")

    def test_p3_heading_missing(self):
        with self.assertRaises(ValueError):
            load("sku,name,category,price\nNEW-0001,Bolt,Hardware,2\n")

    def test_p4_no_rows(self):
        self.assertEqual(counts(0, 0, 0), load(HEAD))

    def test_p5_skip(self):
        self.assertEqual(
            counts(0, 1, 0), load(HEAD + "EXS-0001,Old,Hardware,1,1\n"))

    def test_p6_added(self):
        self.assertEqual(counts(1, 0, 0), load(HEAD + GOOD))

    def test_p7_added_with_cost(self):
        text = "sku,name,category,price,quantity,cost\n" \
               "NEW-0001,Bolt,Hardware,2.5,10,1\n"
        self.assertEqual(counts(1, 0, 0), load(text))

    def test_p8_rejected(self):
        self.assertEqual(
            counts(0, 0, 1), load(HEAD + "NEW-0001,,Hardware,2.5,10\n"))

    def test_p9_skip_then_added(self):
        text = HEAD + "EXS-0001,Old,Hardware,1,1\n" + GOOD
        self.assertEqual(counts(1, 1, 0), load(text))

    def test_p10_added_then_skip(self):
        self.assertEqual(counts(1, 1, 0), load(HEAD + GOOD + GOOD))

    def test_p11_rejected_then_added(self):
        text = HEAD + "NEW-0002,Nut,Garden,1,1\n" + GOOD
        self.assertEqual(counts(1, 0, 1), load(text))

    def test_p12_added_then_rejected(self):
        text = HEAD + GOOD + "NEW-0002,Nut,Hardware,-1,1\n"
        self.assertEqual(counts(1, 0, 1), load(text))
