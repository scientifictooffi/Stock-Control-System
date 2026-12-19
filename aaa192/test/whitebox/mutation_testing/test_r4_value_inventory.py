"""R4 value_inventory - white-box: mutation testing.

Pynguin: --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 on valuation.py.

Tools: Pynguin, unittest, coverage.py.
"""

import unittest

import stock_control.reporting.valuation as valuation_
from aaa192.test.r4_fixtures import make_store
from stock_control.models import Batch
from stock_control.reporting.valuation import value_inventory

# 10 at 4.00 (older) and 10 at 6.00 (newer), 15 in stock, product cost 5
TWO = [(10, "2026-11-01", 4.0, 10), (10, "2026-11-10", 6.0, 10)]


def total(store, method="average"):
    return value_inventory(store, method)["total"]


class TestValueInventoryMutationTesting(unittest.TestCase):

    # Mutation: other method, expected ValueError
    def test_other_method(self):
        with self.assertRaises(ValueError):
            value_inventory(make_store(1), "lifo")

    # whole result checked; method defaults to average
    def test_whole_result(self):
        self.assertEqual(
            {
                "method": "average",
                "lines": [
                    {
                        "sku": "TLS-0001",
                        "name": "Hammer",
                        "quantity": 1,
                        "value": 5.0,
                    }
                ],
                "total": 5.0,
            },
            value_inventory(make_store(1)),
        )

    # zero stock is 0 even when there are batches
    def test_zero_stock(self):
        self.assertEqual(0, total(make_store(0, 5.0, TWO), "fifo"))

    # fifo keeps the newest stock: 10 x 6 + 5 x 4 = 80
    def test_fifo_newest_first(self):
        self.assertEqual(80, total(make_store(15, 5.0, TWO), "fifo"))

    # average: 15 x (40 + 60) / 20 = 75
    def test_average(self):
        self.assertEqual(75, total(make_store(15, 5.0, TWO)))

    # stock above the batches uses the product cost: 10 x 6 + 5 x 5 = 85
    def test_fifo_more_than_batches(self):
        store = make_store(15, 5.0, [(10, "2026-11-01", 6.0, 10)])
        self.assertEqual(85, total(store, "fifo"))

    # batch with no cost uses the product cost
    def test_batch_without_cost(self):
        store = make_store(10, 5.0, [(10, "2026-11-01", None, 10)])
        self.assertEqual((50, 50), (total(store, "fifo"), total(store)))

    # received_quantity missing: the batch quantity is used instead
    # (10 x 8 + 20 x 4) / 30 x 10 = 53.33
    def test_received_missing(self):
        store = make_store(
            10,
            5.0,
            [(10, "2026-11-01", 8.0, None), (10, "2026-11-10", 4.0, 20)],
        )
        self.assertEqual(53.33, total(store))

    # one unit received: average 2 x 9 = 18, fifo 9 + 5 = 14
    def test_one_unit_batch(self):
        store = make_store(2, 5.0, [(1, "2026-11-01", 9.0, 1)])
        self.assertEqual((18, 14), (total(store), total(store, "fifo")))

    # a batch of another product is not counted
    def test_other_product_batch(self):
        store = make_store(10, 5.0)
        store.batches.append(
            Batch(
                "B0009",
                "TLS-0002",
                "WH1",
                4,
                "2026-11-01",
                cost=9.0,
                received_quantity=4,
            )
        )
        self.assertEqual((50, 50), (total(store), total(store, "fifo")))

    # each line is rounded to 2 places
    def test_rounding(self):
        result = value_inventory(make_store(1, 0.333))
        self.assertEqual(
            (0.33, 0.33), (result["lines"][0]["value"], result["total"])
        )


class TestValueInventoryPynguin(unittest.TestCase):

    # Pynguin test_0
    def test_pynguin_0(self):
        def var_0(*args, **kwargs):
            return -14

        self.assertEqual(valuation_.METHODS, ("fifo", "average"))
        with self.assertRaises(ValueError):
            valuation_.value_inventory(store=set(), method=var_0)

    # Pynguin test_1
    def test_pynguin_1(self):
        with self.assertRaises(ValueError):
            valuation_.value_inventory(store=4492, method='1b}P{\\=0;"Gv~F{8o')

    # Pynguin test_2
    def test_pynguin_2(self):
        with self.assertRaises(AttributeError):
            valuation_.value_inventory(store=set())

    # Pynguin test_3
    def test_pynguin_3(self):
        with self.assertRaises(AttributeError):
            valuation_.value_inventory(store=())

    # Pynguin test_4
    def test_pynguin_4(self):
        with self.assertRaises(AttributeError):
            valuation_.value_inventory(store='z%ur].R-zV"[?`Ja')

    # Pynguin test_7
    def test_pynguin_7(self):
        var_0 = hash
        self.assertEqual(valuation_.METHODS, ("fifo", "average"))
        with self.assertRaises(ValueError):
            valuation_.value_inventory(store=var_0, method=0.9)


if __name__ == "__main__":
    unittest.main()
