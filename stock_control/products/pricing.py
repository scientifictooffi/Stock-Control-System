from datetime import date

from stock_control.store import Store

# References:
# date.fromisoformat for the offer dates:
# https://docs.python.org/3/library/datetime.html#datetime.date.fromisoformat
# round() on floats:
# https://docs.python.org/3/library/functions.html#round
# why 0.1 + 0.2 style float errors happen:
# https://docs.python.org/3/tutorial/floatingpoint.html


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
    # offer and bulk discount together: at most 25% off the list price
    lowest = product.price * 0.75
    if price < lowest:
        price = lowest
    if price < product.cost:
        price = product.cost
    # floats are not exact, so round the money to 2 places (see top)
    return round(price, 2)
