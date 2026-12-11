import csv

from stock_control.products.catalogue import add_product
from stock_control.store import Store

# References:
# csv.DictReader reads each row as a dictionary with the headings as keys:
# https://docs.python.org/3/library/csv.html#csv.DictReader
# open() with newline="" is what the csv module expects:
# https://docs.python.org/3/library/functions.html#open
# float() and int() raise ValueError for text that is not a number:
# https://docs.python.org/3/library/functions.html#float

HEADINGS = ("sku", "name", "category", "price", "quantity")


def import_products(store, file_path, user=''):
    """P8 (Member 1): As an office administrator, I want to import products
    from a CSV file so that I can avoid typing every product in by hand.

    Rules:
        1. File must exist with the right headings
        2. Each row checked like P1
        3. Duplicates skipped
        4. Shows how many rows were added, skipped and rejected

    Headings are sku, name, category, price, quantity and an optional cost.
    Returns {"added": n, "skipped": n, "rejected": n}. Raises
    FileNotFoundError when the file is missing and ValueError when a
    heading is missing.
    """
    added = 0
    skipped = 0
    rejected = 0
    with open(file_path, newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)
        names = reader.fieldnames or []
        for heading in HEADINGS:
            if heading not in names:
                raise ValueError(f"missing heading {heading}")
        for row in reader:
            # a SKU added earlier in the same file is in the store too
            if row["sku"] in store.products:
                skipped += 1
                continue
            try:
                cost = 0.0
                if row.get("cost"):
                    cost = float(row["cost"])
                add_product(store, row["sku"], row["name"], row["category"],
                            float(row["price"]), int(row["quantity"]), cost)
                added += 1
            except (ValueError, TypeError):
                rejected += 1
    return {"added": added, "skipped": skipped, "rejected": rejected}
