import random
import unittest
from ab1409.test.s8_fixtures import make_store
from stock_control.purchasing.selection import select_best_supplier


class TestS8Random(unittest.TestCase):
    """Test class for s8 random."""
    def test_positive_quantities_return_bounded_score(self):
        """Test that positive quantities return bounded score."""
        random.seed(8)
        for _ in range(30):
            result = select_best_supplier(
                make_store(), "P1", random.randint(1, 10000))
            self.assertGreaterEqual(result["score"], 0)
            self.assertLessEqual(result["score"], 1)
