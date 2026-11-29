from stock_control.models import Category
from stock_control.store import Store

ACTIONS = ("add", "rename", "delete", "move")


def _find(store, name):
    # names are compared without case, "Tools" and "tools" are the same;
    # str.lower() is enough for our ASCII names, see
    # https://docs.python.org/3/library/stdtypes.html#str.lower
    for key, category in store.categories.items():
        if key.lower() == name.lower():
            return key
    return None


def _ancestors(store, name):
    # walk up the parent chain, oldest parent last. Checking a move against
    # this list is the usual way to stop a loop in a tree of categories, see
    # https://en.wikipedia.org/wiki/Tree_(abstract_data_type)#Terminology
    chain = []
    current = store.categories.get(name)
    while current is not None and current.parent is not None:
        chain.append(current.parent)
        current = store.categories.get(current.parent)
    return chain


def _sibling_exists(store, name, parent, ignore=None):
    for key, category in store.categories.items():
        if key == ignore:
            continue
        if key.lower() == name.lower() and category.parent == parent:
            return True
    return False


def manage_category(store, action, name, parent=None, new_name=None):
    """P5 (Member 1): As a warehouse manager, I want to group products into
    categories so that I can browse the product list easily.

    Rules:
        1. Category names are unique within the same parent
        2. A category cannot be inside itself
        3. A category with products cannot be deleted

    action is add, rename, delete or move. Returns the Category that was
    touched. Raises ValueError when a rule fails.
    """
    if action not in ACTIONS:
        raise ValueError("action must be add, rename, delete or move")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("category name is required")
    name = name.strip()
    existing = _find(store, name)

    if action == "add":
        # rule 2 first, otherwise "Tools inside Tools" would be reported
        # as a duplicate name and the real reason would be hidden
        if parent is not None and parent.strip().lower() == name.lower():
            raise ValueError("a category cannot be inside itself")
        # names are keys of store.categories, so a duplicate anywhere is
        # also a duplicate under the same parent (rule 1)
        if existing is not None:
            raise ValueError(f"category {existing} already exists")
        if parent is not None:
            parent = _find(store, parent)
            if parent is None:
                raise ValueError("parent category does not exist")
        category = Category(name, parent)
        store.categories[name] = category
        return category

    if existing is None:
        raise ValueError(f"category {name} does not exist")
    category = store.categories[existing]

    if action == "rename":
        if not isinstance(new_name, str) or not new_name.strip():
            raise ValueError("new name is required")
        new_name = new_name.strip()
        if _sibling_exists(store, new_name, category.parent, ignore=existing):
            raise ValueError(f"{new_name} already exists under "
                             f"{category.parent}")
        other = _find(store, new_name)
        if other is not None and other != existing:
            raise ValueError(f"category {other} already exists")
        del store.categories[existing]
        category.name = new_name
        store.categories[new_name] = category
        for product in store.products.values():
            if product.category == existing:
                product.category = new_name
        for child in store.categories.values():
            if child.parent == existing:
                child.parent = new_name
        return category

    if action == "move":
        if parent is None:
            category.parent = None
            return category
        parent_key = _find(store, parent)
        if parent_key is None:
            raise ValueError(f"parent {parent} does not exist")
        # rule 2 also covers grandchildren: Tools -> Drills -> Tools is a loop
        if parent_key == existing or existing in _ancestors(store, parent_key):
            raise ValueError("a category cannot be inside itself")
        if _sibling_exists(store, existing, parent_key, ignore=existing):
            raise ValueError(f"{existing} already exists under {parent_key}")
        category.parent = parent_key
        return category

    # delete
    in_use = [p.sku for p in store.products.values()
              if p.category == existing]
    if in_use:
        raise ValueError(f"category {existing} still has {len(in_use)} "
                         f"product(s)")
    children = [c.name for c in store.categories.values()
                if c.parent == existing]
    if children:
        raise ValueError(f"category {existing} still has subcategories: "
                         f"{', '.join(children)}")
    del store.categories[existing]
    return category
