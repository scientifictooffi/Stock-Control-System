def rate_supplier(store, supplier_id):
    """S9: rate supplier reliability from on-time deliveries and rejected goods.

    Fewer than three deliveries returns "not rated yet". Otherwise the score
    is the equal-weight mean of on-time rate and rejection-free rate.
    Assumed grades: A >= .90, B >= .80, C >= .70, otherwise D.
    These weights and thresholds are documented assumptions; the brief
    specifies the factors and grades but not the calculation.
    """
    supplier = store.suppliers.get(supplier_id)
    if supplier is None:
        raise KeyError(f"supplier {supplier_id} does not exist")

    total = supplier.deliveries_total
    on_time = supplier.deliveries_on_time
    rejected = supplier.rejected_goods
    counts = (total, on_time, rejected)
    if any(not isinstance(n, int) or isinstance(n, bool) or n < 0
           for n in counts):
        raise ValueError("delivery and rejection counts must be non-negative integers")
    if on_time > total:
        raise ValueError("on-time deliveries cannot exceed total deliveries")

    if total < 3:
        return {"supplier": supplier, "rating": "not rated yet",
                "score": None, "on_time_rate": None, "accepted_rate": None}

    on_time_rate = on_time / total
    accepted_rate = max(0.0, 1.0 - rejected / total)
    score = (on_time_rate + accepted_rate) / 2
    if score >= 0.90:
        grade = "A"
    elif score >= 0.80:
        grade = "B"
    elif score >= 0.70:
        grade = "C"
    else:
        grade = "D"
    return {"supplier": supplier, "rating": grade, "score": score,
            "on_time_rate": on_time_rate, "accepted_rate": accepted_rate}
