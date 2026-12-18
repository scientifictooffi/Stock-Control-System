from stock_control.store import Store

# dict.get() returns None instead of raising KeyError for a missing SKU:
# https://docs.python.org/3/library/stdtypes.html#dict.get


def set_stock_levels(store, sku, min_level, max_level, reorder_level,
                     user=''):
    """P6 (Member 1): As a buyer, I want to set the minimum, maximum and
    reorder level for each product so that I can know when a product needs
    reordering.

    Rules:
        1. Minimum is 0 or more
        2. Maximum is bigger than minimum
        3. Reorder level is between them
        4. Warning if stock is already below the minimum
    """
    product = store.products.get(sku)
    if product is None:
        raise ValueError(f"product {sku} does not exist")
    if min_level < 0:
        raise ValueError("minimum level cannot be negative")
    if max_level <= min_level:
        raise ValueError("maximum level must be bigger than minimum")
    if reorder_level < min_level or reorder_level > max_level:
        raise ValueError("reorder level must be between minimum and maximum")
    product.min_level = min_level
    product.max_level = max_level
    product.reorder_level = reorder_level
    if product.quantity < min_level:
        return (f"stock {product.quantity} is below the new minimum "
                f"{min_level}")
    return None
