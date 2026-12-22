# M3 adjust_stock: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs: SKU, CHANGE, REASON, WH, APPROVER; store state: PRODUCTS,
WAREHOUSES, MANAGERS (active users with role "manager"), BATCHES,
STOCK = stock of SKU in WH, COST = cost price of SKU.
BIG = |CHANGE|*100 > 10*STOCK or |CHANGE|*COST > 500.
Symbolic execution tree (one branch per decision, left = True):

  D1: SKU not in PRODUCTS
   |-T-> leaf L1: raise KeyError
   `-F-> D2: REASON not in {damaged, lost, count error}
          |-T-> leaf L2: raise
          `-F-> D3: CHANGE not int or CHANGE is bool or CHANGE == 0
                 |-T-> leaf L3: raise
                 `-F-> D4: WH not in WAREHOUSES
                        |-T-> leaf L4: raise
                        `-F-> D5: STOCK + CHANGE < 0
                               |-T-> leaf L5: raise
                               `-F-> D6: BIG
                                      |-T-> D7: APPROVER not in MANAGERS
                                      |      |-T-> leaf L7: raise
                                      |      `-F-> D8: CHANGE < 0
                                      |             |-T-> leaf L8
                                      |             `-F-> leaf L10
                                      `-F-> D8: CHANGE < 0
                                             |-T-> leaf L6
                                             `-F-> leaf L9

  L6, L8: write-off loop, then return STOCK + CHANGE
  L9, L10: return STOCK + CHANGE, batches unchanged

Write-off loop over BATCHES in use-by order, unrolled per batch:
  D9: batch is for SKU, in WH and above 0   F -> batch skipped
  D10: REMAINING == 0                       T -> stop
       otherwise take min(batch, REMAINING) from the batch

Path conditions (PC) and one solution per leaf
(store: PIP-0001 STOCK=50, COST=6.0, batches B1=20 and B2=30 in MAIN;
kim is an active manager):
  L1: SKU not in PRODUCTS                            SKU="XYZ-9999"
  L2: SKU in PRODUCTS & REASON not allowed           REASON="stolen"
  L3: ... & REASON allowed & CHANGE==0               CHANGE=0
  L4: ... & CHANGE!=0 & WH not in WAREHOUSES         WH="EAST"
  L5: ... & WH in WAREHOUSES & STOCK+CHANGE<0        CHANGE=-51
  L6: ... & STOCK+CHANGE>=0 & !BIG & CHANGE<0        CHANGE=-2 (B1 -> 18)
  L7: ... & BIG & APPROVER not in MANAGERS           CHANGE=-20
  L8: ... & BIG & APPROVER in MANAGERS & CHANGE<0    CHANGE=-25,
                                                     APPROVER="kim"
                                                     (B1 -> 0, B2 -> 25)
  L9: ... & !BIG & CHANGE>0                          CHANGE=2
  L10: ... & BIG & APPROVER in MANAGERS & CHANGE>0   CHANGE=20,
                                                     APPROVER="kim"
```

## Concolic testing

```
Concolic = concrete + symbolic. Start from one concrete input, record the
path condition actually followed, negate the LAST decision, solve for a
new concrete input, repeat until every branch has been explored.

Iteration 0 (seed): SKU="PIP-0001", CHANGE=-2, REASON="damaged", WH="MAIN",
                    APPROVER=None, no batches
  observed PC: !D1 & !D2 & !D3 & !D4 & !D5 & !D6 & D8 -> success
Iteration 1: negate D6 -> BIG (2% -> 40%)        => CHANGE=-20 (D7 true)
Iteration 2: negate D7 -> APPROVER in MANAGERS   => APPROVER="kim"
Iteration 3: negate D5 -> STOCK + CHANGE < 0     => CHANGE=-60
Iteration 4: negate D4 -> WH not in WAREHOUSES   => WH="EAST"
Iteration 5: negate D3 -> CHANGE == 0            => CHANGE=0
Iteration 6: negate D2 -> REASON not allowed     => REASON="stolen"
Iteration 7: negate D1 -> SKU not in PRODUCTS    => SKU="XYZ-9999"
Iteration 8: negate D9 -> the stock has batches  => B1=20, B2=30,
             CHANGE=-25, APPROVER="kim" (B1 -> 0, B2 -> 25)
Iteration 9: negate D8 -> CHANGE > 0             => CHANGE=2, batches kept
After iteration 9 no unexplored branch remains: 10 inputs.
```

## Condition testing, loop testing and category partition

The change check is tested with -2.0 (T, -, -), False (F, T, -), 0
(F, F, T) and 1 (F, F, F). The size check `over 10% or over 500 pounds` is
tested with (T, -) 6 of 50, (F, T) 3 dear taps (750 pounds) and (F, F) 5 of
50. The approval check `no such user or not a manager or not active` is
tested with (T, -, -) nobody, (F, T, -) sam (staff), (F, F, T) lee
(inactive) and (F, F, F) kim (active manager). The write-off batch filter
`same product and same warehouse and quantity above 0` is tested with a
batch of another product (F, -, -), a batch in NORTH (T, F, -), an empty
batch (T, T, F) and a normal batch (T, T, T). The write-off loop is tested
with 0 (no batches), 1, 2, m, n-1, n and n+1 passes (n = 6 batches of 1 item
and 7 in stock, so n+1 writes off one item that has no batch). The loop
tests also grow the number of other products and the number of movements
already saved, each with 0, 1, 2, m, n-1, n and n+1 (n = 6). The category
partition in `m3_adjust_stock.tsl` has 8 categories. The error choices
(unknown product, other reason, change zero or not whole, unknown
warehouse, stock below 0) give 6 frames and the single choices (lost, count
error, positive change, write-off taken from batches) give 4. The other
choices give 1 small change + 2 big kinds x 4 approval choices = 9 frames,
so 19 frames in total.

## Mutation testing

Lecture 10 and Lab 10. Mutation score = killed / (total - equivalent).
Both parts are in `bpt5/test/whitebox/mutation_testing/test_m3_adjust_stock.py`.

```
Pynguin (Lab 10): --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0
    108 mutants created (107 checked), 17 killed, score 17 / 107 = 15.9%,
    branch coverage 5%. test_18 kills all 17, so it is kept.

Hand-made mutants (one change each, all other M3 tests run against it):
    ROR  relational operator   11 mutants   all killed
    UOI  unary operator         1 mutant    killed
    COR  conditional operator   3 mutants   all killed
    AOR  arithmetic operator    5 mutants   all killed
    SVR  value replacement      6 mutants   all killed
    ABS  abs() removal          1 mutant    killed
    ROR  relational operator    1 mutant    equivalent
         (batch quantity > 0 -> >= 0: an empty batch gives 0 either way)
    score = 27 / (28 - 1) = 100%
```

The Pynguin random tests from Lab 9 are in
`bpt5/test/blackbox/random_testing/pynguin/test_m3_adjust_stock_pynguin.py`.
