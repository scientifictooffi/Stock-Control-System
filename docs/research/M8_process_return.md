# M8 process_return: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs: SKU, Q (quantity returned), B (quantity bought), SD (sale
date), RD (return date), C (condition), W (warehouse); store state:
PRODUCTS, WAREHOUSES, stock S of the product in W; D = RD - SD in days.

Symbolic execution tree (one branch per decision, left = True). Every
False branch goes down to the next decision:

  D1: SKU not in PRODUCTS                -T-> leaf L1: raise KeyError
   |F
  D2: W not in WAREHOUSES                -T-> leaf L2: raise
   |F
  D3: Q not a whole number above 0       -T-> leaf L3: raise
   |F
  D4: B not a whole number above 0       -T-> leaf L4: raise
   |F
  D5: Q > B                              -T-> leaf L5: raise
   |F
  D6: C not text or not good / damaged   -T-> leaf L6: raise
   |F
  D7: SD not a valid date                -T-> leaf L7: raise
   |F
  D8: RD not a valid date                -T-> leaf L8: raise
   |F
  D9: D < 0                              -T-> leaf L9: raise
   |F
  D10: D > 30                            -T-> leaf L10: raise
   |F
  D11: C == good
   |-T-> leaf L11: S := S + Q, "IN" movement
   `-F-> leaf L12: S unchanged, "return damaged" movement

Path conditions and one solution per leaf (RD = 2026-12-13, drill with
S = 10 in MAIN, Q = 1, B = 2):
  L1:  SKU not in PRODUCTS                         SKU="NOPE"
  L2:  SKU ok & W not in WAREHOUSES                W="NORTH"
  L3:  ... & Q <= 0                                Q=0
  L4:  ... & B <= 0                                B=-1
  L5:  ... & Q > B                                 Q=3
  L6:  ... & C not good / damaged                  C="new"
  L7:  ... & SD not a date                         SD=None
  L8:  ... & RD not a date                         RD="2026-13-01"
  L9:  ... & D < 0                                 SD=2026-12-14
  L10: ... & D > 30                                SD=2026-11-12
  L11: ... & 0 <= D <= 30 & C = good               SD=2026-11-13 (D=30)
  L12: ... & 0 <= D <= 30 & C = damaged            C="damaged"
No loops, so the tree is finite: 12 leaves = 12 paths.
```

## Concolic testing

```
Iteration 0 (seed): SKU=DRL-0001, Q=1, B=2, SD=2026-12-01, RD=2026-12-13,
                    C=good, W=MAIN
    observed PC: !D1 & ... & !D10 & D11 -> "IN", stock 10 -> 11
Iteration 1:  negate D11 -> C=damaged              -> "return damaged"
Iteration 2:  negate D10 -> SD=2026-11-01          -> ValueError
Iteration 3:  negate D9  -> SD=2026-12-20          -> ValueError
Iteration 4:  negate D8  -> RD="tomorrow"          -> ValueError
Iteration 5:  negate D7  -> SD="yesterday"         -> ValueError
Iteration 6:  negate D6  -> C="scratched"          -> ValueError
Iteration 7:  negate D5  -> Q=3                    -> ValueError
Iteration 8:  negate D4  -> B=0                    -> ValueError
Iteration 9:  negate D3  -> Q=0                    -> ValueError
Iteration 10: negate D2  -> W="EAST"               -> ValueError
Iteration 11: negate D1  -> SKU="NOPE"             -> KeyError
All 11 decisions have been taken both ways.
```

## Condition testing, loop testing and category partition

The quantity check (not an int, a bool, or not above 0) is used for both
Q and B. Its truth table has (F, F, F) accepted with 2 and 0, True, False,
1.0 and -1.0 rejected; (T, T, -) cannot happen because a bool is always an
int. The condition check `C not text or C not in (good, damaged)` is
tested with a list (T, -), "faulty" (F, T) and "DAMAGED" (F, F). The
comparisons `Q > B`, `D < 0` and `D > 30` are tested on both sides of
their boundary (30 days accepted, 31 refused, the day before the sale
refused). A good return is saved as an "IN" movement so the turnover
report (R6) counts it as stock coming in. A damaged return does not change
stock. process_return has no loop of its own, so like P6, P7 and P9 the loop tests grow what can grow: the number of other products in the store and the number of movements already saved, each with 0, 1, 2, m, n-1, n and n+1 (n = 6). The
category partition in `m8_process_return.tsl` has 9 categories. The error
choices (unknown product, unknown warehouse, quantity zero or negative,
quantity not whole, bought zero or negative, more than bought, unknown
condition, invalid date, more than 30 days, before the sale) give 10
frames and the single choices (equal to bought, exactly 30 days) give 2.
The other choices give (good: 2 stock record choices + damaged: 1) x 2
day choices = 6 frames, so 18 frames in total.

## Mutation testing

Lecture 10 and Lab 10. Mutation score = killed / (total - equivalent).
Both parts are in `bpt5/test/whitebox/mutation_testing/test_m8_process_return.py`.

```
Pynguin (Lab 10): --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0
    77 mutants created, 11 killed, score 14.3%, branch coverage 8%
    test_1 checks RETURN_DAYS and CONDITIONS and kills all 11, so it is the
    one kept in TestProcessReturnPynguinMutation.

Hand-made mutants in TestProcessReturnMutants (one change each, all other
M8 tests run against it):
    ROR  relational operator    8 mutants   all killed
    SVR  value replacement      9 mutants   all killed
    COR  conditional operator   4 mutants   all killed
    AOR  arithmetic operator    3 mutants   all killed
    UOI  unary operator         1 mutant    killed
    ABS  abs() insertion        1 mutant    equivalent (Q is already > 0)
    score = 25 / (26 - 1) = 100%
```

The Pynguin random tests from Lab 9 are in
`bpt5/test/blackbox/random_testing/pynguin/test_m8_process_return_pynguin.py`.

## Helper: _whole_above_zero

Private helper in `stock_control/movements/returns.py`. It checks the
quantity returned and the quantity bought. It is the same as the M7 copy, so
the tree is the same.
Tests: `TestWholeAboveZeroSymbolic` in
`bpt5/test/whitebox/symbolic_execution/test_m8_process_return.py` and
`TestWholeAboveZeroConcolic` in
`bpt5/test/whitebox/concolic_testing/test_m8_process_return.py`.

```
Symbolic input: V.

  D1: V is not an int
   |-T-> leaf L1: False
   `-F-> D2: V is a bool
          |-T-> leaf L2: False
          `-F-> D3: V > 0
                 |-T-> leaf L3: True
                 `-F-> leaf L4: False

PC and solutions:
  L1: V not int                            V=2.5
  L2: V int & V is bool                    V=True
  L3: V int & not bool & V > 0             V=1
  L4: V int & not bool & V <= 0            V=0
```

```
Concolic: Iteration 0 (seed): V=3                  -> True
Iteration 1: negate D3 -> V <= 0                   => V=0  -> False
Iteration 2: negate D2 -> V is a bool              => V=True -> False
Iteration 3: negate D1 -> V not int                => V="3" -> False
```
