import unittest
from ab1409.test.s6_fixtures import make_product, make_store
from stock_control.purchasing.alerts import generate_alerts

class TestS6EquivalencePartitions(unittest.TestCase):
    def test_out_of_stock_partition(self): self.assertEqual(generate_alerts(make_store([make_product(quantity=0)]))[0]["priority"], "urgent")
    def test_below_minimum_partition(self): self.assertEqual(generate_alerts(make_store([make_product(quantity=2)]))[0]["priority"], "high")
    def test_between_minimum_and_reorder_partition(self): self.assertEqual(generate_alerts(make_store([make_product(quantity=7)]))[0]["priority"], "medium")
    def test_normal_stock_partition(self): self.assertEqual(generate_alerts(make_store([make_product(quantity=10)])), [])
    def test_archived_partition(self): self.assertEqual(generate_alerts(make_store([make_product(quantity=0, status="archived")])), [])
