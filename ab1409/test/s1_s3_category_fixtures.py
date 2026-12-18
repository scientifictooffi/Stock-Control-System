from stock_control.models import Product, ProductSupplier, Supplier
from stock_control.store import Store


def make_supplier_store():
    store = Store()
    store.suppliers["SUP1"] = Supplier("SUP1", "Alpha", "alpha@example.com", "07123456789")
    store.suppliers["SUP2"] = Supplier("SUP2", "Beta", "beta@example.com", "07123456789", status="suspended")
    store.suppliers["SUP3"] = Supplier("SUP3", "Gamma", "gamma@example.com", "07123456789", min_order_value=10.0)
    return store


def make_link_store():
    store = make_supplier_store()
    store.products["SKU1"] = Product("SKU1", "Pipe", "Plumbing", 20.0)
    store.products["SKU2"] = Product("SKU2", "Tap", "Plumbing", 30.0, status="archived")
    store.product_suppliers.append(ProductSupplier("SKU1", "SUP1", 10.0, 5, 2, False))
    return store


def make_order_store():
    store = make_link_store()
    store.product_suppliers.append(ProductSupplier("SKU1", "SUP3", 12.50, 7, 1, False))
    store.product_suppliers.append(ProductSupplier("SKU2", "SUP3", 5.00, 3, 1, False))
    return store
