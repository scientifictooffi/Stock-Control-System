from datetime import date, datetime

from stock_control.models import AuditEntry
from stock_control.reporting.auth import check_permission

ACTIONS = ("add", "edit", "delete")


def _check_date(value, name):
    try:
        checked = date.fromisoformat(value)
    except (TypeError, ValueError):
        checked = None
    if checked is None or checked.isoformat() != value:
        raise ValueError(f"{name} must be a date in YYYY-MM-DD format")


def record(store, user, action, entity, old_value="", new_value=""):
    """R8 (Member 4): Adds one change to the audit log.

    Returns the new entry.
    Raises ValueError for an empty user or an action that is not add, edit
    or delete.
    """
    # Rule 1: every change is logged with user, time, old and new value
    if not user:
        raise ValueError("user is required")
    if action not in ACTIONS:
        raise ValueError("action must be add, edit or delete")
    entry = AuditEntry(
        store.next_id("AU", store.audit_log), user, action, entity,
        datetime.now().isoformat(timespec="seconds"),
        str(old_value), str(new_value))
    store.audit_log.append(entry)
    return entry


def query_audit_log(
        store, requesting_user, user=None, action=None, start_date=None,
        end_date=None):
    """R8 (Member 4): As a business owner, I want a log of every change made
    in the system so that I can see who changed what and when.

    Rules:
        1. Every add, edit and delete is logged with user, time, old and
           new value
        2. Filter by user, action and date
        3. Only admin and managers can view it

    Returns the matching entries, oldest first.
    Raises PermissionError if the user cannot view the log.
    Raises ValueError for an unknown user or role, an unknown action or a
    wrong date.
    """
    # Rule 3: only admin and managers can view it
    if not check_permission(store, requesting_user, "view_audit_log"):
        raise PermissionError("only admin and managers can view the audit log")
    if action is not None and action not in ACTIONS:
        raise ValueError("action must be add, edit or delete")
    if start_date is not None:
        _check_date(start_date, "start date")
    if end_date is not None:
        _check_date(end_date, "end date")
    if start_date is not None and end_date is not None:
        if start_date > end_date:
            raise ValueError("start date cannot be after end date")
    entries = []
    for entry in store.audit_log:
        day = entry.timestamp[:10]
        # Rule 2: filter by user, action and date
        if user is not None and entry.user != user:
            continue
        if action is not None and entry.action != action:
            continue
        if start_date is not None and day < start_date:
            continue
        if end_date is not None and day > end_date:
            continue
        entries.append(entry)
    return entries
