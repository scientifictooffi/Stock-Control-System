"""P8 import_products - white-box: loop testing (Lecture 9).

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


# import_products has two loops. The heading loop runs over 5 fixed names,
# the row loop runs once for every row in the file.
class TestImportProductsRowLoop(unittest.TestCase):

    def test_cost_resets_each_row_even_after_a_rejection(self):
        store = make_store()
        text = (HEAD.strip() + ",cost\n"
                "NEW-0001,Bolt,Hardware,2.5,10,1.25\n"
                "NEW-0002,Nut,Hardware,2.5,10,invalid\n"
                "NEW-0003,Pin,Hardware,2.5,10,\n")
        self.assertEqual(counts(2, 0, 1), load(text, store))
        self.assertEqual(1.25, store.products["NEW-0001"].cost)
        self.assertNotIn("NEW-0002", store.products)
        self.assertEqual(0.0, store.products["NEW-0003"].cost)

    def test_zero_rows(self):
        self.assertEqual(counts(0, 0, 0), load(HEAD))

    def test_one_row(self):
        self.assertEqual(counts(1, 0, 0), load(HEAD + GOOD))

    def test_two_rows(self):
        text = HEAD + GOOD + "NEW-0002,Nut,Hardware,1.5,2\n"
        self.assertEqual(counts(2, 0, 0), load(text))

    def test_many_rows(self):
        text = HEAD
        for number in range(1, 201):
            text += f"ABC-{number:04d},Item,Hardware,1.5,2\n"
        store = make_store()
        self.assertEqual(counts(200, 0, 0), load(text, store))
        self.assertEqual(201, len(store.products))

    def test_many_rows_all_skipped(self):
        text = HEAD + "EXS-0001,Old,Hardware,1,1\n" * 50
        self.assertEqual(counts(0, 50, 0), load(text))

    def test_many_rows_all_rejected(self):
        text = HEAD + "NEW-0001,Bolt,Hardware,0,1\n" * 50
        self.assertEqual(counts(0, 0, 50), load(text))

    def test_skip_in_the_middle_does_not_stop_the_loop(self):
        text = (HEAD + GOOD + "EXS-0001,Old,Hardware,1,1\n"
                + "NEW-0002,Nut,Hardware,1.5,2\n")
        self.assertEqual(counts(2, 1, 0), load(text))

    def test_reject_in_the_middle_does_not_stop_the_loop(self):
        text = (HEAD + GOOD + "NEW-0003,Nut,Garden,1.5,2\n"
                + "NEW-0002,Nut,Hardware,1.5,2\n")
        self.assertEqual(counts(2, 0, 1), load(text))


class TestImportProductsHeadingLoop(unittest.TestCase):

    def test_first_heading_missing_stops_at_once(self):
        with self.assertRaises(ValueError):
            load("name,category,price,quantity\n")

    def test_last_heading_missing_after_four_checks(self):
        with self.assertRaises(ValueError):
            load("sku,name,category,price\n")

    def test_all_five_headings_found(self):
        self.assertEqual(counts(0, 0, 0), load(HEAD))

    def test_extra_heading_is_fine(self):
        text = "id,sku,name,category,price,quantity\n"
        text += "1,NEW-0001,B,Hardware,2,3\n"
        self.assertEqual(counts(1, 0, 0), load(text))


# no fixed upper bound in the code, n = 20 is the chosen loop size
N = 20


class TestImportProductsRowLoopN(unittest.TestCase):

    def import_rows(self, count):
        text = HEAD
        for number in range(1, count + 1):
            text += f"ABC-{number:04d},Item,Hardware,1.5,2\n"
        store = make_store()
        self.assertEqual(counts(count, 0, 0), load(text, store))
        self.assertEqual(count + 1, len(store.products))
        self.assertIn(f"ABC-{count:04d}", store.products)

    def test_m_rows(self):
        self.import_rows(10)

    def test_n_minus_one_rows(self):
        self.import_rows(N - 1)

    def test_n_rows(self):
        self.import_rows(N)

    def test_n_plus_one_rows(self):
        self.import_rows(N + 1)

    def test_n_plus_one_rows_last_one_rejected(self):
        text = HEAD
        for number in range(1, N + 1):
            text += f"ABC-{number:04d},Item,Hardware,1.5,2\n"
        text += "ABC-9999,Item,Hardware,0,2\n"
        store = make_store()
        self.assertEqual(counts(N, 0, 1), load(text, store))
        self.assertEqual(N + 1, len(store.products))
