# M4 transfer_stock: symbolic execution, concolic and condition testing

## Symbolic execution

```
Symbolic inputs: ACTION, SKU, QTY, FROM, TO, TID; store state: PRODUCTS,
WAREHOUSES, TRANSFERS, BATCHES, STOCK = stock of SKU in FROM,
ST = status of transfer TID, Q = quantity of transfer TID.
ALLOWED(dispatch) = {pending}, ALLOWED(receive) = {in transit},
ALLOWED(cancel) = {pending, in transit}.
Symbolic execution tree (one branch per decision, left = True):

  D1: ACTION == create
   |-T-> D2: SKU not in PRODUCTS
   |      |-T-> leaf L1: raise KeyError
   |      `-F-> D3: QTY not int or QTY is bool or QTY <= 0
   |             |-T-> leaf L2: raise
   |             `-F-> D4: FROM == TO
   |                    |-T-> leaf L3: raise
   |                    `-F-> D5: FROM not in WAREHOUSES or TO not in WAREHOUSES
   |                           |-T-> leaf L4: raise
   |                           `-F-> D6: QTY > STOCK
   |                                  |-T-> leaf L5: raise
   |                                  `-F-> STOCK := STOCK - QTY,
   |                                        new transfer "pending",
   |                                        batch loop (D12, D13)
   |                                        -> leaf L6: batches under TID
   `-F-> D7: ACTION not in {dispatch, receive, cancel}
          |-T-> leaf L7: raise
          `-F-> D8: TID not in TRANSFERS
                 |-T-> leaf L8: raise KeyError
                 `-F-> D9: ST not in ALLOWED(ACTION)
                        |-T-> leaf L9: raise
                        `-F-> D10: ACTION == dispatch
                               |-T-> leaf L10: ST := in transit
                               `-F-> D11: ACTION == receive
                                      |-T-> leaf L11: ST := received,
                                      |     batches under TID -> TO (D14),
                                      |     stock in TO += Q
                                      `-F-> leaf L12: ST := cancelled,
                                            batches under TID -> FROM (D14),
                                            stock in FROM += Q

