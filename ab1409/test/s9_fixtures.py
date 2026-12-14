from stock_control.models import Supplier
from stock_control.store import Store


def make_store():
    store = Store()
    for sid, name, on_time, total, rejected in [
        ("SUP1", "Alpha", 9, 10, 0),
        ("SUP2", "Beta", 8, 10, 2),
        ("SUP3", "Gamma", 8, 10, 4),
        ("SUP4", "Delta", 4, 10, 5),
        ("SUP5", "New", 2, 2, 0),
    ]:
        store.suppliers[sid] = Supplier(
            sid, name, name.lower() + "@example.com", "07123456789",
            deliveries_on_time=on_time, deliveries_total=total,
            rejected_goods=rejected)
    return store
