import difflib
import json
from datetime import date

from stock_control.seed import seed_demo_data
from stock_control.products import (
    catalogue, search, categories, levels, pricing, importer, units)
from stock_control.movements import (
    receiving, issuing, adjustments, transfers, stocktake, batches,
    reservations, returns, history)
from stock_control.purchasing import (
    suppliers, orders, approval, alerts, reorder, selection, performance)
from stock_control.purchasing import receiving as po_receiving
from stock_control.reporting import (
    auth, reports, valuation, analysis, audit, storage, passwords)

DATA_FILE = "data/stock.json"
# R1: the person who logged in
CURRENT = {"user": None}
# R2: the permission each menu option needs (R1 needs none)
PERMISSIONS = {
    "P1": "add_product", "P2": "edit_product", "P3": "remove_product",
    "P4": "search_products", "P5": "manage_category",
    "P6": "set_stock_levels", "P7": "search_products",
    "P8": "import_products", "P9": "search_products",
    "M1": "receive_stock", "M2": "issue_stock", "M3": "adjust_stock",
    "M4": "transfer_stock", "M5": "stocktake", "M6": "adjust_stock",
    "M7": "reserve_stock", "M8": "process_return", "M9": "view_history",
    "S1": "manage_suppliers", "S2": "manage_suppliers",
    "S3": "create_order", "S4": "approve_order", "S5": "receive_stock",
    "S6": "view_reports", "S7": "view_reports", "S8": "view_reports",
    "S9": "view_reports", "R1": None, "R2": "view_reports",
    "R3": "view_reports", "R4": "view_reports", "R5": "view_reports",
    "R6": "view_reports", "R7": "view_reports", "R8": "view_audit_log",
    "R9": "save_data",
}
AUDIT_ACTIONS = {
    "P1": "add", "P2": "edit", "P3": "delete", "P5": "edit", "P6": "edit",
    "P8": "add", "M1": "add", "M2": "edit", "M3": "edit", "M4": "edit",
    "M6": "edit", "M7": "add", "M8": "add", "S1": "add", "S2": "add",
    "S3": "add", "S4": "edit", "S5": "edit",
}


def ask(prompt, cast=str, default=None):
    suffix = f" [{default}]" if default is not None else ""
    raw = input(f"{prompt}{suffix}: ").strip()
    if raw == "" and default is not None:
        return default
    return cast(raw)


def today():
    return date.today().isoformat()


def run(action, store=None, label="R1"):
    try:
        # R2: check the role of the person logged in first
        permission = PERMISSIONS[label.split()[0]]
        if permission and not auth.check_permission(
                store, CURRENT["user"].username, permission):
            print(f"Not allowed: a {CURRENT['user'].role} cannot "
                  f"{permission}.")
            return
        before = json.dumps(store, default=vars, indent=1,
                            sort_keys=True).splitlines()
        result = action()
        change = AUDIT_ACTIONS.get(label.split()[0])
        if change:
            after = json.dumps(store, default=vars, indent=1,
                               sort_keys=True).splitlines()
            audit.record(store, CURRENT["user"].username, change, label,
                         "\n".join(difflib.unified_diff(
                             before, after, lineterm="", n=1)), result)
        if result is not None:
            print("->", result)
    except NotImplementedError as exc:
        print("(not implemented yet:", exc, ")")
    except (ValueError, LookupError, PermissionError,
            FileNotFoundError) as exc:
        print("Error:", exc)


def p1_add_product(store):
    return catalogue.add_product(
        store, ask("SKU"), ask("Name"), ask("Category"), ask("Price", float),
        ask("Starting quantity", int, 0), ask("Cost", float, 0.0))


def p2_update_product(store):
    sku = ask("SKU")
    field = ask("Field (sku, name, category, price, cost)")
    kind = float if field in ("price", "cost") else str
    return catalogue.update_product(
        store, sku, {field: ask("New value", kind)})


def p3_remove_product(store):
    return catalogue.remove_product(store, ask("SKU"))


def p4_search_products(store):
    name = ask("Name contains", str, "")
    category = ask("Category (blank for any)", str, "") or None
    min_price = ask("Min price (blank for none)", str, "") or None
    max_price = ask("Max price (blank for none)", str, "") or None
    availability = ask("Availability in_stock/low/out (blank for any)",
                       str, "") or None
    found = search.search_products(
        store, name, category,
        float(min_price) if min_price else None,
        float(max_price) if max_price else None, availability)
    return [f"{p.sku} {p.name} {p.price} qty={p.quantity}" for p in found]


def p5_manage_category(store):
    action = ask("Action (add/rename/delete/move)")
    name = ask("Name")
    parent = new_name = None
    if action in ("add", "move"):
        parent = ask("Parent (blank for top level)", str, "") or None
    if action == "rename":
        new_name = ask("New name")
    return categories.manage_category(store, action, name, parent, new_name)


def p6_set_stock_levels(store):
    return levels.set_stock_levels(
        store, ask("SKU"), ask("Min", int), ask("Max", int),
        ask("Reorder level", int))


