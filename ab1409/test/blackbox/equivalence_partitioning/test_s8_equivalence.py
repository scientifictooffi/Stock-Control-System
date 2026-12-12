import unittest
from ab1409.test.s8_fixtures import make_store
from stock_control.purchasing.selection import select_best_supplier


class TestS8Equivalence(unittest.TestCase):
    def test_active_and_suspended_partition(self):
        result = select_best_supplier(make_store(), "P1", 2)
        self.assertEqual(result["supplier"].status, "active")

    def test_suspended_only_partition(self):
        store = make_store()
        store.product_suppliers = store.product_suppliers[2:]
        with self.assertRaises(ValueError):
            select_best_supplier(store, "P1", 2)
