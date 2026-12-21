import random
import unittest
from ab1409.test.s9_fixtures import make_store
from stock_control.purchasing.performance import rate_supplier


class TestS9Random(unittest.TestCase):
    """Test class for s9 random."""
    def test_random_valid_counters(self):
        """Test that random valid counters."""
        random.seed(9)
        store = make_store()
        supplier = store.suppliers["SUP1"]
        for _ in range(40):
            total = random.randint(3, 100)
            supplier.deliveries_total = total
            supplier.deliveries_on_time = random.randint(0, total)
            supplier.rejected_goods = random.randint(0, total)
            result = rate_supplier(store, "SUP1")
            self.assertIn(result["rating"], ("A", "B", "C", "D"))
            self.assertTrue(0 <= result["score"] <= 1)
