"""P8 import_products - white-box: symbolic execution
(Lecture 11, research).

Tools: unittest, coverage.py; tree and path conditions in docs/research.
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


# Path conditions of import_products, one input per leaf (see
# docs/research/P8_import_products.md). The store holds EXS-0001 and the
# category Hardware. A row is looked at only when the file passed the
# heading check, the row loop is unrolled for 0, 1 and 2 rows.
class TestImportProductsSymbolic(unittest.TestCase):

    def test_leaf_file_missing(self):
        with self.assertRaises(FileNotFoundError):
            import_products(make_store(), "no_file_here.csv")

    def test_leaf_empty_file(self):
        # D1: no heading line, names = []
        with self.assertRaises(ValueError):
            load("")

    def test_leaf_headings_missing(self):
        # H: some heading not in names
        with self.assertRaises(ValueError):
            load("sku,name\nNEW-0001,Bolt\n")

    def test_leaf_no_rows(self):
        # !H and no row
        self.assertEqual(counts(0, 0, 0), load(HEAD))

    def test_leaf_row_skipped(self):
        # !H and SKU in store
        text = HEAD + "EXS-0001,Old,Hardware,1,1\n"
        self.assertEqual(counts(0, 1, 0), load(text))

    def test_leaf_cost_not_a_number(self):
        # !H and SKU not in store and COST given and float(COST) fails
        text = CSV_COST + "NEW-0001,Bolt,Hardware,2.5,10,abc\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_leaf_price_not_a_number(self):
        # ... and float(PRICE) fails
        text = HEAD + "NEW-0001,Bolt,Hardware,abc,10\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_leaf_quantity_not_a_number(self):
        # ... and int(QTY) fails
        text = HEAD + "NEW-0001,Bolt,Hardware,2.5,ten\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_leaf_field_missing_in_row(self):
        # ... and the row is short, QTY is None
        text = HEAD + "NEW-0001,Bolt,Hardware,2.5\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_leaf_add_product_refuses_sku(self):
        # ... and SKU does not match [A-Z]{3}-[0-9]{4}
        text = HEAD + "nope,Bolt,Hardware,2.5,10\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_leaf_add_product_refuses_name(self):
        # ... and NAME.strip() == ""
        text = HEAD + "NEW-0001, ,Hardware,2.5,10\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_leaf_add_product_refuses_price(self):
        # ... and PRICE <= 0
        text = HEAD + "NEW-0001,Bolt,Hardware,0,10\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_leaf_add_product_refuses_quantity(self):
        # ... and QTY < 0
        text = HEAD + "NEW-0001,Bolt,Hardware,2.5,-1\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_leaf_add_product_refuses_category(self):
        # ... and CATEGORY not in store.categories
        text = HEAD + "NEW-0001,Bolt,Garden,2.5,10\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_leaf_added_without_cost(self):
        # ... and every field is fine, no cost value
        self.assertEqual(counts(1, 0, 0), load(HEAD + GOOD))

    def test_leaf_added_with_cost(self):
        # ... and every field is fine, COST given
        text = CSV_COST + "NEW-0001,Bolt,Hardware,2.5,10,1.5\n"
        self.assertEqual(counts(1, 0, 0), load(text))

    # two rows, the second row depends on the first through the store
    def test_two_rows_same_symbolic_sku(self):
        # SKU1 == SKU2, row 1 added, so row 2 has SKU in store
        self.assertEqual(counts(1, 1, 0), load(HEAD + GOOD + GOOD))

    def test_two_rows_same_sku_first_rejected(self):
        # SKU1 == SKU2, row 1 rejected, so row 2 is checked again
        bad = "NEW-0001,Bolt,Hardware,0,10\n"
        self.assertEqual(counts(1, 0, 1), load(HEAD + bad + GOOD))
