"""Shared test data for R4 value_inventory tests."""
from stock_control.models import Batch, Product
from stock_control.store import Store


# batch = (quantity, received_date, cost, received_quantity)
def make_store(quantity=0, cost=5.0, batches=()):
    store = Store()
    store.products["TLS-0001"] = Product("TLS-0001", "Hammer", "Tools", 9.5,
                                         cost=cost, quantity=quantity)
    for number, (amount, date, batch_cost, received) in enumerate(batches,
                                                                  1):
        store.batches.append(Batch(f"B{number:04d}", "TLS-0001", "WH1",
                                   amount, date, cost=batch_cost,
                                   received_quantity=received))
    return store


# 10 at 5, then 10 at 7, then 10 sold: fifo 70, average 60
def hammer_store():
    return make_store(10, 5.0, [(0, "2026-11-01", 5.0, 10),
                                (10, "2026-11-20", 7.0, 10)])
