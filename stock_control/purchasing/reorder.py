
"""S7 reorder suggestions."""

import math


def suggest_reorder(store, sku, daily_sales, safety_stock=0):
    """Return a reorder suggestion, or None when no suggestion is appropriate.

    daily_sales is average daily sales; None means no sales history.
    The result is a dict containing sku, supplier_id, reorder_point,
    suggested_quantity and pack_size.
    """
    product = store.products.get(sku)
    if product is None:
        raise KeyError(f"product {sku} does not exist")

    if daily_sales is None:
        return None

    valid_sales = (
        isinstance(daily_sales, (int, float))
        and not isinstance(daily_sales, bool)
        and math.isfinite(daily_sales)
        and daily_sales >= 0
    )
    if not valid_sales:
        raise ValueError(
            "daily_sales must be a finite non-negative number"
        )

    valid_safety_stock = (
        isinstance(safety_stock, int)
        and not isinstance(safety_stock, bool)
        and safety_stock >= 0
    )
    if not valid_safety_stock:
        raise ValueError(
            "safety_stock must be a non-negative whole number"
        )

    if product.status != "active" or not product.preferred_supplier:
        return None

    link = next(
        (
            item
            for item in store.product_suppliers
            if item.sku == sku
            and item.supplier_id == product.preferred_supplier
        ),
        None,
    )
    if link is None:
        return None

    valid_lead_time = (
        isinstance(link.lead_time_days, int)
        and not isinstance(link.lead_time_days, bool)
        and link.lead_time_days >= 1
    )
    if not valid_lead_time:
        raise ValueError(
            "supplier lead time must be a positive whole number"
        )

    valid_pack_size = (
        isinstance(link.pack_size, int)
        and not isinstance(link.pack_size, bool)
        and link.pack_size >= 1
    )
    if not valid_pack_size:
        raise ValueError(
            "supplier pack size must be a positive whole number"
        )

    if not isinstance(product.max_level, int) or product.max_level <= 0:
        return None

    reorder_point = daily_sales * link.lead_time_days + safety_stock
    if product.quantity > reorder_point:
        return None

    capacity = product.max_level - product.quantity
    quantity = (capacity // link.pack_size) * link.pack_size
    if quantity <= 0:
        return None

    return {
        "sku": sku,
        "supplier_id": product.preferred_supplier,
        "reorder_point": reorder_point,
        "suggested_quantity": quantity,
        "pack_size": link.pack_size,
    }
