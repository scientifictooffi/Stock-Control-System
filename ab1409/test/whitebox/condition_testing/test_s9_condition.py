import unittest

from ab1409.test.s9_fixtures import make_store
from stock_control.purchasing.performance import rate_supplier


class TestS9Conditions(unittest.TestCase):
    """Test individual conditions in supplier performance rating."""

    def test_boolean_delivery_count_is_rejected(self):
        store = make_store()
        store.suppliers["SUP1"].deliveries_total = True

        with self.assertRaises(ValueError):
            rate_supplier(store, "SUP1")

    def test_non_integer_delivery_count_is_rejected(self):
        store = make_store()
        store.suppliers["SUP1"].deliveries_total = 10.5

        with self.assertRaises(ValueError):
            rate_supplier(store, "SUP1")

    def test_negative_rejected_goods_is_rejected(self):
        store = make_store()
        store.suppliers["SUP1"].rejected_goods = -1

        with self.assertRaises(ValueError):
            rate_supplier(store, "SUP1")

    def test_rejected_goods_above_total_caps_accepted_rate(self):
        store = make_store()
        supplier = store.suppliers["SUP1"]
        supplier.deliveries_total = 3
        supplier.deliveries_on_time = 3
        supplier.rejected_goods = 4

        result = rate_supplier(store, "SUP1")

        self.assertEqual(result["accepted_rate"], 0.0)
        self.assertEqual(result["score"], 0.5)


if __name__ == "__main__":
    unittest.main()
