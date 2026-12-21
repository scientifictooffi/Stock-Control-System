import unittest
from ab1409.test.s456_fixtures import make_store, PO_ID
from stock_control.purchasing.approval import approve_order


class TestS4Conditions(unittest.TestCase):
    """Test class for s4 conditions."""
    def test_invalid_status_condition(self):
        """Test that invalid status condition."""
        store = make_store(status="received")
        with self.assertRaises(ValueError):
            approve_order(store, PO_ID, "manager1")

    def test_invalid_amount_conversion_condition(self):
        """Test that invalid amount conversion condition."""
        store = make_store()
        store.purchase_orders[PO_ID].total_ex_vat = "invalid"
        with self.assertRaises(ValueError):
            approve_order(store, PO_ID, "manager1")

    def test_negative_amount_condition(self):
        """Test that negative amount condition."""
        store = make_store(total=-1)
        with self.assertRaises(ValueError):
            approve_order(store, PO_ID, "manager1")


if __name__ == "__main__":
    unittest.main()
