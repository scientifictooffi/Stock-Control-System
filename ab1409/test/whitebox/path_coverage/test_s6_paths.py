import unittest
from ab1409.test.s6_fixtures import make_product, make_store
from stock_control.purchasing.alerts import generate_alerts

class TestS6Paths(unittest.TestCase):
    def test_urgent_path(self): self.assertEqual(generate_alerts(make_store([make_product(quantity=0)]))[0]["priority"], "urgent")
    def test_high_path(self): self.assertEqual(generate_alerts(make_store([make_product(quantity=2)]))[0]["priority"], "high")
    def test_medium_path(self): self.assertEqual(generate_alerts(make_store([make_product(quantity=7)]))[0]["priority"], "medium")
    def test_no_alert_path(self): self.assertEqual(generate_alerts(make_store([make_product(quantity=10)])), [])
    def test_archived_skip_path(self): self.assertEqual(generate_alerts(make_store([make_product(quantity=0, status="archived")])), [])
