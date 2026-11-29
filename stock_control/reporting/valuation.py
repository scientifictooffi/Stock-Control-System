METHODS = ("fifo", "average")


def _batch_cost(batch, product):
    if batch.cost is None:
        return product.cost
    return batch.cost


def _fifo_value(store, product):
    batches = [batch for batch in store.batches if batch.sku == product.sku]
    batches.sort(key=lambda batch: batch.received_date, reverse=True)
    left = product.quantity
    value = 0
    for batch in batches:
        taken = min(batch.quantity, left)
        value += taken * _batch_cost(batch, product)
        left -= taken
    return value + left * product.cost


def _average_value(store, product):
    total_units = 0
    total_cost = 0
    for batch in store.batches:
        if batch.sku == product.sku:
            received = batch.received_quantity
            if received is None:
                received = batch.quantity
            total_units += received
            total_cost += received * _batch_cost(batch, product)
    if total_units == 0:
        return product.quantity * product.cost
    return product.quantity * total_cost / total_units


def value_inventory(store, method='average'):
    """R4 (Member 4): As a business owner, I want to calculate the total value
    of our stock so that I can give the figure to our accountant.

    Rules:
        1. Choose FIFO or average cost
        2. Other methods refused
        3. Zero stock = 0 pounds
        4. Shows a total per product and overall

    Average is the default. A batch with no
    cost uses the product cost.
    Returns a dict with the method, one line per product and the total.
    Raises ValueError for any other method.
    """
    # Rule 2: other methods refused
    if method not in METHODS:
        raise ValueError("method must be fifo or average")
    lines = []
    total = 0
    for sku in sorted(store.products):
        product = store.products[sku]
        # Rule 3: zero stock = 0 pounds
        if product.quantity <= 0:
            value = 0
        # Rule 1: FIFO or average cost
        elif method == "fifo":
            value = _fifo_value(store, product)
        else:
            value = _average_value(store, product)
        value = round(value, 2)
        # Rule 4: a total per product and overall
        lines.append({"sku": sku, "name": product.name,
                      "quantity": product.quantity, "value": value})
        total += value
    return {"method": method, "lines": lines, "total": round(total, 2)}
