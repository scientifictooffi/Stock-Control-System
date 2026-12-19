"""M9 get_movements - white-box: condition testing.

D1 C1 and C2: C1 = warehouse given, C2 = warehouse unknown.
D2 C3 and (C4 or C5): C3 = type given, C4 = not text, C5 = blank.
D5 C6 and C7 and C8: C6 = start given, C7 = end given, C8 = start > end.
D6, D7, D8 each "filter given and the movement differs".
D9 (C9 or C10) and C11: C9 = start given, C10 = end given,
C11 = movement date not valid.
D10 start given and day < start, D11 end given and day > end,
D12 nothing found.
Rows that cannot happen: C4 = F with C5 not checked is impossible
(C5 is only checked when C4 is F); C8 is only checked when C6 and C7.

Tools: unittest, coverage.py.
"""
import unittest
from bpt5.test.m9_fixtures import history, make_store
from stock_control.movements.history import get_movements


class TestGetMovementsConditionTesting(unittest.TestCase):

    def setUp(self):
        self.store = make_store()

    def refused(self, **filters):
        with self.assertRaises(ValueError):
            get_movements(self.store, **filters)

    # D1 conditions FF, tf tt, rejected
    def test_d1_ff_tf_tt(self):
        self.assertEqual(len(history(self.store)), 7)
        self.assertEqual(len(history(self.store, warehouse="MAIN")), 5)
        self.refused(warehouse="EAST")

    def test_d2_f(self):
        self.assertEqual(len(history(self.store, movement_type=None)), 7)

    def test_d2_t_t(self):
        self.refused(movement_type=7)

    def test_d2_t_ft(self):
        self.refused(movement_type="   ")

    # D2 conditions T, ff
    def test_d2_t_ff(self):
        self.assertEqual(history(self.store, movement_type="adjust"),
                         ["MV0005"])

    # D5 rows, rejected
    def test_d5_rows(self):
        self.assertEqual(len(history(self.store, start_date="2026-12-01")),
                         6)
        self.assertEqual(len(history(self.store, end_date="2026-12-31")), 6)
        self.assertEqual(len(history(self.store, start_date="2026-12-01",
                                     end_date="2026-12-31")), 6)
        self.refused(start_date="2026-12-31", end_date="2026-12-01")

    # D6 D7 D8 given and differs
    def test_d6_d7_d8_given_and_differs(self):
        self.assertEqual(history(self.store, sku="SAW-0001"),
                         ["MV0006", "MV0003"])
        self.assertEqual(len(history(self.store, warehouse="NORTH")), 2)
        self.assertEqual(len(history(self.store,
                                     movement_type="transfer out")), 1)

    # D9 rows
    def test_d9_rows(self):
        self.assertIn("MV0007", history(self.store))
        self.assertNotIn("MV0007", history(self.store,
                                           start_date="2000-01-01"))
        self.assertNotIn("MV0007", history(self.store,
                                           end_date="2100-01-01"))

    def test_d10_d11_both_sides(self):
        self.assertEqual(history(self.store, start_date="2026-12-10"),
                         ["MV0006"])
        self.assertEqual(history(self.store, end_date="2026-12-01"),
                         ["MV0001"])

    # D12 is true and false
    def test_d12_true_and_false(self):
        with self.assertRaises(LookupError):
            get_movements(self.store, sku="NOPE")
        self.assertTrue(history(self.store, sku="DRL-0001"))


if __name__ == "__main__":
    unittest.main()
