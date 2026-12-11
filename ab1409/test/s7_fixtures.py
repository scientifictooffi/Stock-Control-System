from stock_control.models import Product, ProductSupplier
from stock_control.store import Store


def make_product(sku="S7-001", quantity=10, max_level=100,
                 preferred_supplier="SUP0001", status="active"):
    return Product(sku=sku, name=f"Product {sku}", category="General",
                   price=5.0, quantity=quantity, max_level=max_level,
                   preferred_supplier=preferred_supplier, status=status)


def make_store(product=None, lead_time_days=5, pack_size=10):
    store = Store()
    product = product or make_product()
    store.products[product.sku] = product
    if product.preferred_supplier:
        store.product_suppliers.append(ProductSupplier(
            sku=product.sku, supplier_id=product.preferred_supplier,
            price=5.0, lead_time_days=lead_time_days,
            pack_size=pack_size, preferred=True))
    return store
