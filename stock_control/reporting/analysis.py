import math
from datetime import date

from stock_control.store import Store


def abc_classify(store, yearly_sales):
    """R5 (Member 4): As David, I want products grouped A, B or C by value so
    that we keep a closer eye on expensive items.

    Rules:
        1. Ranked by yearly sales value
        2. Top 80% of value = A, next 15% = B, rest = C
        3. Unused items = C
        4. Empty list handled
    """
    raise NotImplementedError("R5 abc_classify is not implemented yet")


def _check_date(value, name):
    try:
        checked = date.fromisoformat(value)
    except (TypeError, ValueError):
        checked = None
    if checked is None or checked.isoformat() != value:
        raise ValueError(f"{name} must be a date in YYYY-MM-DD format")


def _change(movement):
    if movement.movement_type in ("receive", "IN", "adjust"):
        return movement.quantity
    if movement.movement_type in ("issue", "expired"):
        return -movement.quantity
    return 0


def turnover_ratio(store, sku, start_date, end_date):
    """R6 (Member 4): As a business owner, I want to see how quickly stock
    sells so that I can find where money is tied up on the shelves.

    Rules:
        1. Turnover = cost of goods sold / average stock value
        2. If average stock is 0 show 'not available'
        3. Days of stock = 365 / turnover
        4. Dates checked

    Returns a dict with the turnover and the days of stock.
    Raises ValueError for a wrong date or an unknown product.
    """
    # Rule 4: dates checked
    _check_date(start_date, "start date")
    _check_date(end_date, "end date")
    if start_date > end_date:
        raise ValueError("start date cannot be after end date")
    product = store.products.get(sku)
    if product is None:
        raise ValueError(f"product {sku} does not exist")
    opening = product.quantity
    closing = product.quantity
    sold = 0
    for movement in store.movements:
        if movement.sku == sku:
            if movement.date > end_date:
                opening -= _change(movement)
                closing -= _change(movement)
            elif movement.date >= start_date:
                opening -= _change(movement)
                if movement.movement_type == "issue":
                    sold += movement.quantity
    cost_of_goods_sold = sold * product.cost
    average_stock_value = (opening + closing) / 2 * product.cost
    turnover = "not available"
    days_of_stock = "not available"
    # Rule 2: average stock 0 shows 'not available'
    if average_stock_value != 0:
        # Rule 1: turnover = cost of goods sold / average stock value
        ratio = cost_of_goods_sold / average_stock_value
        turnover = round(ratio, 2)
        # Rule 3: days of stock = 365 / turnover
        # rounded to a whole number of days, .5 goes up
        if ratio != 0:
            days_of_stock = math.floor(365 / ratio + 0.5)
    return {"sku": sku, "cost_of_goods_sold": round(cost_of_goods_sold, 2),
            "average_stock_value": round(average_stock_value, 2),
            "turnover": turnover, "days_of_stock": days_of_stock}
