from datetime import timedelta

from stock_control.models import Reservation
from stock_control.movements.receiving import _parse_date
from stock_control.store import Store


def _whole_above_zero(value):
    return (isinstance(value, int) and not isinstance(value, bool)
            and value > 0)


def reserve_stock(
        store: Store, sku, quantity, customer, today, hold_days=7,
        action='create', reservation_id=None):
    """M7 (Member 2): As a trade counter assistant, I want to hold stock for a
    customer who has paid a deposit so that I can make sure it is not sold to
    someone else.

    Rules:
        1. Free stock = in stock minus already held minus expired (M6)
        2. Refused if not enough is free
        3. Hold ends after X days
        4. Cancelling frees the stock
    """
    if action not in ("create", "cancel"):
        raise ValueError("action must be create or cancel")
    today_date = _parse_date(today, "today")

    if action == "cancel":
        reservation = store.reservations.get(reservation_id)
        if reservation is None:
            raise KeyError(f"reservation {reservation_id} does not exist")
        if (reservation.status != "active"
                or _parse_date(reservation.expires_date, "expiry date")
                <= today_date):
            raise ValueError("only an active hold can be cancelled")
        reservation.status = "cancelled"
        return reservation

    product = store.products.get(sku)
    if product is None:
        raise KeyError(f"product {sku} does not exist")
    if not _whole_above_zero(quantity):
        raise ValueError("quantity must be a whole number above 0")
    if not isinstance(customer, str) or not customer.strip():
        raise ValueError("customer name is required")
    if not _whole_above_zero(hold_days):
        raise ValueError("hold days must be a whole number above 0")

    held = 0
    ended = []
    for reservation in store.reservations.values():
        if reservation.sku != sku or reservation.status != "active":
            continue
        if _parse_date(reservation.expires_date, "expiry date") <= today_date:
            ended.append(reservation)
        else:
            held += reservation.quantity

    expired = 0
    for batch in store.batches:
        if (batch.sku == sku and batch.quantity > 0
                and batch.use_by_date is not None
                and _parse_date(batch.use_by_date, "use-by date")
                < today_date):
            expired += batch.quantity

    free = product.quantity - held - expired
    if quantity > free:
        raise ValueError(
            f"not enough free stock: {free} free, {quantity} requested")

    for reservation in ended:
        reservation.status = "expired"

    expires = (today_date + timedelta(days=hold_days)).isoformat()
    reservation = Reservation(
        store.next_id("RS", store.reservations), sku, quantity,
        customer.strip(), today, expires)
    store.reservations[reservation.reservation_id] = reservation
    return reservation
