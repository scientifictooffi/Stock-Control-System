# M2 issue_stock: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs: SKU, QTY, WH, DATE, PARTIAL; store state: PRODUCTS,
WAREHOUSES, RESERVATIONS, BATCHES.
  STOCK   = stock of SKU in WH          TOTAL   = all stock of SKU
  HELD    = active holds on SKU that end after DATE            (M7)
  EXPIRED = SKU's batches in WH with use-by before DATE        (M6)
  BATCHED = SKU's batches in WH that are not expired
  AVAIL   = max(0, min(STOCK - EXPIRED, TOTAL - HELD))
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
                        `-F-> hold loop (D5) gives HELD,
                              batch loop (D6, D7) gives EXPIRED and BATCHED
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
  D6: batch is not for SKU, not in WH or empty -> skipped
  D7: batch has a use-by date before DATE -> EXPIRED += quantity,
      otherwise it joins BATCHED (sorted by use-by date)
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
        expired stock (M6):  STOCK=15, EXPIRED=5   QTY=11
  L6: ... & QTY>AVAIL & PARTIAL & AVAIL==0         WH="NORTH"
        everything held:     HELD=10 -> AVAIL=0    QTY=1, PARTIAL
  L7: ... & QTY<=AVAIL & QTY<=BATCHED              QTY=5
  L8: ... & QTY<=AVAIL & QTY>BATCHED               QTY=10
  L9: ... & PARTIAL & AVAIL>0 & AVAIL<=BATCHED     SKU="TAP-0001", QTY=8
  L10: ... & PARTIAL & AVAIL>0 & AVAIL>BATCHED     QTY=12
        with an expired batch: STOCK=15, EXPIRED=5 QTY=15 -> returns 10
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
After iteration 11 no unexplored branch remains: 12 inputs.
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
The batch loop is tested with 0 (no batches, so the note says "no batch"),
1, 2, m, n-1, n and n+1 passes (n = 6 batches of 1 item and 7 items in
stock, so n+1 leaves one item with no batch). The hold loop is tested the
same way: 10 in stock, 4 asked for and holds of 1 item, so n = 6 holds
still leaves 4 free and n+1 = 7 holds is refused. The category partition
in `m2_issue_stock.tsl` has 10 categories. The error choices (unknown
product, quantity zero or not whole, unknown warehouse, date not valid)
give 5 frames, the single choices (one batch expired, hold leaves enough
free, hold leaves too little free, exactly the stock) give 4, and the other
choices give 2 batch choices x (1 + 3 shortage choices) = 8 frames, so 17
frames in total.

## Mutation testing

Lecture 10 and Lab 10. Mutation score = killed / (total - equivalent).
Both parts are in `bpt5/test/whitebox/mutation_testing/test_m2_issue_stock.py`.

```
Pynguin (Lab 10): --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0
    111 mutants created (110 checked), 3 killed, score 3 / 110 = 2.7%,
    branch coverage 4%. test_1 kills all 3, so it is kept.

Hand-made mutants (one change each, all other M2 tests run against it):
    ROR  relational operator   11 mutants   all killed
    UOI  unary operator         1 mutant    killed
    COR  conditional operator   3 mutants   all killed
    AOR  arithmetic operator    7 mutants   all killed
    SVR  value replacement      8 mutants   all killed
    ROR  relational operator    1 mutant    equivalent
         (remaining == 0 -> <= 0: remaining is never below 0)
    score = 30 / (31 - 1) = 100%
```

The Pynguin random tests from Lab 9 are in
`bpt5/test/blackbox/random_testing/pynguin/test_m2_issue_stock_pynguin.py`.
