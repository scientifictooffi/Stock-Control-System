from stock_control.store import Store

TOLERANCE_PERCENT = 2


def reconcile_count(store: Store, counted, warehouse, date):
    """M5 (Member 2): As a warehouse manager, I want to enter a physical stock
    count and compare it with the system so that I can spot and correct
    stock errors.

    Rules:
        1. Difference = counted minus system
        2. Up to 2% is accepted
        3. More than 2% is flagged for a recount
        4. Items not counted are listed
    """
    if warehouse not in store.warehouses:
        raise ValueError(f"warehouse {warehouse} does not exist")

    if not isinstance(counted, dict):
        raise ValueError("counted must map each SKU to a quantity")

    for sku, quantity in counted.items():
        if sku not in store.products:
            raise KeyError(f"product {sku} does not exist")
        if (not isinstance(quantity, int) or isinstance(quantity, bool)
                or quantity < 0):
            raise ValueError(
                f"counted quantity for {sku} must be a whole number of 0 "
                "or more")

    lines = []
    recount = []
    for sku in sorted(counted):
        system = store.products[sku].stock_by_warehouse.get(warehouse, 0)
        difference = counted[sku] - system
        if abs(difference) * 100 <= TOLERANCE_PERCENT * system:
            status = "accepted"
        else:
            status = "recount"
            recount.append(sku)
        lines.append({
            "sku": sku,
            "system": system,
            "counted": counted[sku],
            "difference": difference,
            "status": status,
        })

    not_counted = []
    for sku in sorted(store.products):
        stock = store.products[sku].stock_by_warehouse
        if warehouse in stock and sku not in counted:
            not_counted.append(sku)

    return {
        "warehouse": warehouse,
        "date": date,
        "lines": lines,
        "recount": recount,
        "not_counted": not_counted,
    }
