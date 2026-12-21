"""Checked-in representative tests derived from S4_Approval.tsl."""
import unittest
from ab1409.test.s456_fixtures import make_store, PO_ID
from stock_control.purchasing.approval import approve_order

class TestS4CategoryPartition(unittest.TestCase):
    """Test class for s4 category partition."""
    def test_value_below_auto_threshold(self):
        """Test that value below auto threshold."""
        self.assertEqual(approve_order(make_store(total=999.99), PO_ID, None).status, "sent")

    def test_exact_manager_threshold(self):
        """Test that exact manager threshold."""
        self.assertEqual(approve_order(make_store(total=1000), PO_ID, "manager1").status, "sent")

    def test_middle_manager_partition(self):
        """Test that middle manager partition."""
        self.assertEqual(approve_order(make_store(total=2500), PO_ID, "manager1").status, "sent")

    def test_exact_upper_manager_threshold(self):
        """Test that exact upper manager threshold."""
        self.assertEqual(approve_order(make_store(total=5000), PO_ID, "manager1").status, "sent")

    def test_admin_partition(self):
        """Test that admin partition."""
        with self.assertRaises(PermissionError):
            approve_order(make_store(total=5000.01), PO_ID, "manager1")
        self.assertEqual(approve_order(make_store(total=5000.01), PO_ID, "owner1").status, "sent")

    def test_unknown_order_partition(self):
        """Test that unknown order partition."""
        with self.assertRaises(KeyError):
            approve_order(make_store(), "missing", None)

    def test_invalid_decision_partition(self):
        """Test that invalid decision partition."""
        with self.assertRaises(ValueError):
            approve_order(make_store(), PO_ID, None, "invalid")

if __name__ == "__main__":
    unittest.main()
