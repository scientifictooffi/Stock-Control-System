import unittest
from ab1409.test.s9_fixtures import make_store
from stock_control.purchasing.performance import rate_supplier


class TestS9Performance(unittest.TestCase):
    """Test class for s9 performance."""
    def test_grades_a_to_d(self):
        """Test that grades a to d."""
        store = make_store()
        expected = {"SUP1": "A", "SUP2": "B", "SUP3": "C", "SUP4": "D"}
        for sid, grade in expected.items():
            with self.subTest(supplier=sid):
                self.assertEqual(rate_supplier(store, sid)["rating"], grade)

    def test_fewer_than_three_is_not_rated(self):
        """Test that fewer than three is not rated."""
        result = rate_supplier(make_store(), "SUP5")
        self.assertEqual(result["rating"], "not rated yet")
        self.assertIsNone(result["score"])

    def test_unknown_supplier(self):
        """Test that unknown supplier."""
        with self.assertRaises(KeyError):
            rate_supplier(make_store(), "MISSING")

    def test_invalid_counters(self):
        """Test that invalid counters."""
        store = make_store()
        store.suppliers["SUP1"].deliveries_total = -1
        with self.assertRaises(ValueError):
            rate_supplier(store, "SUP1")

    def test_on_time_cannot_exceed_total(self):
        """Test that on time cannot exceed total."""
        store = make_store()
        store.suppliers["SUP1"].deliveries_on_time = 11
        with self.assertRaises(ValueError):
            rate_supplier(store, "SUP1")


if __name__ == "__main__":
    unittest.main()