Batch loops, unrolled per batch:
  D12 (create): another batch of SKU in FROM with quantity above 0,
       in use-by order
  D13 (create): REMAINING == 0 -> stop, otherwise move
       min(batch, REMAINING) into a new batch kept under TID
  D15 (create): the batch's received quantity R is None
       T -> the new batch has no R either
       F -> the new batch gets R = 0, because a moved batch is not a new
            delivery (R4's average value uses R)
  D14 (receive or cancel): batch is under TID -> it moves to TO or FROM

Path conditions (PC) and one solution per leaf
(store: PIP-0001 with STOCK(MAIN)=20; TR0001 = 5 units MAIN -> NORTH):
  L1:  ACTION=create & SKU not in PRODUCTS             SKU="XYZ-9999"
  L2:  ... & SKU in PRODUCTS & QTY<=0                  QTY=0
  L3:  ... & QTY>0 & FROM==TO                          FROM=TO="MAIN"
  L4:  ... & FROM!=TO & TO not in WAREHOUSES           TO="EAST"
  L5:  ... & both exist & QTY>STOCK                    QTY=21
  L6:  ... & QTY<=STOCK                                QTY=5
       with batches B1=20, B2=30 in MAIN:
         no batches (D12 false at once)                 batches=[]
         stops after B1 (D13 true)                      QTY=5, B1 -> 15
         uses every batch                               only B1, QTY=30,
                                                        20 under TID
       with deliveries B1=10 (R=10), B2=10 (R=10):
         D15 false                                      QTY=15, the moved
                                                        parts get R=0
  L7:  ACTION!=create & ACTION not allowed             ACTION="return"
  L8:  ACTION allowed & TID not in TRANSFERS           TID="TR0001", none saved
  L9:  ... & TID in TRANSFERS & ST not in ALLOWED      cancel, ST=received
  L10: ... & ST in ALLOWED & ACTION=dispatch           ST=pending
  L11: ... & ST in ALLOWED & ACTION=receive            ST=in transit
       (the batches under TID move to TO, other batches stay)
  L12: ... & ST in ALLOWED & ACTION=cancel             ST=in transit
       (the batches under TID go back to FROM)
With the batch loops unrolled this gives 17 paths (path_coverage tests).
```

## Concolic testing

```
Iteration 0 (seed): ACTION=create, SKU="PIP-0001", QTY=5, FROM="MAIN",
                    TO="NORTH"
  observed PC: D1 & !D2 & !D3 & !D4 & !D5 & !D6 -> pending transfer
Iteration 1:  negate D6  -> QTY > STOCK            => QTY=25
Iteration 2:  negate D5  -> TO not in WAREHOUSES   => TO="EAST"
Iteration 3:  negate D4  -> FROM == TO             => TO="MAIN"
Iteration 4:  negate D3  -> QTY <= 0               => QTY=0
Iteration 5:  negate D2  -> SKU not in PRODUCTS    => SKU="XYZ-9999"
Iteration 6:  negate D1  -> ACTION != create       => ACTION=dispatch, TID=None
              observed PC: !D1 & !D7 & D8 -> KeyError
Iteration 7:  negate D8  -> TID in TRANSFERS       => TR0001 pending
              observed PC: ... & !D9 & D10 -> in transit
Iteration 8:  negate D10 -> ACTION != dispatch     => ACTION=cancel (L12)
Iteration 9:  negate D11 -> ACTION == receive      => ST=in transit (L11)
Iteration 10: negate D9  -> ST not in ALLOWED      => receive, ST=pending
Iteration 11: negate D7  -> ACTION not allowed     => ACTION="lose"
Iteration 12: negate D12 -> FROM has batches       => B1=20, B2=30,
              QTY=25 (B1 -> 0, B2 -> 25, 25 under TID)
Iteration 13: negate D14 -> receive with batches   => the 25 move to NORTH
Iteration 14: negate D15 -> batches with R given   => deliveries of 10 and
              10, QTY=15, the moved parts get R=0
After iteration 14 no unexplored branch remains: 15 inputs.
```

## Condition testing

```
Every combination of the simple conditions inside each compound decision.

D3: C1 = QTY not int, C2 = QTY is bool, C3 = QTY <= 0
  C1 C2 C3   input   outcome
  F  F  F    5       accepted
  F  F  T    0       raise
  F  T  F    True    raise
  F  T  T    False   raise
  T  F  F    2.5     raise
  T  F  T    -1.5    raise
  T  T  -    infeasible (a bool is always an int)

D5: C4 = FROM not in WAREHOUSES, C5 = TO not in WAREHOUSES
  C4 C5   input           outcome
  F  F    MAIN -> NORTH   accepted
  F  T    MAIN -> EAST    raise
  T  F    EAST -> NORTH   raise
  T  T    EAST -> WEST    raise

D9 with D10/D11: every ACTION x ST (3 x 4 = 12). Accepted only for
  dispatch/pending, receive/in transit, cancel/pending, cancel/in transit.

D12 batch filter: C6 = same product, C7 = in FROM, C8 = quantity > 0
  C6 C7 C8   input                     outcome
  F  -  -    batch of another product  not moved
  T  F  -    batch in NORTH            not moved
  T  T  F    empty batch               skipped
  T  T  T    normal batch              moved

Simple decisions D2, D4, D6, D7, D8, D13, D14, D15 are each taken true
and false.
```

## Category partition

Specification: `bpt5/test/blackbox/category_partition/m4_transfer_stock.tsl`.
Seven parameters. The properties `Create`, `Change` and `Exists` stop
impossible mixes: product, quantity, warehouses and batches are only chosen
for create, and the status is only chosen when a change action points at an
existing transfer. Frames: 10 error + 2 single (equal to stock, batches move
with the stock) + 1 create + 3 change actions x 4 statuses = 24 frames, one
test per frame in `test_m4_transfer_stock.py` in the same package.

## Loop testing

The batch loop in create is tested with 0 (no batches), 1, 2, m, n-1, n and
n+1 passes: n = 6 batches of 1 item in MAIN, so moving k items runs the loop
k times and n+1 moves one item that has no batch. The loop tests also grow
the number of transfers and movements already saved (the new transfer and
movement ids come after them), each with 0, 1, 2, m, n-1, n and n+1
(n = 6).

## Mutation testing

Lecture 10 and Lab 10. Mutation score = killed / (total - equivalent).
Both parts are in `bpt5/test/whitebox/mutation_testing/test_m4_transfer_stock.py`.

```
Pynguin (Lab 10): --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0
    120 mutants created, 26 killed, score 26 / 120 = 21.7%, branch
    coverage 11%. test_0 and test_6 kill all 26, so they are kept.

Hand-made mutants (one change each, all other M4 tests run against it):
    ROR  relational operator   13 mutants   all killed
    COR  conditional operator   2 mutants   all killed
    AOR  arithmetic operator    4 mutants   all killed
    SVR  value replacement      9 mutants   all killed
    score = 28 / (28 - 0) = 100%
```

The Pynguin random tests from Lab 9 are in
`bpt5/test/blackbox/random_testing/pynguin/test_m4_transfer_stock_pynguin.py`.
