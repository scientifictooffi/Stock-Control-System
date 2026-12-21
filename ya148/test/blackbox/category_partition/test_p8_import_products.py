"""P8 import_products - black-box: category partition (Lab 8, TSLGenerator).

Tools: TSLGenerator (frames), unittest, coverage.py.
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


def make_csv(rows, cost, row_kind, duplicate):
    # builds the file text for one frame of p8_import_products.tsl
    # row_kind "rejected" keeps the SKU and breaks the price, so the
    # Duplicate choice still decides which SKU the row carries
    head = HEAD.strip()
    extra = ""
    if cost:
        head += ",cost"
        extra = ",1.5"
    text = head + "\n"
    if rows == 0:
        return text
    sku = "EXS-0001" if duplicate == "store" else "NEW-0001"
    price = "abc" if row_kind == "rejected" else "2.5"
    text += f"{sku},Bolt,Hardware,{price},10{extra}\n"
    if rows == 3:
        if duplicate == "file":
            text += f"{sku},Bolt,Hardware,{price},10{extra}\n"
        else:
            text += f"NEW-0002,Nut,Hardware,1.5,2{extra}\n"
        text += f"NEW-0003,Washer,Hardware,0.5,50{extra}\n"
    return text


# frames follow p8_import_products.tsl, one test per frame
# rows: 0 = none, 1 = one, 3 = many. EXS-0001 is already in the store.
# "rejected" + "in store" is skipped, because the store check runs first
class TestImportProductsCategoryPartition(unittest.TestCase):

    def test_frame_file_does_not_exist(self):
        with self.assertRaises(FileNotFoundError):
            import_products(make_store(), "missing_file.csv")

    def test_frame_wrong_headings(self):
        with self.assertRaises(ValueError):
            load("sku,title,category,price,quantity\n" + GOOD)

    def test_frame_none(self):
        self.assertEqual(counts(0, 0, 0), load(make_csv(0, False, "", "")))

    def test_frame_one_valid_no_duplicate_no_cost(self):
        text = make_csv(1, False, "valid", "none")
        self.assertEqual(counts(1, 0, 0), load(text))

    def test_frame_one_valid_no_duplicate_cost(self):
        text = make_csv(1, True, "valid", "none")
        self.assertEqual(counts(1, 0, 0), load(text))

    def test_frame_one_valid_in_store_no_cost(self):
        text = make_csv(1, False, "valid", "store")
        self.assertEqual(counts(0, 1, 0), load(text))

    def test_frame_one_valid_in_store_cost(self):
        text = make_csv(1, True, "valid", "store")
        self.assertEqual(counts(0, 1, 0), load(text))

    def test_frame_one_rejected_no_duplicate_no_cost(self):
        text = make_csv(1, False, "rejected", "none")
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_frame_one_rejected_no_duplicate_cost(self):
        text = make_csv(1, True, "rejected", "none")
        self.assertEqual(counts(0, 0, 1), load(text))

    def test_frame_one_rejected_in_store_no_cost(self):
        text = make_csv(1, False, "rejected", "store")
        self.assertEqual(counts(0, 1, 0), load(text))

    def test_frame_one_rejected_in_store_cost(self):
        text = make_csv(1, True, "rejected", "store")
        self.assertEqual(counts(0, 1, 0), load(text))

    def test_frame_many_valid_no_duplicate_no_cost(self):
        text = make_csv(3, False, "valid", "none")
        self.assertEqual(counts(3, 0, 0), load(text))

    def test_frame_many_valid_no_duplicate_cost(self):
        text = make_csv(3, True, "valid", "none")
        self.assertEqual(counts(3, 0, 0), load(text))

    def test_frame_many_valid_in_store_no_cost(self):
        text = make_csv(3, False, "valid", "store")
        self.assertEqual(counts(2, 1, 0), load(text))

    def test_frame_many_valid_in_store_cost(self):
        text = make_csv(3, True, "valid", "store")
        self.assertEqual(counts(2, 1, 0), load(text))

    def test_frame_many_valid_twice_in_file_no_cost(self):
        text = make_csv(3, False, "valid", "file")
        self.assertEqual(counts(2, 1, 0), load(text))

    def test_frame_many_valid_twice_in_file_cost(self):
        text = make_csv(3, True, "valid", "file")
        self.assertEqual(counts(2, 1, 0), load(text))

    def test_frame_many_rejected_no_duplicate_no_cost(self):
        text = make_csv(3, False, "rejected", "none")
        self.assertEqual(counts(2, 0, 1), load(text))

    def test_frame_many_rejected_no_duplicate_cost(self):
        text = make_csv(3, True, "rejected", "none")
        self.assertEqual(counts(2, 0, 1), load(text))

    def test_frame_many_rejected_in_store_no_cost(self):
        text = make_csv(3, False, "rejected", "store")
        self.assertEqual(counts(2, 1, 0), load(text))

    def test_frame_many_rejected_in_store_cost(self):
        text = make_csv(3, True, "rejected", "store")
        self.assertEqual(counts(2, 1, 0), load(text))

    def test_frame_many_rejected_twice_in_file_no_cost(self):
        text = make_csv(3, False, "rejected", "file")
        self.assertEqual(counts(1, 0, 2), load(text))

    def test_frame_many_rejected_twice_in_file_cost(self):
        text = make_csv(3, True, "rejected", "file")
        self.assertEqual(counts(1, 0, 2), load(text))
