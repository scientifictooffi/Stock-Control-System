"""R6 turnover_ratio - white-box: loop testing (0, 1, 2 and many)."""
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

    # two passes: 20 received and 15 sold (hammer_store)
    def test_two_movements(self):
        self.assertEqual(2, len(hammer_store().movements))
        self.assertEqual(75, november(hammer_store())["cost_of_goods_sold"])

    # five passes: 3 sales of 5 and 2 receipts of 10
    def test_five_movements(self):
        store = make_store(15, 5.0, [("receive", 10, "2026-11-02"),
                                     ("issue", 5, "2026-11-05"),
                                     ("issue", 5, "2026-11-10"),
                                     ("receive", 10, "2026-11-15"),
                                     ("issue", 5, "2026-11-20")])
        self.assertEqual(75, november(store)["cost_of_goods_sold"])


if __name__ == "__main__":
    unittest.main()
