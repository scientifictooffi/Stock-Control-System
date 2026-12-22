"""Shared test data for M7 reserve_stock tests (Member 2)."""
import copy
from stock_control.models import Batch, Product, Reservation, Warehouse
from stock_control.movements.reservations import reserve_stock
from stock_control.store import Store

TODAY = "2026-12-10"
CHAIR = "CHR-0001"
TABLE = "TBL-0001"
UNKNOWN_SKU = "XYZ-9999"


def make_store():
    store = Store()
    store.warehouses = {"MAIN": Warehouse("MAIN", "Main warehouse")}
    store.products = {
        CHAIR: Product(CHAIR, "Chair", "Furniture", 45.0, quantity=10,
                       stock_by_warehouse={"MAIN": 10}),
        TABLE: Product(TABLE, "Table", "Furniture", 120.0, quantity=4,
                       stock_by_warehouse={"MAIN": 4}),
    }
    store.reservations = {
        "RS0001": Reservation("RS0001", CHAIR, 3, "Ann", "2026-12-05",
                              "2026-12-12"),
        "RS0002": Reservation("RS0002", CHAIR, 2, "Ben", "2026-12-01",
                              "2026-12-08"),
        "RS0003": Reservation("RS0003", CHAIR, 4, "Cal", "2026-12-02",
                              "2026-12-20", "cancelled"),
        "RS0004": Reservation("RS0004", TABLE, 1, "Dee", "2026-12-08",
                              "2026-12-15"),
    }
    return store


def simple_store(stock=10, holds=()):
    store = Store()
    store.products = {CHAIR: Product(CHAIR, "Chair", "Furniture", 45.0,
                                     quantity=stock,
                                     stock_by_warehouse={"MAIN": stock})}
    for n, (quantity, expires, status) in enumerate(holds, 1):
        rid = f"RS{n:04d}"
        store.reservations[rid] = Reservation(
            rid, CHAIR, quantity, "Ann", "2026-12-01", expires, status)
    return store


def hold(store, sku=CHAIR, quantity=1, customer="Eve", today=TODAY,
         hold_days=7):
    return reserve_stock(store, sku, quantity, customer, today, hold_days)


def cancel(store, reservation_id, today=TODAY):
    return reserve_stock(store, None, None, None, today, action="cancel",
                         reservation_id=reservation_id)


def snapshot(store):
    return copy.deepcopy(store)


def expired_store(stock=10, expired=4, use_by="2026-12-09"):
    """10 chairs, of which a batch of 4 went past its use-by date."""
    store = simple_store(stock)
    store.batches = [
        Batch("B1", CHAIR, "MAIN", expired, "2026-11-01", use_by),
        Batch("B2", CHAIR, "MAIN", stock - expired, "2026-11-02", None),
    ]
    return store
