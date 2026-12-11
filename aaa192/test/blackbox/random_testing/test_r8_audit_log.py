"""R8 query_audit_log and record - black-box: random testing (seed 8)."""
import random
import string
import unittest

from aaa192.test.r8_fixtures import make_store, view
from stock_control.reporting.audit import record


class TestAuditLogRandom(unittest.TestCase):

    def setUp(self):
        self.random = random.Random(8)

    def test_random_actions(self):
        for _ in range(50):
            word = "".join(self.random.choices(string.ascii_letters, k=6))
            with self.assertRaises(ValueError):
                record(make_store(), "manager", word, "TLS-0001")
            with self.assertRaises(ValueError):
                view(make_store(), action=word)

    def test_random_changes(self):
        for _ in range(50):
            store = make_store()
            user = self.random.choice(["admin", "manager"])
            action = self.random.choice(["add", "edit", "delete"])
            record(store, user, action, "TLS-0001")
            self.assertEqual(["AU0001"], view(store, user=user,
                                              action=action))
            self.assertEqual([], view(store, start_date="2000-01-01",
                                      end_date="2000-01-31"))


if __name__ == "__main__":
    unittest.main()
