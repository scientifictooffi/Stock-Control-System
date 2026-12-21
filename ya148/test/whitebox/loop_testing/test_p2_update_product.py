"""P2 update_product - white-box: loop testing (Lecture 9).

Tools: unittest, coverage.py.
"""
import unittest

from stock_control.models import Category, Movement, Product
from stock_control.products.catalogue import update_product
from stock_control.store import Store
from stock_control.models import OrderLine
from ya148.test.p2_orders import add_order


def make_store():
    store = Store()
    store.categories["Plumbing"] = Category("Plumbing")
    store.categories["Tools"] = Category("Tools")
    store.products["PIP-0001"] = Product("PIP-0001", "Copper pipe",
                                         "Plumbing", 4.5, 2.0, 10)
    store.products["TAP-0001"] = Product("TAP-0001", "Brass tap",
                                         "Plumbing", 12.0)
    store.products["OLD-0001"] = Product("OLD-0001", "Old valve",
                                         "Plumbing", 3.0, status="archived")
    store.movements.append(Movement("MV-1", "PIP-0001", "receipt", 10,
                                    "Main", "2026-11-03"))
    return store


# Loop A: "for field, value in changes.items()" checks every field and
# fills cleaned. It is stopped early when _check_change or the editable
# field test raises, so nothing is saved for a half valid request.
# Loop B: "for field, value in cleaned.items()" copies the checked values
# onto the product, it runs once for every entry in cleaned.
class TestUpdateProductChangesLoop(unittest.TestCase):

    def test_invalid_last_field_rolls_back_prior_valid_fields(self):
        for field, value in (("sku", "bad"), ("sku", "PIP-0001"),
                             ("category", "Missing"), ("price", 0)):
            with self.subTest(field=field, value=value):
                store = make_store()
                item = store.products["TAP-0001"]
                before = vars(item).copy()
                with self.assertRaises(ValueError):
                    update_product(
                        store, item.sku, {"name": "New", field: value})
                self.assertEqual(before, vars(item))

    def test_matching_order_after_unrelated_lines(self):
        for size in (0, 1, 2, 20):
            with self.subTest(unrelated_lines=size):
                store = make_store()
                add_order(store)
                order = store.purchase_orders["PO-1"]
                order.lines[:0] = [OrderLine("PIP-0001", 1, 4.5)
                                   for _ in range(size)]
                with self.assertRaisesRegex(ValueError, "open purchase order"):
                    update_product(store, "TAP-0001", {"sku": "TAP-0002"})

    # Case 1: zero iterations, the empty dictionary is rejected before
    # the loop is reached
    def test_zero_changes(self):
        store = make_store()
        with self.assertRaises(ValueError):
            update_product(store, "TAP-0001", {})
        self.assertEqual("Brass tap", store.products["TAP-0001"].name)

    # Case 2: one iteration
    def test_one_change(self):
        product = update_product(make_store(), "TAP-0001", {"price": 9.0})
        self.assertEqual(9.0, product.price)
        self.assertEqual("Brass tap", product.name)

    # Case 3: two iterations
    def test_two_changes(self):
        product = update_product(make_store(), "TAP-0001",
                                 {"name": "Mixer tap", "price": 9.0})
        self.assertEqual(("Mixer tap", 9.0), (product.name, product.price))

    # Case 4: typical number, four fields
    def test_four_changes(self):
        product = update_product(make_store(), "TAP-0001",
                                 {"name": "Mixer tap", "category": "Tools",
                                  "price": 9.0, "cost": 4.0})
        self.assertEqual(("Mixer tap", "Tools", 9.0, 4.0),
                         (product.name, product.category, product.price,
                          product.cost))

    # Case 5: many iterations, every editable field including the sku
    def test_all_five_fields(self):
        store = make_store()
        update_product(store, "TAP-0001",
                       {"sku": "NEW-0001", "name": "Mixer tap",
                        "category": "Tools", "price": 9.0, "cost": 4.0})
        product = store.products["NEW-0001"]
        self.assertEqual(("NEW-0001", "Mixer tap", "Tools", 9.0, 4.0),
                         (product.sku, product.name, product.category,
                          product.price, product.cost))

    # Early exit: the first field is not editable
    def test_exit_on_first_iteration(self):
        store = make_store()
        with self.assertRaises(ValueError):
            update_product(store, "TAP-0001",
                           {"colour": "red", "name": "Mixer tap"})
        self.assertEqual("Brass tap", store.products["TAP-0001"].name)

    # Early exit: first field is fine, the second one is invalid, so the
    # first change must not be saved
    def test_exit_on_second_iteration(self):
        store = make_store()
        with self.assertRaises(ValueError):
            update_product(store, "TAP-0001",
                           {"name": "Mixer tap", "price": 0})
        self.assertEqual("Brass tap", store.products["TAP-0001"].name)

    # Early exit: the last of four fields is invalid
    def test_exit_on_last_iteration(self):
        store = make_store()
        with self.assertRaises(ValueError):
            update_product(store, "TAP-0001",
                           {"name": "Mixer tap", "category": "Tools",
                            "price": 9.0, "cost": -1})
        product = store.products["TAP-0001"]
        self.assertEqual(("Brass tap", "Plumbing", 12.0),
                         (product.name, product.category, product.price))

    # Loop B with many products in the store, only one is changed
    def test_many_products_in_store(self):
        store = make_store()
        for number in range(50):
            sku = f"EXT-{number:04d}"
            store.products[sku] = Product(sku, "Extra", "Plumbing", 1.0)
        update_product(store, "EXT-0049", {"name": "Changed"})
        self.assertEqual("Changed", store.products["EXT-0049"].name)
        self.assertEqual("Extra", store.products["EXT-0048"].name)


