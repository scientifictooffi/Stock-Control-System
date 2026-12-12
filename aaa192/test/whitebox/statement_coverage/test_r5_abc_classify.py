"""R5 abc_classify - white-box: statement coverage."""
import unittest

from aaa192.test.r5_fixtures import TOOLS_SALES, classes, tools_store
from stock_control.reporting.analysis import abc_classify


class TestAbcClassifyStatementCoverage(unittest.TestCase):

    def test_wrong_limits(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, a_limit="80")
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), TOOLS_SALES, a_limit=90, b_limit=20)

    def test_wrong_sales(self):
        with self.assertRaises(ValueError):
            abc_classify(tools_store(), {"DRL-0001": -1})

    def test_every_class(self):
        self.assertEqual([("DRL-0001", "A"), ("SAW-0001", "B"),
                          ("TAP-0001", "C"), ("NUT-0001", "C")],
                         classes(tools_store(), TOOLS_SALES))


if __name__ == "__main__":
    unittest.main()
