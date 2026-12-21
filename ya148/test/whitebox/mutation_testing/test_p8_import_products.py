"""P8 import_products - white-box: mutation testing (Lecture 10).

Tools: unittest and the local mutation runner. Mutant IDs match README_p8.md.
"""
# the csv files are written with tempfile, see
# https://docs.python.org/3/library/tempfile.html#tempfile.TemporaryDirectory
import os
import tempfile
import unittest
from unittest.mock import patch

from stock_control.models import Category, Product
from stock_control.products.importer import import_products
from stock_control.store import Store

HEAD = "sku,name,category,price,quantity\n"
GOOD = "NEW-0001,Bolt,Hardware,2.5,10\n"
DUPLICATE = "EXS-0001,Old,Hardware,1.0,5\n"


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
        with open(path, "w", newline="", encoding="utf-8") as csv_file:
            csv_file.write(text)
        return import_products(store, path)


def counts(added, skipped, rejected):
    return {"added": added, "skipped": skipped, "rejected": rejected}


class TestImportProductsMutants(unittest.TestCase):

    # Mutant 1: `heading not in names` to `heading in names`
    def test_m1_missing_heading(self):
        with self.assertRaisesRegex(ValueError, "missing heading price"):
            load("sku,name,category,quantity\n")
        self.assertEqual(counts(1, 0, 0), load(HEAD + GOOD))

    # Mutant 2: delete `continue` after the skip
    def test_m2_duplicate_is_only_skipped(self):
        self.assertEqual(counts(0, 1, 0), load(HEAD + DUPLICATE))

    # Mutant 3: `except (ValueError, TypeError)` to `except ValueError`
    def test_m3_short_row_is_rejected(self):
        self.assertEqual(counts(0, 0, 1),
                         load(HEAD + "NEW-0002,Bolt,Hardware\n"))

    # Mutant 4: `int(row["quantity"])` to `float(row["quantity"])`
    def test_m4_quantity_must_be_whole(self):
        self.assertEqual(counts(0, 0, 1),
                         load(HEAD + "NEW-0002,Bolt,Hardware,2.5,1.5\n"))

    # Mutant 5: `cost = 0.0` to `cost = 1.0`
    def test_m5_default_cost(self):
        store = make_store()
        load(HEAD + GOOD, store)
        self.assertEqual(0.0, store.products["NEW-0001"].cost)

    # Mutant 6: `rejected += 1` to `rejected += 0`
    def test_m6_rejected_is_counted(self):
        self.assertEqual(counts(0, 0, 1),
                         load(HEAD + "bad,Bolt,Hardware,2.5,10\n"))

    # Mutant 7: `reader.fieldnames or []` to `reader.fieldnames`
    def test_m7_empty_file(self):
        with self.assertRaisesRegex(ValueError, "missing heading"):
            load("")

    # Mutant 8: `row.get("cost")` to `row["cost"]`
    def test_m8_no_cost_column(self):
        self.assertEqual(counts(1, 0, 0), load(HEAD + GOOD))

    # Mutant 9: `float(row["cost"])` to `row["cost"]`
    def test_m9_cost_is_a_number(self):
        store = make_store()
        load(HEAD.strip() + ",cost\n" + "NEW-0001,Bolt,Hardware,2.5,10,1.25\n",
             store)
        self.assertEqual(1.25, store.products["NEW-0001"].cost)

    # Mutant 10: `skipped += 1` to `added += 1`
    def test_m10_skipped_is_counted(self):
        result = load(HEAD + DUPLICATE + GOOD)
        self.assertEqual(1, result["skipped"])
        self.assertEqual(1, result["added"])

    # M11. Universal newline translation would change a quoted field.
    def test_m11_preserve_embedded_crlf(self):
        store = make_store()
        row = 'NEW-0001,"Bolt\r\nM8",Hardware,2.5,10\r\n'
        self.assertEqual(counts(1, 0, 0), load(HEAD + row, store))
        self.assertEqual("Bolt\r\nM8", store.products["NEW-0001"].name)

    # M12. Explicit UTF-8 keeps the import independent of the OS locale.
    def test_m12_explicit_utf8(self):
        store = make_store()
        with patch("stock_control.products.importer.open",
                   wraps=open) as reader:
            load(HEAD + GOOD.replace("Bolt", "Écrou"), store)
        self.assertEqual("Écrou", store.products["NEW-0001"].name)
        self.assertEqual("utf-8", reader.call_args.kwargs.get("encoding"))
