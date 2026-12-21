"""P5 manage_category - black-box: random testing (Lecture 9, Lab 9).

Tools: random module with a fixed seed, unittest, coverage.py.
"""
import random
import unittest

from stock_control.models import Category, Product
from stock_control.products.categories import manage_category
from stock_control.store import Store

# fixed seed so the run is repeatable, same idea as pynguin --seed in Lab 9
SEED = 42
RUNS = 400
NAMES = ["Plumbing", "Tools", "Drills", "Hand tools", "Garden", "tools",
         "", " ", "Saws", 5]
ACTIONS = ["add", "rename", "delete", "move", "copy"]


def random_store(rng):
    store = Store()
    store.categories["Plumbing"] = Category("Plumbing")
    store.categories["Tools"] = Category("Tools")
    if rng.random() < 0.7:
        store.categories["Drills"] = Category("Drills", "Tools")
    if rng.random() < 0.5:
        store.categories["Hand tools"] = Category("Hand tools", "Tools")
    if rng.random() < 0.6:
        store.products["PIP-0001"] = Product("PIP-0001", "Pipe",
                                             "Plumbing", 1.0)
    if rng.random() < 0.4:
        store.products["DRL-0001"] = Product("DRL-0001", "Drill",
                                             "Drills", 1.0)
    return store


def find(store, name):
    if not isinstance(name, str):
        return None
    for key in store.categories:
        if key.lower() == name.lower():
            return key
    return None


def ancestors(store, name):
    out = []
    cat = store.categories.get(name)
    while cat is not None and cat.parent is not None:
        out.append(cat.parent)
        cat = store.categories.get(cat.parent)
    return out


def oracle(store, action, name, parent, new_name):
    # same rules written a second time, independently of the code
    if action not in ("add", "rename", "delete", "move"):
        return "error"
    if not isinstance(name, str) or not name.strip():
        return "error"
    name = name.strip()
    key = find(store, name)
    if action == "add":
        if key is not None:
            return "error"
        if parent is not None:
            pk = find(store, parent)
            if pk is None or pk.lower() == name.lower():
                return "error"
        return "ok"
    if key is None:
        return "error"
    if action == "rename":
        if not isinstance(new_name, str) or not new_name.strip():
            return "error"
        other = find(store, new_name.strip())
        if other is not None and other != key:
            return "error"
        return "ok"
    if action == "move":
        if parent is None:
            return "ok"
        pk = find(store, parent)
        if pk is None or pk == key or key in ancestors(store, pk):
            return "error"
        return "ok"
    if any(p.category == key for p in store.products.values()):
        return "error"
    if any(c.parent == key for c in store.categories.values()):
        return "error"
    return "ok"


class TestManageCategoryRandom(unittest.TestCase):

    def test_random_calls_match_oracle(self):
        rng = random.Random(SEED)
        outcomes = set()
        for _ in range(RUNS):
            store = random_store(rng)
            action = rng.choice(ACTIONS)
            name = rng.choice(NAMES)
            parent = rng.choice([None] + NAMES[:5])
            new_name = rng.choice([None] + NAMES)
            expected = oracle(store, action, name, parent, new_name)
            outcomes.add((action, expected))
            before = len(store.categories)
            if expected == "error":
                with self.assertRaises(ValueError,
                                       msg=(action, name, parent, new_name)):
                    manage_category(store, action, name, parent, new_name)
                self.assertEqual(before, len(store.categories))
            else:
                cat = manage_category(store, action, name, parent, new_name)
                if action == "delete":
                    self.assertNotIn(cat.name, store.categories)
                else:
                    self.assertIs(cat, store.categories[cat.name])
        # every action must have produced both an error and a success
        for action in ("add", "rename", "delete", "move"):
            self.assertIn((action, "ok"), outcomes)
            self.assertIn((action, "error"), outcomes)


if __name__ == "__main__":
    unittest.main()