def p7_calculate_price(store):
    sku = ask("SKU")
    quantity = ask("Quantity", int)
    offer = ask("Offer price (blank for none)", str, "")
    if offer == "":
        return pricing.calculate_price(store, sku, quantity, today())
    return pricing.calculate_price(
        store, sku, quantity, today(), float(offer),
        ask("Offer start YYYY-MM-DD"), ask("Offer end YYYY-MM-DD"))


def p8_import_products(store):
    return importer.import_products(store, ask("CSV path"))


def p9_convert_quantity(store):
    return units.convert_quantity(
        store, ask("SKU"), ask("Quantity", int),
        ask("From unit (each/box)"), ask("To unit (each/box)"))


def m1_receive_stock(store):
    return receiving.receive_stock(
        store, ask("SKU"), ask("Quantity", int), ask("Warehouse"), today(),
        ask("Use-by date YYYY-MM-DD", str, "") or None)


def m2_issue_stock(store):
    return issuing.issue_stock(
        store, ask("SKU"), ask("Quantity", int), ask("Warehouse"), today(),
        ask("Allow part order? (y/n)", str, "n").lower() == "y")


def m3_adjust_stock(store):
    return adjustments.adjust_stock(
        store, ask("SKU"), ask("Change (+/-)", int),
        ask("Reason (damaged/lost/count error)").lower(),
        ask("Warehouse"), today(),
        ask("Approved by (manager username, blank if none)", str, "") or None)


def m4_transfer_stock(store):
    action = ask("Action (create/dispatch/receive/cancel)", str,
                 "create").lower()
    if action == "create":
        return transfers.transfer_stock(
            store, ask("SKU"), ask("Quantity", int), ask("From warehouse"),
            ask("To warehouse"), date=today())
    return transfers.transfer_stock(
        store, None, None, None, None, action, ask("Transfer ID"),
        date=today())


def m5_reconcile_count(store):
    warehouse = ask("Warehouse")
    counted = {}
    sku = ask("SKU (blank to finish)", str, "")
    while sku:
        counted[sku] = ask("Counted", int)
        sku = ask("SKU (blank to finish)", str, "")
    return stocktake.reconcile_count(store, counted, warehouse, today())


def m6_check_expiry(store):
    return batches.check_expiry(store, today(), ask("Days", int, 30))


def m7_reserve_stock(store):
    action = ask("Action (create/cancel)", str, "create").lower()
    if action == "cancel":
        return reservations.reserve_stock(
            store, None, None, None, today(), action="cancel",
            reservation_id=ask("Reservation ID"))
    return reservations.reserve_stock(
        store, ask("SKU"), ask("Quantity", int), ask("Customer"), today(),
        ask("Hold days", int, 7))


def m8_process_return(store):
    return returns.process_return(
        store, ask("SKU"), ask("Quantity", int), ask("Quantity bought", int),
        ask("Sale date"), today(), ask("Condition (good/damaged)"),
        ask("Warehouse"))


def m9_get_movements(store):
    return history.get_movements(
        store, ask("SKU (blank for all)", str, "") or None,
        ask("Warehouse (blank for all)", str, "") or None,
        ask("Type (blank for all)", str, "") or None,
        ask("Start date YYYY-MM-DD (blank for none)", str, "") or None,
        ask("End date YYYY-MM-DD (blank for none)", str, "") or None)


def s1_save_supplier(store):
    return suppliers.save_supplier(
        store, ask("Name"), ask("Email"), ask("Phone"))


def s2_link_product_supplier(store):
    return suppliers.link_product_supplier(
        store, ask("SKU"), ask("Supplier id"), ask("Price", float),
        ask("Lead time days", int))


def s3_create_purchase_order(store):
    return orders.create_purchase_order(
        store, ask("Supplier id"), [(ask("SKU"), ask("Quantity", int))],
        today())


def s4_approve_order(store):
    return approval.approve_order(
        store, ask("PO id"), ask("Approver username"))


def s5_receive_against_po(store):
    return po_receiving.receive_against_po(
        store, ask("PO id"), {ask("SKU"): ask("Quantity received", int)},
        ask("Warehouse"), today())


def s6_generate_alerts(store):
    return alerts.generate_alerts(store)


def s7_suggest_reorder(store):
    return reorder.suggest_reorder(
        store, ask("SKU"), ask("Average daily sales", float))


def s8_select_best_supplier(store):
    return selection.select_best_supplier(
        store, ask("SKU"), ask("Quantity", int))


def s9_rate_supplier(store):
    return performance.rate_supplier(store, ask("Supplier id"))


def r1_login(store):
    username = ask("Username")
    password = passwords.hash_for_user(store, username, ask("Password"))
    user = auth.login(store, username, password)
    CURRENT["user"] = user
    return f"Logged in as {user.username} ({user.role})"


def r2_check_permission(store):
    return auth.check_permission(store, ask("Username"), ask("Action"))


def r3_stock_level_report(store):
    lines = reports.stock_level_report(
        store, ask("Group by (product/warehouse)", str, "product"),
        ask("Category (blank for all)", str, "") or None)
    return "\n".join(
        f"{line['sku']} {line['name']} qty={line['quantity']} "
        f"{line['status']} {line.get('warehouse', '')}"
        for line in lines) or "No products found"


