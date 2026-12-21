import unittest
from ab1409.test.s6_fixtures import make_product, make_store
from stock_control.purchasing.alerts import generate_alerts

class TestS6Branches(unittest.TestCase):
    """Test class for s6 branches."""
    def test_archived_and_active_branches(self):
        """Test that archived and active branches."""
        store = make_store([make_product("ABC-0001", 0, status="archived"), make_product("ABC-0002", 0)])
        self.assertEqual([x["sku"] for x in generate_alerts(store)], ["ABC-0002"])

    def test_each_stock_threshold_branch(self):
        """Test that each stock threshold branch."""
        products = [make_product("ABC-0001", 0), make_product("ABC-0002", 2), make_product("ABC-0003", 7), make_product("ABC-0004", 10)]
        self.assertEqual([x["priority"] for x in generate_alerts(make_store(products))], ["urgent", "high", "medium"])
