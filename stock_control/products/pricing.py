import math
from datetime import date

from stock_control.store import Store

# References:
# date.fromisoformat for the offer dates:
# https://docs.python.org/3/library/datetime.html#datetime.date.fromisoformat
# round() on floats:
# https://docs.python.org/3/library/functions.html#round
# why 0.1 + 0.2 style float errors happen:
# https://docs.python.org/3/tutorial/floatingpoint.html
# math.ceil for rounding a floor price up to the next penny:
# https://docs.python.org/3/library/math.html#math.ceil


def _round_up_to_penny(value):
    # round(..., 6) first clears float noise such as 7.000000000000001
    return math.ceil(round(value * 100, 6)) / 100


def calculate_price(
        store, sku, quantity, order_date, offer_price=None, offer_start=None,
        offer_end=None):
    """P7 (Member 1): As a business owner, I want bulk discounts to be
    calculated automatically so that I can charge customers who buy more the
    correct price.

    Rules:
        1. 10+ items = 5% off
        2. 50+ items = 10% off
        3. Offer prices only apply between their dates
        4. Total discount never over 25%
        5. Never sell below cost
    """
    product = store.products.get(sku)
    if product is None:
        raise ValueError(f"product {sku} does not exist")
    if quantity <= 0:
        raise ValueError("quantity must be more than 0")
    # dates are ISO strings, parsed with date.fromisoformat (see top)
    day = date.fromisoformat(order_date)
    price = product.price
    if offer_price is not None and (
            date.fromisoformat(offer_start) <= day
            <= date.fromisoformat(offer_end)):
        price = offer_price
    if quantity >= 50:
        price = price * 0.90
    elif quantity >= 10:
        price = price * 0.95
    # floats are not exact, so round the money to 2 places (see top)
    price = round(price, 2)
    # offer and bulk discount together: at most 25% off the list price.
    # The floors are rounded up, not to nearest, so that a list price or
    # cost with more than two decimals (10.03 * 0.75 = 7.5225, cost 9.804)
    # still gives a charged price that keeps rules 4 and 5.
    lowest = product.price * 0.75
    if price < lowest:
        price = _round_up_to_penny(lowest)
    if price < product.cost:
        price = _round_up_to_penny(product.cost)
    return price
