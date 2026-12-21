"""P8 import_products - white-box: concolic testing (Lecture 11, research).

Tools: unittest, coverage.py; iterations in docs/research.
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


# Concolic run of import_products, see docs/research/P8_import_products.md.
# Each test is one iteration: run it, note the branches taken, negate the
# last new one and solve for the next input.
class TestImportProductsConcolic(unittest.TestCase):

    def test_iteration_0_seed_one_good_row(self):
        # path: file opens, headings ok, row loop, sku not in store,
        # no cost, add_product fine
        self.assertEqual(counts(1, 0, 0), load(HEAD + GOOD))

    def test_iteration_1_negate_add_fine(self):
        # price must be <= 0 -> add_product raises -> rejected
        text = HEAD + "NEW-0001,Bolt,Hardware,0,10\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_iteration_2_negate_no_cost(self):
        # cost column has a value -> float(cost) is called
        text = CSV_COST + "NEW-0001,Bolt,Hardware,2.5,10,0.75\n"
        store = make_store()
        self.assertEqual(counts(1, 0, 0), load(text, store))
        self.assertEqual(0.75, store.products["NEW-0001"].cost)

    def test_iteration_3_negate_float_cost_works(self):
        # cost text is not a number -> exception -> rejected
        text = CSV_COST + "NEW-0001,Bolt,Hardware,2.5,10,x\n"
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_iteration_4_negate_sku_not_in_store(self):
        # sku must be in the store -> skipped
        text = HEAD + "EXS-0001,Old,Hardware,1,1\n"
        self.assertEqual(counts(0, 1, 0), load(text))

    def test_iteration_5_negate_more_rows(self):
        # the row loop must end at once -> no rows
        self.assertEqual(counts(0, 0, 0), load(HEAD))

    def test_iteration_6_negate_all_headings_found(self):
        # one heading must be missing -> ValueError
        with self.assertRaises(ValueError):
            load("sku,name,category,price\n" + GOOD)

    def test_iteration_7_negate_fieldnames_given(self):
        # no first line at all -> fieldnames is None
        with self.assertRaises(ValueError):
            load("")

    def test_iteration_8_negate_file_opens(self):
        with self.assertRaises(FileNotFoundError):
            import_products(make_store(), "does_not_exist.csv")

    def test_iteration_9_second_row_same_sku(self):
        # from iteration 0: a second row with the same sku, sku is now
        # in the store because iteration 0 added it
        self.assertEqual(counts(1, 1, 0), load(HEAD + GOOD + GOOD))
