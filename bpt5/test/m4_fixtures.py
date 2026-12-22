"""Shared test data for M4 transfer_stock tests (Member 2)."""
import copy
from stock_control.models import Batch, Product, Transfer, Warehouse
from stock_control.store import Store

TODAY = "2026-11-23"
SKU = "PIP-0001"
UNKNOWN_SKU = "XYZ-9999"
MAIN_QTY = 50
NORTH_QTY = 5


def make_store():
    store = Store()
    store.warehouses = {
        "MAIN": Warehouse("MAIN", "Main warehouse"),
        "NORTH": Warehouse("NORTH", "North warehouse"),
    }
    store.products = {
        SKU: Product(
            SKU, "Copper pipe 15mm", "Plumbing", 9.99, cost=6.0,
            quantity=MAIN_QTY + NORTH_QTY,
            stock_by_warehouse={"MAIN": MAIN_QTY, "NORTH": NORTH_QTY}),
    }
    return store


def add_transfer(store, status, quantity=10, transfer_id="TR0001"):
    store.products[SKU].stock_by_warehouse["MAIN"] -= quantity
    store.transfers[transfer_id] = Transfer(
        transfer_id, SKU, quantity, "MAIN", "NORTH", status)
    return store


def stock(store, warehouse):
    return store.products[SKU].stock_by_warehouse.get(warehouse, 0)


def snapshot(store):
    return copy.deepcopy(store)


def batch_store():
    """MAIN has 50 pipes in B1 (20, use-by 30 Nov) and B2 (30, use-by
    31 Dec); NORTH has 5 in B3."""
    store = make_store()
    store.batches = [
        Batch("B1", SKU, "MAIN", 20, "2026-11-01", "2026-11-30"),
        Batch("B2", SKU, "MAIN", 30, "2026-11-05", "2026-12-31"),
        Batch("B3", SKU, "NORTH", 5, "2026-11-10", "2027-01-31"),
    ]
    return store


def batch_total(store, warehouse):
    return sum(b.quantity for b in store.batches if b.warehouse == warehouse)


def delivered_store():
    """20 pipes in MAIN from two deliveries: B1 10 at 2 pounds and B2 10 at
    4 pounds, each with its received quantity saved."""
    store = make_store()
    product = store.products[SKU]
    product.quantity = 20
    product.stock_by_warehouse = {"MAIN": 20, "NORTH": 0}
    store.batches = [
        Batch("B1", SKU, "MAIN", 10, "2026-11-01", None, 2.0, 10),
        Batch("B2", SKU, "MAIN", 10, "2026-11-02", None, 4.0, 10),
    ]
    return store


def received_total(store):
    return sum(b.received_quantity for b in store.batches
               if b.received_quantity is not None)
