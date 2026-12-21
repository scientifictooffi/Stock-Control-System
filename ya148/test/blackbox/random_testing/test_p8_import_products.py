"""P8 import_products - black-box: random testing (Lecture 9, Lab 9).

Tools: random module with a fixed seed, unittest, coverage.py.
"""
# the csv files are written with tempfile, see
# https://docs.python.org/3/library/tempfile.html#tempfile.TemporaryDirectory
import os
import random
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


SEED = 8008
RUNS = 60


def make_row(rng, number):
    # returns (csv line, expected result of that row)
    kind = rng.choice(["good", "good", "dup", "sku", "price", "quantity",
                       "category", "name"])
    sku = "ABC-" + f"{number:04d}"
    name, category, price, quantity = "Item", "Hardware", "2.5", "4"
    if kind == "dup":
        sku = "EXS-0001"
    elif kind == "sku":
        sku = f"x{number}"
    elif kind == "price":
        price = rng.choice(["0", "-1", "free"])
    elif kind == "quantity":
        quantity = rng.choice(["-5", "two"])
    elif kind == "category":
        category = "Garden"
    elif kind == "name":
        name = "  "
    line = f"{sku},{name},{category},{price},{quantity}\n"
    if kind == "good":
        return line, "added"
    if kind == "dup":
        return line, "skipped"
    return line, "rejected"


class TestImportProductsRandom(unittest.TestCase):

    def test_random_files_match_expected_counts(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            text = HEAD
            expected = counts(0, 0, 0)
            for number in range(rng.randint(0, 25)):
                line, outcome = make_row(rng, number)
                text += line
                expected[outcome] += 1
            store = make_store()
            result = load(text, store)
            self.assertEqual(expected, result)
            self.assertEqual(1 + expected["added"], len(store.products))

    def test_random_repeated_rows_are_skipped(self):
        rng = random.Random(SEED)
        for _ in range(RUNS):
            times = rng.randint(1, 10)
            result = load(HEAD + GOOD * times)
            self.assertEqual(counts(1, times - 1, 0), result)

    def test_random_headings_missing(self):
        rng = random.Random(SEED)
        names = ["sku", "name", "category", "price", "quantity"]
        for _ in range(20):
            kept = list(names)
            kept.remove(rng.choice(names))
            rng.shuffle(kept)
            with self.assertRaises(ValueError):
                load(",".join(kept) + "\n")
