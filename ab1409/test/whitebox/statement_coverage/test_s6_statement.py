import unittest
from ab1409.test.s6_fixtures import make_product, make_store
from stock_control.purchasing.alerts import generate_alerts

class TestS6Statements(unittest.TestCase):
    """Test class for s6 statements."""
    def test_all_priority_statements(self):
        """Test that all priority statements."""
        products = [make_product("ABC-0001", 0), make_product("ABC-0002", 2), make_product("ABC-0003", 7), make_product("ABC-0004", 10)]
        self.assertEqual([x["priority"] for x in generate_alerts(make_store(products))], ["urgent", "high", "medium"])
