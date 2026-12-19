"""Shared test data for M5 reconcile_count tests (Member 2)."""
import copy
from stock_control.models import Product, Warehouse
from stock_control.store import Store

TODAY = "2026-11-25"
PIPE = "PIP-0001"
TAP = "TAP-0001"
VALVE = "VAL-0001"
BOX = "BOX-0001"
UNKNOWN_SKU = "XYZ-9999"


def product(sku, stock):
    return Product(sku, sku, "Plumbing", 5.0, quantity=sum(stock.values()),
                   stock_by_warehouse=dict(stock))


def make_store():
    store = Store()
    store.warehouses = {
        "MAIN": Warehouse("MAIN", "Main warehouse"),
        "NORTH": Warehouse("NORTH", "North warehouse"),
    }
    store.products = {
        PIPE: product(PIPE, {"MAIN": 100}),
        TAP: product(TAP, {"MAIN": 50}),
        VALVE: product(VALVE, {"MAIN": 0}),
        BOX: product(BOX, {"NORTH": 20}),
    }
    return store


def statuses(result):
    return {line["sku"]: line["status"] for line in result["lines"]}


def snapshot(store):
    return copy.deepcopy(store)
