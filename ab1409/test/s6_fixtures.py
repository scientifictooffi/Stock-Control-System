from stock_control.models import Product
from stock_control.store import Store


def make_product(sku="ABC-0001", quantity=10, min_level=5,
                 reorder_level=10, status="active"):
    return Product(
        sku=sku,
        name=f"Product {sku}",
        category="General",
        price=10.0,
        quantity=quantity,
        min_level=min_level,
        reorder_level=reorder_level,
        status=status,
    )


def make_store(products=None):
    store = Store()
    for product in products or [make_product()]:
        store.products[product.sku] = product
    return store
