"""Shared test data for R6 turnover_ratio tests (Member 4)."""
from stock_control.models import Movement, Product
from stock_control.reporting.analysis import turnover_ratio
from stock_control.store import Store


# movement = (movement_type, quantity, date)
def make_store(quantity=0, cost=5.0, movements=()):
    store = Store()
    store.products["TLS-0001"] = Product("TLS-0001", "Hammer", "Tools", 9.5,
                                         cost=cost, quantity=quantity)
    for number, (kind, amount, day) in enumerate(movements, 1):
        store.movements.append(Movement(f"MV{number:04d}", "TLS-0001", kind,
                                        amount, "WH1", day))
    return store


# 10 at the start, 20 received on 5 Nov, 15 sold on 20 Nov, 15 left:
# November turnover 1.2, days of stock 304
def hammer_store():
    return make_store(15, 5.0, [("receive", 20, "2026-11-05"),
                                ("issue", 15, "2026-11-20")])


def november(store):
    return turnover_ratio(store, "TLS-0001", "2026-11-01", "2026-11-30")
