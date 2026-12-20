"""Shared test data for M8 process_return tests (Member 2)."""
import copy
from stock_control.models import Product, Warehouse
from stock_control.movements.returns import process_return
from stock_control.store import Store

DRILL = "DRL-0001"
UNKNOWN_SKU = "XYZ-9999"
SALE = "2026-12-01"
TODAY = "2026-12-13"


def make_store():
    store = Store()
    store.warehouses = {
        "MAIN": Warehouse("MAIN", "Main warehouse"),
        "NORTH": Warehouse("NORTH", "North warehouse"),
    }
    store.products = {
        DRILL: Product(DRILL, "Drill", "Tools", 59.0, quantity=20,
                       stock_by_warehouse={"MAIN": 15, "NORTH": 5}),
    }
    return store


def give_back(store, quantity=1, sold=2, sale_date=SALE, return_date=TODAY,
              condition="good", warehouse="MAIN", sku=DRILL, user="counter"):
    return process_return(store, sku, quantity, sold, sale_date,
                          return_date, condition, warehouse, user)


def stock(store, warehouse="MAIN"):
    return store.products[DRILL].stock_by_warehouse.get(warehouse, 0)


def snapshot(store):
    return copy.deepcopy(store)
