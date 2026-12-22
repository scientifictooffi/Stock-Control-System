# M1 receive_stock: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs: SKU, QTY, WH, DATE, USEBY; store state: PRODUCTS, WAREHOUSES,
C = cost price of SKU.
Symbolic execution tree (one branch per decision, left = True):

  D1: SKU not in PRODUCTS
   |-T-> leaf L1: raise KeyError
   `-F-> D2: status(SKU) != "active"
          |-T-> leaf L2: raise
          `-F-> D3: QTY not int or QTY is bool or QTY <= 0
                 |-T-> leaf L3: raise
                 `-F-> D4: WH not in WAREHOUSES
                        |-T-> leaf L4: raise
                        `-F-> D5: not valid(DATE)
                               |-T-> leaf L5: raise
                               `-F-> D6: USEBY is None
                                      |-T-> leaf L6: return total
                                      `-F-> D7: not valid(USEBY)
                                             |-T-> leaf L7: raise
                                             `-F-> D8: USEBY < DATE
                                                    |-T-> leaf L8: raise
                                                    `-F-> leaf L9: return total

Path conditions (PC) and one solution per leaf:
  L1: SKU not in PRODUCTS                            SKU="TAP-0001"
  L2: SKU in PRODUCTS & status!="active"             SKU="OLD-0001"
  L3: ... & status=="active" & QTY<=0                QTY=0
  L4: ... & QTY>0 & WH not in WAREHOUSES             WH="EAST"
  L5: ... & WH in WAREHOUSES & !valid(DATE)          DATE="2026-02-30"
  L6: ... & valid(DATE) & USEBY==None                USEBY=None
  L7: ... & USEBY!=None & !valid(USEBY)              USEBY="2026-13-01"
  L8: ... & valid(USEBY) & USEBY<DATE                USEBY="2026-11-06"
  L9: ... & USEBY>=DATE                              USEBY="2026-11-07"

On both success leaves (L6 and L9) the new batch keeps C, the product's
cost on DATE, and R = QTY as its received quantity, so R4 can value each
delivery at its own cost (FIFO and average then differ when the cost
changes between deliveries).
```

## Concolic testing

```
Concolic = concrete + symbolic. Start from one concrete input, record the
path condition actually followed, negate the LAST decision, solve for a
new concrete input, repeat until every branch has been explored.

Iteration 0 (seed): SKU="PIP-0001", QTY=5, WH="MAIN", DATE="2026-11-07",
                    USEBY="2026-12-01" (all rules hold)
  observed PC: !D1 & !D2 & !D3 & !D4 & !D5 & !D6 & !D7 & !D8 -> success
Iteration 1: negate D8 -> USEBY < DATE           => USEBY="2026-11-06"
Iteration 2: negate D7 -> !valid(USEBY)          => USEBY="2026-13-01"
Iteration 3: negate D6 -> USEBY is None          => USEBY=None
Iteration 4: negate D5 -> !valid(DATE)           => DATE="2026-02-30"
Iteration 5: negate D4 -> WH not in WAREHOUSES   => WH="EAST"
Iteration 6: negate D3 -> QTY <= 0               => QTY=0
Iteration 7: negate D2 -> status != "active"     => SKU="OLD-0001"
Iteration 8: negate D1 -> SKU not in PRODUCTS    => SKU="TAP-0001"
After iteration 8 no unexplored branch remains: 9 paths, 9 inputs.
```

## Condition testing, loop testing and category partition

The quantity check `not an int or a bool or not above 0` is tested with
1.0 (T, -, -), True (F, T, -), 0 and -3 (F, F, T) and 1 (F, F, F); (T, T)
cannot happen because a bool is always an int. The date check in
`_parse_date` is tested with 2026-02-30 (not a date), 20261107 (a date, but
not written as YYYY-MM-DD) and a valid date, and None is refused too. The
use-by check is tested with no use-by date, a date before the delivery and
the same day as the delivery (accepted). receive_stock has no loop of its
own, so like P6, P7 and P9 the loop tests grow what can grow: the number of
batches and movements already saved (the new ids come after them), each
with 0, 1, 2, m, n-1, n and n+1 (n = 6). The category partition in
`m1_receive_stock.tsl` has 5 categories. The error choices (unknown or not
active product, quantity zero or not whole, unknown warehouse, invalid
delivery date, use-by before the delivery or invalid) give 8 frames and the
single choices (warehouse with no stock yet, use-by on the delivery day, no
use-by date) give 3. The other choices give 2 quantity choices x 1 = 2
frames, so 13 frames in total.

## Mutation testing

Lecture 10 and Lab 10. Mutation score = killed / (total - equivalent).
Both parts are in `bpt5/test/whitebox/mutation_testing/test_m1_receive_stock.py`.

```
Pynguin (Lab 10): --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0
    52 mutants created, 3 killed, score 6.0%, branch coverage 9%
    test_1 kills all 3, so it is kept.

Hand-made mutants (one change each, all other M1 tests run against it):
    ROR  relational operator    7 mutants   all killed
    COR  conditional operator   2 mutants   all killed
    UOI  unary operator         1 mutant    killed
    AOR  arithmetic operator    2 mutants   all killed
    SVR  value replacement      8 mutants   all killed
    score = 20 / (20 - 0) = 100%
```

The Pynguin random tests from Lab 9 are in
`bpt5/test/blackbox/random_testing/pynguin/test_m1_receive_stock_pynguin.py`.

## Helper: _parse_date

Private helper in `stock_control/movements/receiving.py`. Every M function
that reads a date (M1, M2, M5, M6, M7, M8, M9) uses it.
Tests: `TestParseDateSymbolic` in
`bpt5/test/whitebox/symbolic_execution/test_m1_receive_stock.py` and
`TestParseDateConcolic` in
`bpt5/test/whitebox/concolic_testing/test_m1_receive_stock.py`.

```
Symbolic input: V (value). P = date.fromisoformat(V).
Symbolic execution tree (one branch per decision, left = True):

  D1: fromisoformat(V) raises TypeError or ValueError
   |-T-> P := None
   |     D2: P is None or P.isoformat() != V
   |      `-T-> leaf L1: raise ValueError
   `-F-> D2: P is None or P.isoformat() != V
          |-T-> leaf L2: raise ValueError (not written as YYYY-MM-DD)
          `-F-> leaf L3: return P

Path conditions (PC) and one solution per leaf:
  L1: V is not text                        V=None   (TypeError)
      V is text but not a real date        V="2026-02-30" (ValueError)
  L2: V is a date but not YYYY-MM-DD       V="20261107"
      (Python 3.11+ parses it; 3.9 and 3.10 raise, so it ends in L1)
  L3: V is a real date in YYYY-MM-DD       V="2026-11-07"
```

```
Concolic: Iteration 0 (seed): V="2026-11-07"
    observed PC: !D1 & !D2 -> returns 7 Nov 2026
Iteration 1: negate D2 -> P.isoformat() != V      => V="20261107"
Iteration 2: negate D1 -> fromisoformat raises    => V="2026-02-30"
Iteration 3: negate D1 with another type          => V=None
All decisions have been taken both ways.
```
