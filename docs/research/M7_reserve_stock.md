# M7 reserve_stock: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs: ACTION, SKU, QTY, CUSTOMER, T (today), X (hold days), RID;
store state: PRODUCTS, RESERVATIONS, stock S of the product; for each
hold: its SKU, quantity H, status ST and end date E.

Symbolic execution tree (one branch per decision, left = True):

  D1: ACTION not create or cancel
   |-T-> leaf L1: raise ValueError
   `-F-> D2: T not a valid date
          |-T-> leaf L2: raise
          `-F-> D3: ACTION == cancel
                 |-T-> D4: RID not in RESERVATIONS
                 |      |-T-> leaf L3: raise KeyError
                 |      `-F-> D5: ST != active or E <= T
                 |             |-T-> leaf L4: raise
                 |             `-F-> leaf L5: status := cancelled
                 `-F-> D6: SKU not in PRODUCTS
                        |-T-> leaf L6: raise KeyError
                        `-F-> D7: QTY not a whole number above 0
                               |-T-> leaf L7: raise
                               `-F-> D8: CUSTOMER not text or blank
                                      |-T-> leaf L8: raise
                                      `-F-> D9: X not whole above 0
                                             |-T-> leaf L9: raise
                                             `-F-> (hold loop)
                                                   D12: QTY > S - held
                                                    |-T-> leaf L10
                                                    `-F-> leaf L11

Hold loop, unrolled per hold (gives held):
  D10: other SKU or ST != active   T -> hold skipped
  D11: E <= T                      T -> hold has ended, F -> held += H
  L10: raise ValueError (not enough free stock)
  L11: ended holds := expired, new hold ends T + X

Path conditions and one solution per leaf (T = 2026-12-10, chair with
S = 10):
  L1:  ACTION not create or cancel                 ACTION=None
  L2:  ACTION ok & T not a date                    T=None
  L3:  cancel & RID not in RESERVATIONS            no holds, RID=RS0001
  L4:  cancel & RID found & E <= T                 hold ending 2026-12-10
  L5:  cancel & ST = active & E > T                hold ending 2026-12-11
  L6:  create & SKU not in PRODUCTS                SKU="NOPE"
  L7:  create & SKU ok & QTY <= 0                  QTY=-1
  L8:  ... & CUSTOMER blank                        CUSTOMER=""
  L9:  ... & X is bool                             X=True
  L10: ... & QTY > S - held                        live hold of 9, QTY=2
  L11: ... & QTY <= S - held                       ended hold of 9, QTY=10
```

## Concolic testing

```
Iteration 0 (seed): create, chair, QTY=2, one live hold of 3 ending 2026-12-12
    observed PC: !D1 & !D2 & !D3 & !D6 & !D7 & !D8 & !D9 & !D10 & !D11 & !D12
    -> RS0002 created
Iteration 1: negate D12 -> QTY=8                   -> ValueError
Iteration 2: negate D11 -> hold ends 2026-12-09    -> hold marked expired
Iteration 3: negate D10 -> hold is cancelled       -> skipped, QTY=10 fits
Iteration 4: negate loop entry -> no holds         -> RS0001 created
Iteration 5: negate D9 -> X=0                      -> ValueError
Iteration 6: negate D8 -> CUSTOMER="  "            -> ValueError
Iteration 7: negate D7 -> QTY=0                    -> ValueError
Iteration 8: negate D6 -> SKU="NOPE"               -> KeyError
Iteration 9: negate D3 -> ACTION=cancel, RS0001    -> cancelled
Iteration 10: negate D5 -> hold already cancelled  -> ValueError
Iteration 11: negate D4 -> RID="RS0009"            -> KeyError
Iteration 12: negate D2 -> T="Thursday"            -> ValueError
Iteration 13: negate D1 -> ACTION="delete"         -> ValueError
All 12 decisions have been taken both ways.
```

## Condition testing, loop testing and category partition

The cancel condition is `ST != active or E <= T`, so the truth table has
(F, F) cancelled and (T, T), (T, F), (F, T) refused. The skip condition
`other SKU or ST != active` is tested in all four rows, and only (F, F)
counts the hold. The quantity check (not an int, a bool, or not above 0)
has (F, F, F) accepted with 3 and 0, True, False, 3.0 and -3.0 rejected;
(T, T, -) cannot happen because a bool is always an int. The customer
check is tested with a list, a tab and a name, and the comparisons
`E <= T` and `QTY > S - held` are tested on both sides of their boundary.
The function has two loops: the first goes over every hold and the
second marks the ended holds it found, so they are concatenated but not
independent. Each is tested with 0, 1, 2, m, n-1, n and n+1 passes
(n = 6). The category partition in `m7_reserve_stock.tsl` has 9
categories. The error choices (unknown action, invalid today, unknown
product, quantity zero or negative, quantity not whole, blank customer,
hold days zero or negative, free less than requested, unknown id, already
cancelled, already ended) give 11 frames and the single choice (free
equal to requested) gives 1. The other choices give 1 x 3 other-hold
choices for create + 1 for cancel = 4 frames, so 16 frames in total.

## Mutation testing

Lecture 10 and Lab 10. Mutation score = killed / (total - equivalent).
Both parts are in `bpt5/test/whitebox/mutation_testing/test_m7_reserve_stock.py`.

```
Pynguin (Lab 10): --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0
    88 mutants created, 1 killed, score 1.1%, branch coverage 8%
    The random inputs never pass the first input check, so Pynguin's own
    tests cannot reach the free-stock logic. The 9 tests that killed the
    mutant are kept in TestReserveStockPynguinMutation.

Hand-made mutants in TestReserveStockMutants (one change each, all other
M7 tests run against it):
    ROR  relational operator    9 mutants   all killed
    COR  conditional operator   6 mutants   all killed
    SVR  value replacement      5 mutants   all killed
    AOR  arithmetic operator    3 mutants   all killed
    UOI  unary operator         1 mutant    killed
    ABS  abs() insertion        1 mutant    equivalent (quantity is already > 0)
    score = 24 / (25 - 1) = 100%
```

The Pynguin random tests from Lab 9 are in
`bpt5/test/blackbox/random_testing/pynguin/test_m7_reserve_stock_pynguin.py`.
