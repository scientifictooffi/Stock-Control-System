"""Shared test data for M9 get_movements tests (Member 2)."""
import copy
from stock_control.models import Movement, Warehouse
from stock_control.movements.history import get_movements
from stock_control.store import Store

DRILL = "DRL-0001"
SAW = "SAW-0001"


def make_store():
    store = Store()
    store.warehouses = {
        "MAIN": Warehouse("MAIN", "Main warehouse"),
        "NORTH": Warehouse("NORTH", "North warehouse"),
    }
    store.movements = [
        Movement("MV0001", DRILL, "receive", 10, "MAIN", "2026-12-01"),
        Movement("MV0002", DRILL, "issue", 3, "MAIN", "2026-12-03"),
        Movement("MV0003", SAW, "receive", 5, "MAIN", "2026-12-03"),
        Movement("MV0004", DRILL, "transfer in", 2, "NORTH", "2026-12-05"),
        Movement("MV0005", DRILL, "adjust", -1, "MAIN", "2026-12-08"),
        Movement("MV0006", SAW, "issue", 1, "NORTH", "2026-12-10"),
        Movement("MV0007", DRILL, "transfer out", 2, "MAIN", ""),
    ]
    return store


def ids(movements):
    return [m.movement_id for m in movements]


def history(store, **filters):
    return ids(get_movements(store, **filters))


def snapshot(store):
    return copy.deepcopy(store)
