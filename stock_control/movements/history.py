from datetime import date

from stock_control.movements.receiving import _parse_date
from stock_control.store import Store


def _day(text):
    try:
        return date.fromisoformat(text)
    except (TypeError, ValueError):
        return None


def get_movements(
        store: Store, sku=None, warehouse=None, movement_type=None,
        start_date=None, end_date=None):
    """M9 (Member 2): As a warehouse manager, I want to view the movement
    history of a product's stock so that I can trace where items have gone.

    Rules:
        1. Filter by product, warehouse, type and dates
        2. Start date cannot be after end date
        3. Newest first
        4. Message if nothing is found
    """
    if warehouse is not None and warehouse not in store.warehouses:
        raise ValueError(f"warehouse {warehouse} does not exist")
    if movement_type is not None and (
            not isinstance(movement_type, str) or not movement_type.strip()):
        raise ValueError("movement type must be text")
    start = end = None
    if start_date is not None:
        start = _parse_date(start_date, "start date")
    if end_date is not None:
        end = _parse_date(end_date, "end date")
    if start is not None and end is not None and start > end:
        raise ValueError("start date cannot be after end date")

    found = []
    for movement in store.movements:
        if sku is not None and movement.sku != sku:
            continue
        if warehouse is not None and movement.warehouse != warehouse:
            continue
        if (movement_type is not None and movement.movement_type.lower()
                != movement_type.strip().lower()):
            continue
        day = _day(movement.date)
        if (start is not None or end is not None) and day is None:
            continue
        if start is not None and day < start:
            continue
        if end is not None and day > end:
            continue
        found.append(movement)

    if not found:
        raise LookupError("no movements match the filters")
    return sorted(found, key=lambda m: (_day(m.date) or date.min,
                                        m.movement_id), reverse=True)
