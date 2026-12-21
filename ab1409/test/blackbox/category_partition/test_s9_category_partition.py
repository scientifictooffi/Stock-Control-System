import unittest
from ab1409.test.s9_fixtures import make_store
from stock_control.purchasing.performance import rate_supplier


class TestS9Categories(unittest.TestCase):
    """Test class for s9 categories."""
    def test_grade_partitions(self):
        """Test that grade partitions."""
        store = make_store()
        for sid, grade in (("SUP1", "A"), ("SUP2", "B"),
                           ("SUP3", "C"), ("SUP4", "D")):
            with self.subTest(supplier=sid):
                self.assertEqual(rate_supplier(store, sid)["rating"], grade)

    def test_not_rated_partition(self):
        """Test that not rated partition."""
        self.assertEqual(rate_supplier(make_store(), "SUP5")["rating"],
                         "not rated yet")
