"""Shared test data for M2 issue_stock tests (Member 2)."""
import copy
from stock_control.models import Batch, Product, Reservation, Warehouse
from stock_control.store import Store

TODAY = "2026-11-11"
SKU = "PIP-0001"
OTHER_SKU = "TAP-0001"
UNKNOWN_SKU = "XYZ-9999"
YESTERDAY = "2026-11-10"
TOMORROW = "2026-11-12"
MAIN_QTY = 10


def make_store():
    store = Store()
    store.warehouses = {
        "MAIN": Warehouse("MAIN", "Main warehouse"),
        "NORTH": Warehouse("NORTH", "North warehouse"),
    }
    store.products = {
        SKU: Product(
            SKU, "Copper pipe 15mm", "Plumbing", 9.99, cost=6.0,
            quantity=MAIN_QTY, stock_by_warehouse={"MAIN": MAIN_QTY}),
        OTHER_SKU: Product(
            OTHER_SKU, "Basin tap", "Plumbing", 24.0, cost=15.0,
            quantity=5, stock_by_warehouse={"MAIN": 5}),
    }
    store.batches = [
        Batch("B0001", SKU, "MAIN", 4, "2026-11-01", "2026-12-20"),
        Batch("B0002", SKU, "MAIN", 3, "2026-11-05", "2026-11-20"),
        Batch("B0003", SKU, "MAIN", 2, "2026-10-01", None),
        Batch("B0004", OTHER_SKU, "MAIN", 5, "2026-11-02", "2026-11-15"),
    ]
    return store


def batch(store, batch_id):
    return next(b for b in store.batches if b.batch_id == batch_id)


def snapshot(store):
    return copy.deepcopy(store)


def add_hold(store, quantity, expires=TOMORROW, status="active", sku=SKU):
    rid = f"RS{len(store.reservations) + 1:04d}"
    store.reservations[rid] = Reservation(
        rid, sku, quantity, "Customer", "2026-11-01", expires, status)
    return store.reservations[rid]


def add_expired_batch(store, quantity, use_by=YESTERDAY, warehouse="MAIN"):
    store.batches.append(
        Batch("B0005", SKU, warehouse, quantity, "2026-10-01", use_by))
    product = store.products[SKU]
    product.quantity += quantity
    product.stock_by_warehouse[warehouse] = (
        product.stock_by_warehouse.get(warehouse, 0) + quantity)
    return store.batches[-1]
