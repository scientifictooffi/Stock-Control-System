import unittest
from ab1409.test.s8_fixtures import make_store
from stock_control.purchasing.selection import select_best_supplier


class TestS8Paths(unittest.TestCase):
    def test_selection_path(self):
        self.assertIn("supplier", select_best_supplier(make_store(), "P1", 1))

    def test_suspended_link_is_skipped(self):
        self.assertNotEqual(
            select_best_supplier(make_store(), "P1", 1)["supplier"].status,
            "suspended")
