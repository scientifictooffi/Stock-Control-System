"""R5 abc_classify - white-box: loop testing (0, 1 and many)."""
import unittest

from aaa192.test.r5_fixtures import (TOOLS_SALES, classes, make_store,
                                     tools_store)


class TestAbcClassifyLoopTesting(unittest.TestCase):

    def test_no_products(self):
        self.assertEqual([], classes(make_store(), TOOLS_SALES))

    def test_one_product(self):
        self.assertEqual([("SAW-0001", "A")],
                         classes(make_store([("SAW-0001", 10.0)]),
                                 TOOLS_SALES))

    def test_many_products(self):
        self.assertEqual(4, len(classes(tools_store(), TOOLS_SALES)))


if __name__ == "__main__":
    unittest.main()
