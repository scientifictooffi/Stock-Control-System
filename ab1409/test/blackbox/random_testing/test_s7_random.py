import random
import unittest
from ab1409.test.s7_fixtures import make_product, make_store
from stock_control.purchasing.reorder import suggest_reorder


class TestS7RandomInvariants(unittest.TestCase):
    """Test class for s7 random invariants."""
    def test_suggestions_are_pack_multiples_and_respect_maximum(self):
        """Test that suggestions are pack multiples and respect maximum."""
        rng = random.Random(7)
        for _ in range(100):
            maximum = rng.randint(30, 300)
            current = rng.randint(0, maximum)
            pack = rng.randint(1, 20)
            product = make_product(quantity=current, max_level=maximum)
            store = make_store(product, rng.randint(1, 30), pack)
            result = suggest_reorder(store, product.sku, rng.uniform(0.1, 8))
            if result:
                amount = result["suggested_quantity"]
                self.assertGreater(amount, 0)
                self.assertEqual(amount % pack, 0)
                self.assertLessEqual(current + amount, maximum)


if __name__ == "__main__":
    unittest.main()
