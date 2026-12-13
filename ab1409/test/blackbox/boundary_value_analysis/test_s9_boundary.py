import unittest
from ab1409.test.s9_fixtures import make_store
from stock_control.purchasing.performance import rate_supplier


class TestS9Boundary(unittest.TestCase):
    def test_two_deliveries_not_rated(self):
        self.assertEqual(rate_supplier(make_store(), "SUP5")["rating"],
                         "not rated yet")

    def test_three_deliveries_is_rated(self):
        store = make_store()
        supplier = store.suppliers["SUP5"]
        supplier.deliveries_total = 3
        supplier.deliveries_on_time = 3
        self.assertEqual(rate_supplier(store, "SUP5")["rating"], "A")
