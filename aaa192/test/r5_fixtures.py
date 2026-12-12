"""Shared test data for R5 abc_classify tests (Member 4)."""
from stock_control.models import Product
from stock_control.reporting.analysis import abc_classify
from stock_control.store import Store


# product = (sku, price)
def make_store(products=()):
    store = Store()
    for sku, price in products:
        store.products[sku] = Product(sku, sku, "Tools", price)
    return store


# sales value over the year: drill 700, saw 100, tape 10, nut 0 (total 810)
def tools_store():
    return make_store([("DRL-0001", 70.0), ("SAW-0001", 10.0),
                       ("TAP-0001", 2.0), ("NUT-0001", 0.5)])


TOOLS_SALES = {"DRL-0001": 10, "SAW-0001": 10, "TAP-0001": 5}


def classes(store, sales, **limits):
    return [(line["sku"], line["class"])
            for line in abc_classify(store, sales, **limits)]
