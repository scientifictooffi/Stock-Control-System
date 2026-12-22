# M2 issue_stock: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs: SKU, QTY, WH, DATE, PARTIAL; store state: PRODUCTS,
WAREHOUSES, RESERVATIONS, BATCHES.
  STOCK   = stock of SKU in WH          TOTAL   = all stock of SKU
  HELD    = active holds on SKU that end after DATE            (M7)
  EXP_ALL = SKU's batches anywhere with use-by before DATE     (M6)
  EXP_WH  = the part of EXP_ALL that is in WH
  BATCHED = SKU's batches in WH that are not expired
  AVAIL   = max(0, min(STOCK - EXP_WH, TOTAL - HELD - EXP_ALL))
  ISSUE   = amount that will be issued
Symbolic execution tree (one branch per decision, left = True):

  D1: SKU not in PRODUCTS
   |-T-> leaf L1: raise KeyError
   `-F-> D2: QTY not int or QTY is bool or QTY <= 0
          |-T-> leaf L2: raise
          `-F-> D3: WH not in WAREHOUSES
                 |-T-> leaf L3: raise
                 `-F-> D4: DATE not valid
                        |-T-> leaf L4: raise
                        `-F-> hold loop (D5) gives HELD, batch loop
                              (D6, D7, D7a, D7b) gives EXP_ALL, EXP_WH
                              and BATCHED
                              D8: QTY > AVAIL
                               |-T-> D9: not PARTIAL
                               |      |-T-> leaf L5: raise
                               |      `-F-> D10: AVAIL == 0
                               |             |-T-> leaf L6: raise
                               |             `-F-> ISSUE = AVAIL
                               |                    D13: ISSUE > BATCHED
                               |                     |-T-> leaf L10: return AVAIL
                               |                     `-F-> leaf L9: return AVAIL
                               `-F-> ISSUE = QTY
                                      D13: ISSUE > BATCHED
                                       |-T-> leaf L8: return QTY
                                       `-F-> leaf L7: return QTY

Loops, unrolled per item:
  D5: hold is for SKU and active and ends after DATE -> HELD += quantity
  D6: batch is not for SKU or is empty -> skipped
  D7: batch has a use-by date before DATE -> EXP_ALL += quantity,
      D7a: batch is in WH -> EXP_WH += quantity
  otherwise D7b: batch is in WH -> it joins BATCHED (sorted by use-by date)
  D11: another batch left, D12: REMAINING == 0 (take min(batch, REMAINING))
D13 only decides whether stock outside batches is used.

Path conditions (PC) and one solution per leaf (store: PIP-0001 STOCK=10,
TOTAL=10, BATCHED=9; TAP-0001 STOCK=5, BATCHED=5; DATE=2026-11-11):
  L1: SKU not in PRODUCTS                          SKU="XYZ-9999"
  L2: SKU in PRODUCTS & QTY<=0                     QTY=0
  L3: ... & QTY>0 & WH not in WAREHOUSES           WH="EAST"
  L4: ... & WH in WAREHOUSES & !valid(DATE)        DATE="2026-11-31"
  L5: ... & valid(DATE) & QTY>AVAIL & !PARTIAL     QTY=11
        held stock (M7):     HELD=4  -> AVAIL=6    QTY=7
        expired stock (M6):  STOCK=15, EXP_WH=5    QTY=11
        expired elsewhere:   HELD=5, NORTH has 5 expired,
                             AVAIL = min(10, 15-5-5) = 5      QTY=6
        expired here, NORTH 20 good: STOCK=15, EXP_WH=5,
                             AVAIL = min(10, 30) = 10         QTY=11
  L6: ... & QTY>AVAIL & PARTIAL & AVAIL==0         WH="NORTH"
        everything held:     HELD=10 -> AVAIL=0    QTY=1, PARTIAL
  L7: ... & QTY<=AVAIL & QTY<=BATCHED              QTY=5
  L8: ... & QTY<=AVAIL & QTY>BATCHED               QTY=10
  L9: ... & PARTIAL & AVAIL>0 & AVAIL<=BATCHED     SKU="TAP-0001", QTY=8
  L10: ... & PARTIAL & AVAIL>0 & AVAIL>BATCHED     QTY=12
        with an expired batch: STOCK=15, EXP_WH=5  QTY=15 -> returns 10
```

## Concolic testing

