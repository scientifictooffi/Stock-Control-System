from stock_control.store import Store

# References:
# divmod() gives the same result as // and %, a % b is 0 when a divides
# exactly by b:
# https://docs.python.org/3/library/functions.html#divmod
# isinstance() checks that the quantity is a whole number:
# https://docs.python.org/3/library/functions.html#isinstance

UNITS = ("each", "box")


def convert_quantity(store, sku, quantity, from_unit, to_unit):
    """P9 (Member 1): As a trade counter assistant, I want to sell items as
    singles or by the box so that I can reduce stock by the correct number
    of items.

    Rules:
        1. Box size must be set for the product
        2. Result must be whole items
        3. Unknown unit is rejected
        4. Same unit gives the same number back

    Units are "each" and "box". Returns the converted quantity as an int.
    Raises ValueError for an unknown product, a box size below 1, an
    unknown unit, a quantity that is not a whole number of at least 1, or
    items that do not fill whole boxes.
    """
    if sku not in store.products:
        raise ValueError(f"unknown product {sku}")
    box_size = store.products[sku].box_size
    if box_size < 1:
        raise ValueError("box size must be set")
    if from_unit not in UNITS or to_unit not in UNITS:
        raise ValueError("unknown unit")
    if not isinstance(quantity, int) or quantity < 1:
        raise ValueError("quantity must be a whole number of 1 or more")
    if from_unit == to_unit:
        return quantity
    if from_unit == "box":
        return quantity * box_size
    if quantity % box_size != 0:
        raise ValueError("result must be whole items")
    return quantity // box_size
