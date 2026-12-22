from stock_control.models import Movement
from stock_control.movements.receiving import _parse_date
from stock_control.store import Store


def check_expiry(store: Store, today, days):
    """M6 (Member 2): As a warehouse manager, I want to see which batches are
    close to their use-by date so that I can sell them before they expire.

    Rules:
        1. Shows batches expiring within N days
        2. Marks expired batches
        3. Expired items cannot be sold
        4. N must be a whole number above 0
        5. Batches in transit (M4) are checked when they arrive
    """
    if not isinstance(days, int) or isinstance(days, bool) or days <= 0:
        raise ValueError("days must be a whole number above 0")
    today_date = _parse_date(today, "today")

    expiring = []
    expired = []
    for batch in sorted(store.batches,
                        key=lambda b: (b.use_by_date or "", b.batch_id)):
        if (batch.quantity <= 0 or batch.use_by_date is None
                or batch.warehouse not in store.warehouses):
            continue
        days_left = (_parse_date(batch.use_by_date, "use-by date")
                     - today_date).days
        line = {
            "batch_id": batch.batch_id,
            "sku": batch.sku,
            "warehouse": batch.warehouse,
            "quantity": batch.quantity,
            "use_by_date": batch.use_by_date,
            "days_left": days_left,
        }
        if days_left < 0:
            expired.append((batch, line))
        elif days_left <= days:
            expiring.append(line)

    for batch, line in expired:
        product = store.products[batch.sku]
        stock = product.stock_by_warehouse.get(batch.warehouse, 0)
        removed = min(batch.quantity, stock)
        product.stock_by_warehouse[batch.warehouse] = stock - removed
        product.quantity -= removed
        batch.quantity = 0
        line["status"] = "expired"
        store.movements.append(Movement(
            store.next_id("MV", store.movements), batch.sku, "expired",
            removed, batch.warehouse, today, "",
            f"{batch.batch_id} expired on {batch.use_by_date}"))

    return {
        "today": today,
        "days": days,
        "expiring": expiring,
        "expired": [line for _, line in expired],
    }
