from stock_control.models import Product, ProductSupplier, Supplier
from stock_control.store import Store


def make_store():
    store = Store()
    store.products["P1"] = Product("P1", "Widget", "Tools", 10)
    store.suppliers["A"] = Supplier(
        "A", "Alpha", "a@example.com", "07123456789",
        deliveries_on_time=9, deliveries_total=10, rejected_goods=0)
    store.suppliers["B"] = Supplier(
        "B", "Beta", "b@example.com", "07123456780",
        deliveries_on_time=10, deliveries_total=10, rejected_goods=0)
    store.suppliers["C"] = Supplier(
        "C", "Suspended", "c@example.com", "07123456781",
        status="suspended")
    store.product_suppliers.extend([
        ProductSupplier("P1", "A", 8, 5),
        ProductSupplier("P1", "B", 10, 7, preferred=True),
        ProductSupplier("P1", "C", 1, 1),
    ])
    return store
