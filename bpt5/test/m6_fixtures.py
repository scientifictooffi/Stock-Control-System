"""Shared test data for M6 check_expiry tests (Member 2)."""
import copy
from stock_control.models import Batch, Product, Warehouse
from stock_control.store import Store

TODAY = "2026-11-30"
MILK = "MLK-0001"
BREAD = "BRD-0001"


def make_store():
    store = Store()
    store.warehouses = {
        "MAIN": Warehouse("MAIN", "Main warehouse"),
        "NORTH": Warehouse("NORTH", "North warehouse"),
    }
    store.products = {
        MILK: Product(MILK, "Milk", "Dairy", 1.2, quantity=40,
                      stock_by_warehouse={"MAIN": 30, "NORTH": 10}),
        BREAD: Product(BREAD, "Bread", "Bakery", 1.0, quantity=5,
                       stock_by_warehouse={"MAIN": 5}),
    }
    store.batches = [
        Batch("B1", MILK, "MAIN", 10, "2026-11-01", "2026-11-28"),
        Batch("B2", MILK, "MAIN", 8, "2026-11-10", "2026-11-30"),
        Batch("B3", MILK, "MAIN", 12, "2026-11-20", "2026-12-07"),
        Batch("B4", MILK, "NORTH", 10, "2026-11-25", "2027-01-30"),
        Batch("B5", BREAD, "MAIN", 5, "2026-11-29", None),
        Batch("B6", BREAD, "MAIN", 0, "2026-10-01", "2026-11-01"),
    ]
    return store


def one_batch_store(use_by, quantity=10, stock=10):
    store = Store()
    store.warehouses = {"MAIN": Warehouse("MAIN", "Main warehouse")}
    store.products = {MILK: Product(MILK, "Milk", "Dairy", 1.2,
                                    quantity=stock,
                                    stock_by_warehouse={"MAIN": stock})}
    store.batches = [Batch("B1", MILK, "MAIN", quantity, "2026-11-01",
                           use_by)]
    return store


def ids(lines):
    return [line["batch_id"] for line in lines]


def snapshot(store):
    return copy.deepcopy(store)


def transit_store(use_by="2026-11-28"):
    """One milk batch of 10 still travelling under transfer TR0001."""
    store = one_batch_store(use_by, stock=0)
    store.batches[0].warehouse = "TR0001"
    return store
