"""P8 import_products - black-box: boundary value analysis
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


def one_row(sku="NEW-0001", name="Bolt", category="Hardware", price="2.5",
            quantity="10"):
    return load(HEAD + f"{sku},{name},{category},{price},{quantity}\n")


class TestImportProductsBoundaries(unittest.TestCase):

    def test_price_zero_rejected(self):
        self.assertEqual(counts(0, 0, 1), one_row(price="0"))

    def test_price_just_above_zero_added(self):
        self.assertEqual(counts(1, 0, 0), one_row(price="0.01"))

    def test_price_just_below_zero_rejected(self):
        self.assertEqual(counts(0, 0, 1), one_row(price="-0.01"))

    def test_quantity_minus_one_rejected(self):
        self.assertEqual(counts(0, 0, 1), one_row(quantity="-1"))

    def test_quantity_zero_added(self):
        self.assertEqual(counts(1, 0, 0), one_row(quantity="0"))

    def test_quantity_one_added(self):
        self.assertEqual(counts(1, 0, 0), one_row(quantity="1"))

    def test_sku_three_digits_rejected(self):
        self.assertEqual(counts(0, 0, 1), one_row(sku="NEW-001"))

    def test_sku_four_digits_added(self):
        self.assertEqual(counts(1, 0, 0), one_row(sku="NEW-9999"))

    def test_sku_five_digits_rejected(self):
        self.assertEqual(counts(0, 0, 1), one_row(sku="NEW-00001"))

    def test_sku_two_letters_rejected(self):
        self.assertEqual(counts(0, 0, 1), one_row(sku="NE-0001"))

    def test_sku_four_letters_rejected(self):
        self.assertEqual(counts(0, 0, 1), one_row(sku="NEWS-0001"))

    def test_name_one_letter_added(self):
        self.assertEqual(counts(1, 0, 0), one_row(name="B"))

    def test_name_one_space_rejected(self):
        self.assertEqual(counts(0, 0, 1), one_row(name=" "))

    def test_zero_rows(self):
        self.assertEqual(counts(0, 0, 0), load(HEAD))

    def test_one_row(self):
        self.assertEqual(counts(1, 0, 0), load(HEAD + GOOD))

    def test_two_rows_same_sku(self):
        self.assertEqual(counts(1, 1, 0), load(HEAD + GOOD + GOOD))

    def test_last_heading_missing(self):
        with self.assertRaises(ValueError):
            load("sku,name,category,price\n")

    def test_first_heading_missing(self):
        with self.assertRaises(ValueError):
            load("name,category,price,quantity\n")

    def test_headings_in_other_order(self):
        text = "quantity,price,category,name,sku\n"
        self.assertEqual(counts(0, 0, 1), load(text + "1,2,Hardware,B,N-1\n"))
        row = "1,2,Hardware,B,NEW-0001\n"
        self.assertEqual(counts(1, 0, 0), load(text + row))

    # Lecture 8: random low value for price
    def test_random_low_price(self):
        self.assertEqual(counts(0, 0, 1),
                         one_row(price="-57"))

    # Lecture 8: random mid-range value for price
    def test_random_mid_price(self):
        self.assertEqual(counts(1, 0, 0),
                         one_row(price="350"))

    # Lecture 8: random high value for price
    def test_random_high_price(self):
        self.assertEqual(counts(1, 0, 0),
                         one_row(price="7654321"))

    # Lecture 8: random low value for quantity
    def test_random_low_quantity(self):
        self.assertEqual(counts(0, 0, 1),
                         one_row(quantity="-57"))

    # Lecture 8: random mid-range value for quantity
    def test_random_mid_quantity(self):
        self.assertEqual(counts(1, 0, 0),
                         one_row(quantity="350"))

    # Lecture 8: random high value for quantity
    def test_random_high_quantity(self):
        self.assertEqual(counts(1, 0, 0),
                         one_row(quantity="7654321"))
