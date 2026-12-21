import math
import unittest
from ab1409.test.s1_s3_category_fixtures import make_link_store
from stock_control.purchasing.suppliers import link_product_supplier


class TestS2Categories(unittest.TestCase):
    """Test class for s2 categories."""
    def test_valid_boundary_values(self):
        """Test that valid boundary values."""
        for lead in (1, 90):
            store = make_link_store()
            link = link_product_supplier(store, "SKU1", "SUP1", 0.01, lead, preferred=True, pack_size=1)
            self.assertEqual(link.lead_time_days, lead)
            self.assertEqual(store.products["SKU1"].preferred_supplier, "SUP1")

    def test_missing_and_inactive_entities(self):
        """Test that missing and inactive entities."""
        for sku, sid, error in [("MISSING", "SUP1", KeyError), ("SKU1", "MISSING", KeyError), ("SKU2", "SUP1", ValueError), ("SKU1", "SUP2", ValueError)]:
            with self.subTest(sku=sku, supplier=sid), self.assertRaises(error):
                link_product_supplier(make_link_store(), sku, sid, 10.0, 5)

    def test_invalid_prices(self):
        """Test that invalid prices."""
        for price in (0, -1, True, math.inf):
            with self.subTest(price=price), self.assertRaises(ValueError):
                link_product_supplier(make_link_store(), "SKU1", "SUP1", price, 5)

    def test_invalid_lead_pack_and_preferred(self):
        """Test that invalid lead pack and preferred."""
        cases = [(0, 1, False), (91, 1, False), (2.5, 1, False), (True, 1, False), (5, 0, False), (5, 1.5, False), (5, 1, "yes")]
        for lead, pack, preferred in cases:
            with self.subTest(lead=lead, pack=pack, preferred=preferred), self.assertRaises(ValueError):
                link_product_supplier(make_link_store(), "SKU1", "SUP1", 10.0, lead, preferred=preferred, pack_size=pack)

    def test_preferred_conflict_and_update_existing_link(self):
        """Test that preferred conflict and update existing link."""
        store = make_link_store()
        link_product_supplier(store, "SKU1", "SUP1", 10.0, 5, preferred=True)
        store.suppliers["SUP3"] = store.suppliers["SUP1"].__class__("SUP3", "Gamma", "gamma@example.com", "07123456789")
        with self.assertRaises(ValueError):
            link_product_supplier(store, "SKU1", "SUP3", 11.0, 6, preferred=True)
        updated = link_product_supplier(store, "SKU1", "SUP1", 12.0, 7, preferred=False, pack_size=3)
        self.assertEqual(len(store.product_suppliers), 1)
        self.assertEqual(updated.price, 12.0)
        self.assertEqual(updated.pack_size, 3)
        self.assertIsNone(store.products["SKU1"].preferred_supplier)


if __name__ == "__main__":
    unittest.main()
