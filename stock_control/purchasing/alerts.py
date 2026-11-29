from stock_control.store import Store


def generate_alerts(store):
    """S6 (Member 3): As Bee, I want a list of items that are running low so
    that I know what to order first.

    Rules:
        1. Products with zero or negative stock receive an urgent alert.
        2. Products below their safety level receive a high alert.
        3. Products below their reorder level receive a medium alert.
        4. Products at or above their reorder level receive no alert.
        5. Archived products are ignored.

    Model note:
        Product currently has ``min_level`` and ``reorder_level`` but no
        ``safety_level`` field. This implementation treats ``min_level`` as
        the safety level. This mapping should be confirmed with the team.

    Returns:
        A list of dictionaries, one per alert, containing ``sku``, ``name``,
        ``quantity`` and ``priority``. The input store is not modified.
    """
    alerts = []
    for product in store.products.values():
        if product.status == "archived":
            continue

        quantity = product.quantity
        if quantity <= 0:
            priority = "urgent"
        elif quantity < product.min_level:
            priority = "high"
        elif quantity < product.reorder_level:
            priority = "medium"
        else:
            continue

        alerts.append({
            "sku": product.sku,
            "name": product.name,
            "quantity": quantity,
            "priority": priority,
        })

    return alerts