```
Concolic = concrete + symbolic. Start from one concrete input, record the
path condition actually followed, negate the LAST decision, solve for a
new concrete input, repeat until every branch has been explored.

Iteration 0 (seed): SKU="PIP-0001", QTY=5, WH="MAIN", DATE=2026-11-11,
  PARTIAL=False, no holds, no expired batches
  observed PC: !D1 & !D2 & !D3 & !D4 & !D5 & !D7 & !D8 & !D13 -> success
Iteration 1: negate D13 -> QTY > BATCHED         => QTY=10
Iteration 2: negate D8 -> QTY > AVAIL            => QTY=11 (D9 true)
Iteration 3: negate D9 -> PARTIAL                => PARTIAL=True
Iteration 4: negate D13 -> AVAIL <= BATCHED      => SKU="TAP-0001", QTY=8
Iteration 5: negate D10 -> AVAIL == 0            => WH="NORTH"
Iteration 6: negate D3 -> WH not in WAREHOUSES   => WH="EAST"
Iteration 7: negate D2 -> QTY <= 0               => QTY=0
Iteration 8: negate D1 -> SKU not in PRODUCTS    => SKU="XYZ-9999"
Iteration 9: negate D5 -> an active hold counts  => hold of 10, QTY=5
             (HELD=10, AVAIL=0, so D8 true: refused)
Iteration 10: negate D7 -> a batch has expired   => expired batch of 4,
             QTY=5 (issued from the other batches, expired batch kept)
Iteration 11: negate D4 -> DATE not valid        => DATE="2026-13-01"
Iteration 12: negate D7a -> expired batch not in WH => hold of 5 and 5
             expired in NORTH, QTY=9, PARTIAL (only 5 issued)
After iteration 12 no unexplored branch remains: 13 inputs.
```

## Condition testing, loop testing and category partition

The quantity check is tested with 2.0 (T, -, -), True (F, T, -), 0
(F, F, T) and 1 (F, F, F). The shortage checks are tested as: not more
than the stock, more and part orders not allowed (refused), more with part
orders allowed and nothing in stock (refused), and more with part orders
allowed (only the stock is issued). The batch filter `same product and same
warehouse and quantity above 0` is tested with a batch of another product,
another warehouse and an empty batch, and the empty batch does not appear in
the movement note. The hold check `same product and active and ends after
the date` is tested with another product (F, -, -), a hold that is not
active (T, F, -), a hold that ended today (T, T, F) and a hold that ends
tomorrow (T, T, T, so the stock is held). The expiry check `has a use-by
date and use-by before the date` is tested with no use-by date (F, -), a
later use-by date (T, F) and yesterday (T, T, so the batch is not sold).
The batch skip check `other product or empty` is tested with another
product (T, -) and an empty batch (F, T). An expired batch in this
warehouse and one in NORTH test both sides of D7a, and a good batch in
NORTH tests the False side of D7b.
The batch loop is tested with 0 (no batches, so the note says "no batch"),
1, 2, m, n-1, n and n+1 passes (n = 6 batches of 1 item and 7 items in
stock, so n+1 leaves one item with no batch). The hold loop is tested the
same way: 10 in stock, 4 asked for and holds of 1 item, so n = 6 holds
still leaves 4 free and n+1 = 7 holds is refused. The category partition
in `m2_issue_stock.tsl` has 11 categories. The error choices (unknown
product, quantity zero or not whole, unknown warehouse, date not valid)
give 5 frames, the single choices (one batch expired, hold leaves enough
free, hold leaves too little free, exactly the stock, expired stock in
another warehouse) give 5, and the other choices give 2 batch choices x
(1 + 3 shortage choices) = 8 frames, so 18 frames in total.

## Mutation testing

Lecture 10 and Lab 10. Mutation score = killed / (total - equivalent).
Both parts are in `bpt5/test/whitebox/mutation_testing/test_m2_issue_stock.py`.

```
Pynguin (Lab 10): --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0
    118 mutants created (117 checked), 3 killed, score 3 / 117 = 2.6%,
    branch coverage 4%. test_1 kills all 3, so it is kept.

Hand-made mutants (one change each, all other M2 tests run against it):
    ROR  relational operator   13 mutants   all killed
    UOI  unary operator         1 mutant    killed
    COR  conditional operator   3 mutants   all killed
    AOR  arithmetic operator    9 mutants   all killed
    SVR  value replacement      8 mutants   all killed
    ROR  relational operator    1 mutant    equivalent
         (remaining == 0 -> <= 0: remaining is never below 0)
    score = 34 / (35 - 1) = 100%
```

The Pynguin random tests from Lab 9 are in
`bpt5/test/blackbox/random_testing/pynguin/test_m2_issue_stock_pynguin.py`.

## Helper: _use_by_order

Private helper in `stock_control/movements/issuing.py`. M2, M3 and M4 use
it to take the oldest use-by date first.
Tests: `TestUseByOrderSymbolic` in
`bpt5/test/whitebox/symbolic_execution/test_m2_issue_stock.py` and
`TestUseByOrderConcolic` in
`bpt5/test/whitebox/concolic_testing/test_m2_issue_stock.py`.

```
Symbolic input: a batch with use-by date U and received date R.
Returns the sort key (U is None, U or "", R).

  D1: U is None
   |-T-> leaf L1: key (True, "", R)   batches with no use-by date go last
   `-F-> leaf L2: key (False, U, R)   earliest U first, then earliest R

PC and solutions:
  L1: U is None                            U=None, R="2026-10-01"
  L2: U given                              U="2026-11-20", R="2026-11-05"
Sorting three batches (U=None, U=2026-12-20, U=2026-11-20) gives
2026-11-20, 2026-12-20, None. Two batches with the same U are ordered by R.
```

```
Concolic: Iteration 0 (seed): U="2026-11-20"   -> (False, "2026-11-20", R)
Iteration 1: negate D1 -> U=None               -> (True, "", R)
```
