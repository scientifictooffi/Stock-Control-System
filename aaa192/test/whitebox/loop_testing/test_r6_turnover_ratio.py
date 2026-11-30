"""R6 turnover_ratio - white-box: loop testing (0, 1 and many)."""
import unittest

from aaa192.test.r6_fixtures import hammer_store, make_store, november


class TestTurnoverRatioLoopTesting(unittest.TestCase):

    def test_no_movements(self):
        self.assertEqual(0, november(make_store(10))["turnover"])

    def test_one_movement(self):
        store = make_store(5, 5.0, [("issue", 5, "2026-11-10")])
        self.assertEqual(0.67, november(store)["turnover"])

    def test_many_movements(self):
        self.assertEqual(1.2, november(hammer_store())["turnover"])


if __name__ == "__main__":
    unittest.main()
