import unittest
from ab1409.test.s456_fixtures import make_store, PO_ID
from stock_control.purchasing.approval import approve_order

class TestS4RepresentativePaths(unittest.TestCase):
    """Test class for s4 representative paths."""
    def test_automatic_approval_path(self):
        """Test that automatic approval path."""
        self.assertEqual(approve_order(make_store(total=500), PO_ID, None).status, "sent")

    def test_manager_approval_path(self):
        """Test that manager approval path."""
        self.assertEqual(approve_order(make_store(total=2500), PO_ID, "manager1").status, "sent")

    def test_admin_approval_path(self):
        """Test that admin approval path."""
        self.assertEqual(approve_order(make_store(total=6000), PO_ID, "owner1").status, "sent")

    def test_rejection_path(self):
        """Test that rejection path."""
        self.assertEqual(approve_order(make_store(total=2500), PO_ID, "manager1", "reject").status, "rejected")

if __name__ == "__main__":
    unittest.main()
