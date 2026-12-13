from stock_control.models import Movement
from stock_control.movements.receiving import _parse_date
from stock_control.store import Store

RETURN_DAYS = 30
CONDITIONS = ("good", "damaged")


def _whole_above_zero(value):
    return (isinstance(value, int) and not isinstance(value, bool)
            and value > 0)


def process_return(
        store: Store, sku, quantity, sold_quantity, sale_date, return_date,
        condition, warehouse, user=''):
    """M8 (Member 2): As a trade counter assistant, I want to process customer
    returns so that I can put good items back into stock.

    Rules:
        1. Must be within 30 days
        2. Good items go back into stock
        3. Damaged items are kept aside
        4. After 30 days refused
        5. Cannot return more than was bought
    """
    product = store.products.get(sku)
    if product is None:
        raise KeyError(f"product {sku} does not exist")
    if warehouse not in store.warehouses:
        raise ValueError(f"warehouse {warehouse} does not exist")
    if not _whole_above_zero(quantity):
        raise ValueError("quantity must be a whole number above 0")
    if not _whole_above_zero(sold_quantity):
        raise ValueError("quantity bought must be a whole number above 0")
    if quantity > sold_quantity:
        raise ValueError(
            f"cannot return {quantity}, only {sold_quantity} were bought")
    if (not isinstance(condition, str)
            or condition.strip().lower() not in CONDITIONS):
        raise ValueError("condition must be good or damaged")

    days = (_parse_date(return_date, "return date")
            - _parse_date(sale_date, "sale date")).days
    if days < 0:
        raise ValueError("return date cannot be before the sale date")
    if days > RETURN_DAYS:
        raise ValueError(
            f"returns must be within {RETURN_DAYS} days, this is {days}")

    if condition.strip().lower() == "good":
        product.stock_by_warehouse[warehouse] = (
            product.stock_by_warehouse.get(warehouse, 0) + quantity)
        product.quantity += quantity
        movement_type = "IN"
        reason = f"customer return, good, {days} days after sale"
    else:
        movement_type = "return damaged"
        reason = (f"customer return, damaged, kept aside, {days} days "
                  "after sale")

    movement = Movement(
        store.next_id("MV", store.movements), sku, movement_type, quantity,
        warehouse, return_date, user, reason)
    store.movements.append(movement)
    return movement
