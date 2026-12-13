"""Shared test data for R7 slow_moving_report tests (Member 4)."""
from stock_control.models import Movement, Product
from stock_control.reporting.reports import slow_moving_report
from stock_control.store import Store

TODAY = "2026-12-11"


# sale = (sku, quantity, date)
def make_store(skus=("TLS-0001",), sales=()):
    store = Store()
    for sku in skus:
        store.products[sku] = Product(sku, sku, "Tools", 9.5, quantity=10)
    for number, (sku, quantity, day) in enumerate(sales, 1):
        store.movements.append(Movement(f"MV{number:04d}", sku, "issue",
                                        quantity, "MAIN", day))
    return store


# hammer: 10 sold last week, saw: 2 sold in October,
# drill: last sold in June
def shop_store():
    return make_store(("DRL-0001", "SAW-0001", "TLS-0001"),
                      [("TLS-0001", 10, "2026-12-04"),
                       ("SAW-0001", 2, "2026-10-20"),
                       ("DRL-0001", 3, "2026-06-01")])


def statuses(store, **limits):
    return [(line["sku"], line["status"])
            for line in slow_moving_report(store, TODAY, **limits)]


def one_sale(quantity, day, kind="issue"):
    store = make_store(sales=[("TLS-0001", quantity, day)])
    store.movements[0].movement_type = kind
    return store
