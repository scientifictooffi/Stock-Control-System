import unittest
from ab1409.test.s6_fixtures import make_product, make_store
from stock_control.purchasing.alerts import generate_alerts

class TestS6CategoryPartition(unittest.TestCase):
    def test_active_out_of_stock(self): self.assertEqual(generate_alerts(make_store([make_product(quantity=0)]))[0]["priority"], "urgent")
    def test_active_below_safety(self): self.assertEqual(generate_alerts(make_store([make_product(quantity=1)]))[0]["priority"], "high")
    def test_active_below_reorder(self): self.assertEqual(generate_alerts(make_store([make_product(quantity=6)]))[0]["priority"], "medium")
    def test_active_normal(self): self.assertEqual(generate_alerts(make_store([make_product(quantity=10)])), [])
    def test_archived_out_of_stock(self): self.assertEqual(generate_alerts(make_store([make_product(quantity=0, status="archived")])), [])
