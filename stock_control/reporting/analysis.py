import math
from datetime import date


def abc_classify(store, yearly_sales, a_limit=80, b_limit=15):
    """R5 (Member 4): As a business owner, I want products classified as A, B
    or C by sales value so that I can keep a closer eye on high-value items.

    Rules:
        1. Ranked by yearly sales value
        2. Top 80% of value = A, next 15% = B, rest = C
        3. Unused items = C
        4. Empty list handled

    Returns one line per product, highest sales value first.
    Raises ValueError for wrong limits or a wrong sales number.
    """
    if not _number_above_zero(a_limit) or not _number_above_zero(b_limit):
        raise ValueError("limits must be numbers above 0")
    if a_limit + b_limit > 100:
        raise ValueError("limits cannot add up to more than 100")
    lines = []
    for sku in sorted(store.products):
        sold = yearly_sales.get(sku, 0)
        if not _number_zero_or_more(sold):
            raise ValueError(f"sales for {sku} must be a number 0 or more")
        product = store.products[sku]
        lines.append({"sku": sku, "name": product.name,
                      "sales_value": round(sold * product.price, 2)})
    # Rule 1: ranked by yearly sales value
    lines.sort(key=lambda line: line["sales_value"], reverse=True)
    total = sum(line["sales_value"] for line in lines)
    before = 0
    for line in lines:
        # Rule 3: unused items = C
        if line["sales_value"] == 0:
            line["class"] = "C"
        # Rule 2: top 80% = A, next 15% = B, rest = C
        elif before / total * 100 < a_limit:
            line["class"] = "A"
        elif before / total * 100 < a_limit + b_limit:
            line["class"] = "B"
        else:
            line["class"] = "C"
        before += line["sales_value"]
    # Rule 4: an empty store gives an empty list
    return lines


def _number_above_zero(value):
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and value > 0)


def _number_zero_or_more(value):
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and value >= 0)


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
