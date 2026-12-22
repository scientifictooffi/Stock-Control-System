from stock_control.models import Movement
from stock_control.movements.receiving import _parse_date
from stock_control.store import Store


def _use_by_order(batch):
    return (batch.use_by_date is None, batch.use_by_date or "",
            batch.received_date)


def issue_stock(
        store: Store, sku, quantity, warehouse, date, allow_partial=False,
        user=''):
    """M2 (Member 2): As a trade counter assistant, I want to record items that
    are sold or sent out so that I can keep the stock count correct.

    Rules:
        1. Quantity is more than 0
        2. Refused if not enough stock (unless part orders are allowed)
        3. Oldest use-by date goes first
        4. Stock never below 0
        5. Stock held for a customer (M7) cannot be issued
        6. Expired batches (M6) cannot be issued
    """
    product = store.products.get(sku)
    if product is None:
        raise KeyError(f"product {sku} does not exist")

    if (not isinstance(quantity, int) or isinstance(quantity, bool)
            or quantity <= 0):
        raise ValueError("quantity must be a whole number more than 0")

    if warehouse not in store.warehouses:
        raise ValueError(f"warehouse {warehouse} does not exist")

    today = _parse_date(date, "date")

    held = 0
    for reservation in store.reservations.values():
        if (reservation.sku == sku and reservation.status == "active"
                and _parse_date(reservation.expires_date, "expiry date")
                > today):
            held += reservation.quantity

    expired_here = 0
    expired_all = 0
    batches = []
    for b in store.batches:
        if b.sku != sku or b.quantity <= 0:
            continue
        if (b.use_by_date is not None
                and _parse_date(b.use_by_date, "use-by date") < today):
            expired_all += b.quantity
            if b.warehouse == warehouse:
                expired_here += b.quantity
        elif b.warehouse == warehouse:
            batches.append(b)
    batches.sort(key=_use_by_order)

    in_stock = product.stock_by_warehouse.get(warehouse, 0)
    available = max(0, min(in_stock - expired_here,
                           product.quantity - held - expired_all))
    to_issue = quantity
    if quantity > available:
        if not allow_partial:
            raise ValueError(
                f"not enough stock: {available} available, "
                f"{quantity} requested")
        if available == 0:
            raise ValueError(f"no stock of {sku} in {warehouse}")
        to_issue = available

    remaining = to_issue
    used = []
    for batch in batches:
        if remaining == 0:
            break
        taken = min(batch.quantity, remaining)
        batch.quantity -= taken
        remaining -= taken
        used.append(f"{batch.batch_id}:{taken}")
    if remaining > 0:
        used.append(f"no batch:{remaining}")

    product.quantity -= to_issue
    product.stock_by_warehouse[warehouse] = in_stock - to_issue
    store.movements.append(Movement(
        store.next_id("MV", store.movements), sku, "issue", to_issue,
        warehouse, date, user, "issued from " + ", ".join(used)))

    return to_issue
