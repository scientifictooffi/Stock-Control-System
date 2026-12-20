# M2 issue_stock: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs: SKU, QTY, WH, PARTIAL; store state: PRODUCTS, WAREHOUSES,
AVAIL = stock of SKU in WH, BATCHED = total of SKU's batches in WH.
ISSUE = amount that will be issued.
Symbolic execution tree (one branch per decision, left = True):

  D1: SKU not in PRODUCTS
   |-T-> leaf L1: raise KeyError
   `-F-> D2: QTY not int or QTY is bool or QTY <= 0
          |-T-> leaf L2: raise
          `-F-> D3: WH not in WAREHOUSES
                 |-T-> leaf L3: raise
                 `-F-> D4: QTY > AVAIL
                        |-T-> D5: not PARTIAL
                        |      |-T-> leaf L4: raise
                        |      `-F-> D6: AVAIL == 0
                        |             |-T-> leaf L5: raise
                        |             `-F-> ISSUE = AVAIL
                        |                    D9: ISSUE > BATCHED
                        |                     |-T-> leaf L9: return AVAIL
                        |                     `-F-> leaf L8: return AVAIL
                        `-F-> ISSUE = QTY
                               D9: ISSUE > BATCHED
                                |-T-> leaf L7: return QTY
                                `-F-> leaf L6: return QTY

The batch loop (D7: another batch left, D8: REMAINING == 0) takes
min(batch, REMAINING) from each batch in use-by order. It is unrolled per
batch; its result only decides D9 (whether stock outside batches is used).

Path conditions (PC) and one solution per leaf
(store: PIP-0001 AVAIL=10, BATCHED=9; TAP-0001 AVAIL=5, BATCHED=5):
  L1: SKU not in PRODUCTS                            SKU="XYZ-9999"
  L2: SKU in PRODUCTS & QTY<=0                       QTY=0
  L3: ... & QTY>0 & WH not in WAREHOUSES             WH="EAST"
  L4: ... & WH in WAREHOUSES & QTY>AVAIL & !PARTIAL  QTY=11
  L5: ... & QTY>AVAIL & PARTIAL & AVAIL==0           WH="NORTH"
  L6: ... & QTY<=AVAIL & QTY<=BATCHED                QTY=5
  L7: ... & QTY<=AVAIL & QTY>BATCHED                 QTY=10
  L8: ... & PARTIAL & AVAIL>0 & AVAIL<=BATCHED       SKU="TAP-0001", QTY=8
  L9: ... & PARTIAL & AVAIL>0 & AVAIL>BATCHED        QTY=12
```

## Concolic testing

```
Concolic = concrete + symbolic. Start from one concrete input, record the
path condition actually followed, negate the LAST decision, solve for a
new concrete input, repeat until every branch has been explored.

Iteration 0 (seed): SKU="PIP-0001", QTY=5, WH="MAIN", PARTIAL=False
  observed PC: !D1 & !D2 & !D3 & !D4 & !D9 -> success (QTY<=BATCHED)
Iteration 1: negate D9 -> QTY > BATCHED          => QTY=10
Iteration 2: negate D4 -> QTY > AVAIL            => QTY=11 (D5 true)
Iteration 3: negate D5 -> PARTIAL                => PARTIAL=True
Iteration 4: negate D9 -> AVAIL <= BATCHED       => SKU="TAP-0001", QTY=8
Iteration 5: negate D6 -> AVAIL == 0             => WH="NORTH"
Iteration 6: negate D3 -> WH not in WAREHOUSES   => WH="EAST"
Iteration 7: negate D2 -> QTY <= 0               => QTY=0
Iteration 8: negate D1 -> SKU not in PRODUCTS    => SKU="XYZ-9999"
After iteration 8 no unexplored branch remains: 9 paths, 9 inputs.
```

## Condition testing, loop testing and category partition

The quantity check is tested with 2.0 (T, -, -), True (F, T, -), 0
(F, F, T) and 1 (F, F, F). The shortage checks are tested as: not more
than the stock, more and part orders not allowed (refused), more with part
orders allowed and nothing in stock (refused), and more with part orders
allowed (only the stock is issued). The batch filter `same product and same
warehouse and quantity above 0` is tested with a batch of another product,
another warehouse and an empty batch, and the empty batch does not appear in
the movement note. The batch loop is tested with 0 (no batches, so the note
says "no batch"), 1, 2, m, n-1, n and n+1 passes (n = 6 batches of 1 item
and 7 items in stock, so n+1 leaves one item with no batch). The category
partition in `m2_issue_stock.tsl` has 6 categories. The error choices
(unknown product, quantity zero or not whole, unknown warehouse) give 4
frames and the single choice (exactly the stock) gives 1. The other choices
give 2 batch choices x (1 + 3 shortage choices) = 8 frames, so 13 frames in
total.

## Mutation testing

Lecture 10 and Lab 10. Mutation score = killed / (total - equivalent).
Both parts are in `bpt5/test/whitebox/mutation_testing/test_m2_issue_stock.py`.

```
Pynguin (Lab 10): --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0
    74 mutants created, 3 killed, score 4.1%, branch coverage 6%
    test_1 kills all 3, so it is kept.

Hand-made mutants (one change each, all other M2 tests run against it):
    ROR  relational operator    7 mutants   all killed
    UOI  unary operator         1 mutant    killed
    COR  conditional operator   1 mutant    killed
    AOR  arithmetic operator    3 mutants   all killed
    SVR  value replacement      6 mutants   all killed
    ROR  relational operator    1 mutant    equivalent
         (remaining == 0 -> <= 0: remaining is never below 0)
    score = 18 / (19 - 1) = 100%
```

The Pynguin random tests from Lab 9 are in
`bpt5/test/blackbox/random_testing/pynguin/test_m2_issue_stock_pynguin.py`.
