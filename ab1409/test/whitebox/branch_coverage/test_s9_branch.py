import unittest
from ab1409.test.s9_fixtures import make_store
from stock_control.purchasing.performance import rate_supplier


class TestS9Branches(unittest.TestCase):
    """Test class for s9 branches."""
    def test_all_rating_branches(self):
        """Test that all rating branches."""
        store = make_store()
        self.assertEqual(rate_supplier(store, "SUP5")["rating"], "not rated yet")
        for sid, grade in (("SUP1", "A"), ("SUP2", "B"),
                           ("SUP3", "C"), ("SUP4", "D")):
            self.assertEqual(rate_supplier(store, sid)["rating"], grade)

    def test_invalid_count_branch(self):
        """Test that invalid count branch."""
        store = make_store()
        store.suppliers["SUP1"].rejected_goods = -1
        with self.assertRaises(ValueError):
            rate_supplier(store, "SUP1")
