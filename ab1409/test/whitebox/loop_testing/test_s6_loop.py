import unittest

from ab1409.test.s456_fixtures import make_store
from stock_control.purchasing.alerts import generate_alerts


class TestS6Loop(unittest.TestCase):

    """Test class for s6 loop."""
    def test_alert_generation_processes_multiple_products(self):
        """Test that alert generation processes multiple products."""
        store = make_store()

        store.products["SKU-A"].quantity = 0
        store.products["SKU-B"].quantity = 3
        store.products["SKU-B"].min_level = 5
        store.products["SKU-B"].reorder_level = 8

        alerts = generate_alerts(store)
        alerts_by_sku = {alert["sku"]: alert for alert in alerts}

        self.assertEqual(alerts_by_sku["SKU-A"]["priority"], "urgent")
        self.assertEqual(alerts_by_sku["SKU-B"]["priority"], "high")
        self.assertNotIn("OLD", alerts_by_sku)
        self.assertEqual(len(alerts), 2)


if __name__ == "__main__":
    unittest.main()
