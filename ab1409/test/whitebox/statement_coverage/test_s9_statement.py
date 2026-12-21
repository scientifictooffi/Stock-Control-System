import unittest
from ab1409.test.s9_fixtures import make_store
from stock_control.purchasing.performance import rate_supplier


class TestS9Statements(unittest.TestCase):
    """Test class for s9 statements."""
    def test_metrics_are_returned(self):
        """Test that metrics are returned."""
        result = rate_supplier(make_store(), "SUP1")
        self.assertTrue({"supplier", "rating", "score", "on_time_rate",
                         "accepted_rate"}.issubset(result))
