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
    if (not isinstance(daily_sales, (int, float)) or isinstance(daily_sales, bool)
            or not math.isfinite(daily_sales) or daily_sales < 0):
        raise ValueError("daily_sales must be a finite non-negative number")
    if (not isinstance(safety_stock, int) or isinstance(safety_stock, bool)
            or safety_stock < 0):
        raise ValueError("safety_stock must be a non-negative whole number")
    if product.status != "active" or not product.preferred_supplier:
        return None
    link = next((item for item in store.product_suppliers
                 if item.sku == sku
                 and item.supplier_id == product.preferred_supplier), None)
    if link is None:
        return None
    if (not isinstance(link.lead_time_days, int)
            or isinstance(link.lead_time_days, bool) or link.lead_time_days < 1):
        raise ValueError("supplier lead time must be a positive whole number")
    if (not isinstance(link.pack_size, int)
            or isinstance(link.pack_size, bool) or link.pack_size < 1):
        raise ValueError("supplier pack size must be a positive whole number")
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