def r4_value_inventory(store):
    value = valuation.value_inventory(
        store, ask("Method (fifo/average)", str, "average"))
    return "\n".join(
        [f"Method: {value['method']}"]
        + [f"{line['sku']} {line['name']} qty={line['quantity']} "
           f"value={line['value']}" for line in value["lines"]]
        + [f"Total: {value['total']}"])


def r5_abc_classify(store):
    sold = reports.slow_moving_report(store, today(), 365)
    lines = analysis.abc_classify(
        store, {line["sku"]: line["sold"] for line in sold})
    return "\n".join(
        f"{line['class']} {line['sku']} {line['name']} "
        f"sales={line['sales_value']}"
        for line in lines) or "No products found"


def r6_turnover_ratio(store):
    ratio = analysis.turnover_ratio(
        store, ask("SKU"), ask("Start date"), ask("End date"))
    return "\n".join(f"{key}: {value}" for key, value in ratio.items())


def r7_slow_moving_report(store):
    lines = reports.slow_moving_report(
        store, today(), ask("Days", int, 90),
        ask("Slow if fewer sold than", int, 5))
    return "\n".join(
        f"{line['sku']} {line['name']} sold={line['sold']} "
        f"{line['status']}" for line in lines) or "No products found"


def r8_query_audit_log(store):
    entries = audit.query_audit_log(
        store, CURRENT["user"].username,
        ask("User (blank for all)", str, "") or None,
        ask("Action add/edit/delete (blank for all)", str, "") or None,
        ask("Start date YYYY-MM-DD (blank for none)", str, "") or None,
        ask("End date YYYY-MM-DD (blank for none)", str, "") or None)
    return "\n".join(
        f"\n{e.entry_id} {e.timestamp} {e.user} {e.action} {e.entity}\n"
        + "\n".join("...\n" + part.split("\n", 1)[-1]
                    for part in e.old_value.split("\n@@")[1:])
        + f"\nNew value: {e.new_value}"
        for e in entries) or "No entries found"


def r9_save_data(store):
    return storage.save_data(store, DATA_FILE)


MENU = [
    ("P1 Add product", p1_add_product),
    ("P2 Edit product", p2_update_product),
    ("P3 Remove product", p3_remove_product),
    ("P4 Search products", p4_search_products),
    ("P5 Manage category", p5_manage_category),
    ("P6 Set stock levels", p6_set_stock_levels),
    ("P7 Calculate price", p7_calculate_price),
    ("P8 Import products from CSV", p8_import_products),
    ("P9 Convert units", p9_convert_quantity),
    ("M1 Receive stock", m1_receive_stock),
    ("M2 Issue stock", m2_issue_stock),
    ("M3 Adjust stock", m3_adjust_stock),
    ("M4 Transfer stock", m4_transfer_stock),
    ("M5 Reconcile stock count", m5_reconcile_count),
    ("M6 Check expiry", m6_check_expiry),
    ("M7 Reserve stock", m7_reserve_stock),
    ("M8 Process return", m8_process_return),
    ("M9 Movement history", m9_get_movements),
    ("S1 Save supplier", s1_save_supplier),
    ("S2 Link product to supplier", s2_link_product_supplier),
    ("S3 Create purchase order", s3_create_purchase_order),
    ("S4 Approve order", s4_approve_order),
    ("S5 Receive against PO", s5_receive_against_po),
    ("S6 Low stock alerts", s6_generate_alerts),
    ("S7 Suggest reorder", s7_suggest_reorder),
    ("S8 Best supplier", s8_select_best_supplier),
    ("S9 Rate supplier", s9_rate_supplier),
    ("R1 Login", r1_login),
    ("R2 Check permission", r2_check_permission),
    ("R3 Stock level report", r3_stock_level_report),
    ("R4 Inventory value", r4_value_inventory),
    ("R5 ABC classification", r5_abc_classify),
    ("R6 Turnover ratio", r6_turnover_ratio),
    ("R7 Slow moving report", r7_slow_moving_report),
    ("R8 Audit log", r8_query_audit_log),
    ("R9 Save data", r9_save_data),
]


def load_store():
    try:
        store = storage.load_data(DATA_FILE)
    except ValueError as exc:
        # R9 rule 5: stop here, so the damaged files are not saved over
        print("Error:", exc)
        raise SystemExit(1)
    return seed_demo_data(store)


def main():
    store = load_store()
    # R1: log in before the menu is shown
    while CURRENT["user"] is None:
        run(lambda: r1_login(store))
    while True:
        print("\n=== Stock Control System ===")
        for number, (label, _) in enumerate(MENU, start=1):
            print(f"{number:>3}. {label}")
        print("  0. Exit")
        choice = input("Choose: ").strip()
        if choice == "0":
            run(lambda: storage.save_data(store, DATA_FILE))
            print("Goodbye.")
            return
        if choice.isdigit() and 1 <= int(choice) <= len(MENU):
            label, action = MENU[int(choice) - 1]
            run(lambda: action(store), store, label)
        else:
            print("Please choose a number from the menu.")


if __name__ == "__main__":
    main()
