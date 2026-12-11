"""Shared test data for R8 audit log tests (Member 4)."""
from stock_control.models import AuditEntry, User
from stock_control.reporting.audit import query_audit_log
from stock_control.store import Store


# entry = (user, action, entity, timestamp)
def make_store(entries=()):
    store = Store()
    for name in ("admin", "manager", "clerk"):
        store.users[name] = User(name, "x", name)
    for number, (user, action, entity, time) in enumerate(entries, 1):
        store.audit_log.append(AuditEntry(f"AU{number:04d}", user, action,
                                          entity, time))
    return store


# manager adds a hammer on 1 Dec, admin edits its price on 5 Dec,
# manager deletes it on 9 Dec
def december_store():
    return make_store([
        ("manager", "add", "TLS-0001", "2026-12-01T09:00:00"),
        ("admin", "edit", "TLS-0001 price", "2026-12-05T10:30:00"),
        ("manager", "delete", "TLS-0001", "2026-12-09T16:45:00")])


def view(store, **filters):
    entries = query_audit_log(store, "manager", **filters)
    return [entry.entry_id for entry in entries]


def one_entry(user="manager", action="add", day="2026-12-05"):
    return make_store([(user, action, "TLS-0001", day + "T12:00:00")])
