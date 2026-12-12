"""R5 abc_classify - black-box: random testing (seed 5)."""
import random
import unittest

from aaa192.test.r5_fixtures import tools_store
from stock_control.reporting.analysis import abc_classify


class TestAbcClassifyRandom(unittest.TestCase):

    def setUp(self):
        self.random = random.Random(5)

    def test_random_sales(self):
        for _ in range(50):
            sales = {sku: self.random.randint(0, 50)
                     for sku in tools_store().products}
            lines = abc_classify(tools_store(), sales)
            values = [line["sales_value"] for line in lines]
            self.assertEqual(sorted(values, reverse=True), values)
            groups = [line["class"] for line in lines]
            self.assertEqual(sorted(groups), groups)

    def test_random_negative_sales(self):
        for _ in range(50):
            sold = self.random.randint(-100, -1)
            with self.assertRaises(ValueError):
                abc_classify(tools_store(), {"SAW-0001": sold})


if __name__ == "__main__":
    unittest.main()
