# P6 set_stock_levels: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs: SKU, MIN, MAX, REORDER; store state: PRODUCTS, quantity Q.

D1: SKU not in PRODUCTS                   T -> L1 raise ValueError
D2: MIN < 0                               T -> L2 raise
D3: MAX <= MIN                            T -> L3 raise
D4: REORDER < MIN or REORDER > MAX        T -> L4 (REORDER < MIN) raise
                                          T -> L5 (REORDER > MAX) raise
    (levels are written onto the product here)
D5: Q < MIN                               T -> L6 return warning string
                                          F -> L7 return None

Path conditions and one solution per leaf (make_store: BLT-0001 has
quantity 10, NUT-0001 has quantity 3):
  L1: SKU not in PRODUCTS                          SKU="NOPE"
  L2: SKU in PRODUCTS & MIN < 0                    MIN=-1, MAX=0, REORDER=0
  L3: MIN >= 0 & MAX <= MIN                        MIN=0, MAX=0, REORDER=0
  L4: MIN >= 0 & MAX > MIN & REORDER < MIN         MIN=1, MAX=2, REORDER=0
  L5: MIN >= 0 & MAX > MIN & REORDER > MAX         MIN=1, MAX=2, REORDER=3
  L6: valid levels & Q < MIN                       NUT-0001, 4, 5, 4
  L7: valid levels & Q >= MIN                      BLT-0001, 10, 11, 10
```

## Concolic testing

```
Iteration 0 (seed): BLT-0001, 1, 10, 5
    observed PC: !D1 & !D2 & !D3 & !D4 & !D5 -> returns None
Iteration 1: negate D5 -> MIN=11, MAX=20, REORDER=15 (Q=10) -> warning
    (MAX and REORDER are raised too, otherwise D3 would fire first)
Iteration 2: negate D4 (second part) -> REORDER=11 -> ValueError
Iteration 3: negate D4 (first part)  -> REORDER=0  -> ValueError
Iteration 4: negate D3 -> MIN=1, MAX=1            -> ValueError
Iteration 5: negate D2 -> MIN=-1                  -> ValueError
Iteration 6: negate D1 -> SKU="NOPE"              -> ValueError
All 5 decisions have been taken both ways.
```

## Condition testing, loop testing and category partition

The compound condition is `REORDER < MIN or REORDER > MAX`. Its truth table
has (F, F) accepted, (T, F) and (F, T) rejected. (T, T) cannot happen
because rule 2 already guarantees MAX > MIN, so three rows are enough for
full condition coverage. The simple conditions `MAX <= MIN` and `MIN < 0`
are tested on both sides of their boundary. The function has no loop, so
loop testing only varies the size of the store (0, 1 and many products) to
show that only the chosen product changes. The category partition in
`p6_set_stock_levels.tsl` has 5 categories. The error choices (unknown
sku, negative minimum, maximum equal to minimum, maximum below minimum,
reorder below minimum, reorder above maximum) give 6 frames. The other
choices give 1 x (zero minimum: 1 maximum x 3 reorder x 1 stock +
positive minimum: 1 x 3 x 2) = 3 + 6 = 9 frames, so 15 frames in total.
