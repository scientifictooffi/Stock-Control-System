"""Purchase orders for P2 tests. A new order has no stock movements yet."""
from stock_control.models import OrderLine, PurchaseOrder


def add_order(store, status="sent", sku="TAP-0001"):
    line = OrderLine(sku, 5, store.products[sku].price)
    store.purchase_orders["PO-1"] = PurchaseOrder(
        "PO-1", "SUP-1", [line], status)
