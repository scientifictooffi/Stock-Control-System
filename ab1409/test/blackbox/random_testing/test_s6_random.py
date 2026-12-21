import random
import unittest
from ab1409.test.s6_fixtures import make_product, make_store
from stock_control.purchasing.alerts import generate_alerts

class TestS6RandomisedQuantities(unittest.TestCase):
    """Test class for s6 randomised quantities."""
    def test_random_zero_quantities_are_urgent(self):
        """Test that random zero quantities are urgent."""
        for i in range(20):
            p = make_product(sku=f"RND-{i:04d}", quantity=0)
            self.assertEqual(generate_alerts(make_store([p]))[0]["priority"], "urgent")

    def test_random_quantities_below_minimum_are_high(self):
        """Test that random quantities below minimum are high."""
        rng = random.Random(606)
        for i in range(20):
            minimum = rng.randint(2, 30)
            quantity = rng.randint(1, minimum - 1)
            p = make_product(sku=f"RND-{i:04d}", quantity=quantity, min_level=minimum, reorder_level=minimum + 10)
            self.assertEqual(generate_alerts(make_store([p]))[0]["priority"], "high")

    def test_random_quantities_at_or_above_reorder_have_no_alert(self):
        """Test that random quantities at or above reorder have no alert."""
        rng = random.Random(607)
        for i in range(20):
            reorder = rng.randint(2, 30)
            p = make_product(sku=f"RND-{i:04d}", quantity=reorder + rng.randint(0, 20), min_level=1, reorder_level=reorder)
            self.assertEqual(generate_alerts(make_store([p])), [])