# _check_change calls _has_stock_history for a sku change. It loops over
# store.movements through any(), which stops at the first match.
class TestUpdateProductMovementsLoop(unittest.TestCase):

    def test_zero_movements(self):
        store = make_store()
        store.movements.clear()
        update_product(store, "PIP-0001", {"sku": "NEW-0001"})
        self.assertIn("NEW-0001", store.products)

    def test_one_movement_for_the_sku(self):
        with self.assertRaises(ValueError):
            update_product(make_store(), "PIP-0001", {"sku": "NEW-0001"})

    def test_one_movement_for_other_sku(self):
        store = make_store()
        update_product(store, "TAP-0001", {"sku": "NEW-0001"})
        self.assertIn("NEW-0001", store.products)

    def test_many_movements_none_for_the_sku(self):
        store = make_store()
        for number in range(50):
            store.movements.append(Movement(f"MV-{number + 10}", "PIP-0001",
                                            "receipt", 1, "Main",
                                            "2026-11-04"))
        update_product(store, "TAP-0001", {"sku": "NEW-0001"})
        self.assertIn("NEW-0001", store.products)

    def test_many_movements_match_is_the_last_one(self):
        store = make_store()
        for number in range(50):
            store.movements.append(Movement(f"MV-{number + 10}", "PIP-0001",
                                            "receipt", 1, "Main",
                                            "2026-11-04"))
        store.movements.append(Movement("MV-99", "TAP-0001", "receipt", 1,
                                        "Main", "2026-11-05"))
        with self.assertRaises(ValueError):
            update_product(store, "TAP-0001", {"sku": "NEW-0001"})


# Loop A has a natural maximum, n = 5 (the five editable fields).
class TestUpdateProductChangesLoopN(unittest.TestCase):

    def test_m_passes(self):
        product = update_product(make_store(), "TAP-0001",
                                 {"name": "Mixer tap", "category": "Tools",
                                  "price": 9.0})
        self.assertEqual(("Mixer tap", "Tools", 9.0),
                         (product.name, product.category, product.price))

    def test_n_minus_one_passes(self):
        product = update_product(make_store(), "TAP-0001",
                                 {"sku": "NEW-0001", "name": "Mixer tap",
                                  "category": "Tools", "price": 9.0})
        self.assertEqual(("NEW-0001", "Mixer tap", "Tools", 9.0),
                         (product.sku, product.name, product.category,
                          product.price))

    def test_n_passes(self):
        store = make_store()
        update_product(store, "TAP-0001",
                       {"sku": "NEW-0001", "name": "Mixer tap",
                        "category": "Tools", "price": 9.0, "cost": 4.0})
        product = store.products["NEW-0001"]
        self.assertEqual(("Mixer tap", "Tools", 9.0, 4.0),
                         (product.name, product.category, product.price,
                          product.cost))
        self.assertNotIn("TAP-0001", store.products)

    def test_n_plus_one_passes(self):
        store = make_store()
        with self.assertRaises(ValueError):
            update_product(store, "TAP-0001",
                           {"sku": "NEW-0001", "name": "Mixer tap",
                            "category": "Tools", "price": 9.0, "cost": 4.0,
                            "colour": "red"})
        product = store.products["TAP-0001"]
        self.assertEqual(("Brass tap", "Plumbing", 12.0),
                         (product.name, product.category, product.price))
        self.assertNotIn("NEW-0001", store.products)
