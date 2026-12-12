"""S8 supplier selection."""
import math


def _reliability_score(supplier):
    """Rate reliability using on-time and rejection-free delivery rates."""
    total = supplier.deliveries_total
    if total < 3:
        return 0.5
    on_time = supplier.deliveries_on_time / total
    rejection_free = max(0.0, 1.0 - supplier.rejected_goods / total)
    return (on_time + rejection_free) / 2


def _lower_is_better(values):
    low, high = min(values), max(values)
    if math.isclose(low, high):
        return [1.0] * len(values)
    return [(high - value) / (high - low) for value in values]


def select_best_supplier(store, sku, quantity):
    """S8: choose the best active supplier using price, lead time and rating.

    Each factor has equal weight. Price and lead time are min-max normalised
    across eligible suppliers (lower is better). Reliability is the mean of
    on-time rate and rejection-free rate. Fewer than three deliveries gives
    a neutral 0.5 rating, matching S9's not-rated-yet rule.

    Ties prefer the preferred supplier, then the cheapest, then supplier ID.
    Unknown SKU raises KeyError; invalid quantity or no eligible supplier
    raises ValueError. Returns a result dictionary; the store is not changed.
    """
    if sku not in store.products:
        raise KeyError(f"product {sku} does not exist")
    if (not isinstance(quantity, int) or isinstance(quantity, bool)
            or quantity < 1):
        raise ValueError("quantity must be a whole number of 1 or more")

    candidates = []
    for link in store.product_suppliers:
        if link.sku != sku:
            continue
        supplier = store.suppliers.get(link.supplier_id)
        if supplier is not None and supplier.status == "active":
            candidates.append((link, supplier))
    if not candidates:
        raise ValueError(f"no active supplier sells product {sku}")

    total_costs = [
        math.ceil(quantity / link.pack_size) * link.pack_size * link.price
        for link, _ in candidates
    ]
    price_scores = _lower_is_better(total_costs)
    delivery_scores = _lower_is_better(
        [link.lead_time_days for link, _ in candidates]
    )
    results = []
    product = store.products[sku]
    for i, (link, supplier) in enumerate(candidates):
        rating = _reliability_score(supplier)
        score = (price_scores[i] + delivery_scores[i] + rating) / 3
        preferred = (
            link.preferred or product.preferred_supplier == supplier.supplier_id
        )
        results.append({
            "supplier": supplier,
            "link": link,
            "score": score,
            "price_score": price_scores[i],
            "estimated_total_cost": total_costs[i],
            "delivery_score": delivery_scores[i],
            "rating_score": rating,
            "preferred": bool(preferred),
        })
    results.sort(key=lambda item: (
        -item["score"], not item["preferred"],
        item["estimated_total_cost"],
        item["supplier"].supplier_id,
    ))
    return results[0]
