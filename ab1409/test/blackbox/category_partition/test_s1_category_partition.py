import unittest
from ab1409.test.s1_s3_category_fixtures import make_supplier_store
from stock_control.purchasing.suppliers import save_supplier


class TestS1Categories(unittest.TestCase):
    """Test class for s1 categories."""
    def test_create_supplier(self):
        """Test that create supplier."""
        store = make_supplier_store()
        supplier = save_supplier(store, "  New Supplier  ", "new@example.com", "+44 (0)7123-456789")
        self.assertEqual(supplier.supplier_id, "SUP0004")
        self.assertEqual(supplier.name, "New Supplier")

    def test_blank_and_duplicate_names(self):
        """Test that blank and duplicate names."""
        for name in ("", "   "):
            with self.subTest(name=name), self.assertRaises(ValueError):
                save_supplier(make_supplier_store(), name, "new@example.com", "07123456789")
        with self.assertRaises(ValueError):
            save_supplier(make_supplier_store(), " alpha ", "new@example.com", "07123456789")

    def test_invalid_email_phone_and_status(self):
        """Test that invalid email phone and status."""
        cases = [("bad", "07123456789", "active"), ("new@example.com", "123456", "active"),
                 ("new@example.com", "1234567890123456", "active"),
                 ("new@example.com", "07123abc789", "active"),
                 ("new@example.com", "07123456789", "pending")]
        for email, phone, status in cases:
            with self.subTest(email=email, phone=phone, status=status), self.assertRaises(ValueError):
                save_supplier(make_supplier_store(), "New", email, phone, status)

    def test_edit_and_unknown_id(self):
        """Test that edit and unknown id."""
        store = make_supplier_store()
        self.assertEqual(save_supplier(store, "Alpha Updated", "updated@example.com", "07123456789", supplier_id="SUP1").name, "Alpha Updated")
        with self.assertRaises(KeyError):
            save_supplier(store, "Unknown", "unknown@example.com", "07123456789", supplier_id="MISSING")

    def test_suspended_supplier_reactivation_rules(self):
        """Test that suspended supplier reactivation rules."""
        store = make_supplier_store()
        with self.assertRaises(ValueError):
            save_supplier(store, "Beta", "beta@example.com", "07123456789", status="suspended", supplier_id="SUP2")
        with self.assertRaises(ValueError):
            save_supplier(store, "Changed Beta", "beta@example.com", "07123456789", status="active", supplier_id="SUP2")
        self.assertEqual(save_supplier(store, "Beta", "beta@example.com", "07123456789", status="active", supplier_id="SUP2").status, "active")


if __name__ == "__main__":
    unittest.main()

