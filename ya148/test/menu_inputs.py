"""Fixed inputs and clock for the P1–P9 text menu tests."""
from unittest.mock import patch

import main
from stock_control.models import Category, Product
from stock_control.store import Store


def make_store():
    store = Store()
    store.categories["Tools"] = Category("Tools")
    store.products["DRL-0001"] = Product(
        "DRL-0001", "Drill", "Tools", 10.0, 4.0, 20, box_size=5)
    return store


def enter(action, store, *answers):
    """Check that the wrapper consumes exactly the answers on this path."""
    with patch("builtins.input", side_effect=answers) as prompts, \
            patch.object(main, "today", return_value="2026-06-15"):
        result = action(store)
        if prompts.call_count != len(answers):
            raise AssertionError(f"{action.__name__}: unused answers")
        return result
