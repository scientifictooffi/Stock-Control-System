# R3 stock_level_report: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs: G (group_by), C (category);
for each product: ST (status), CAT (category), Q (quantity),
MIN (min_level), MAX (max_level), WH (stock in each warehouse).
Constants: GROUP_OPTIONS = ("product", "warehouse"), CATS (store categories).
Symbolic execution tree (one branch per decision, left = True):

D1: G not in GROUP_OPTIONS
|-T-> leaf L1: raise "cannot group by"
`-F-> D2: C is not None and C not in CATS
      |-T-> leaf L2: raise "category does not exist"
      `-F-> loop over the products (none -> leaf L8: empty list), each:
            D3: ST != "archived" and (C is None or CAT == C)
            |-F-> leaf L9: product left out (archived, or other category)
            `-T-> D4: G == "product"
                  |-T-> one line with the total Q, status from S1-S3
                  `-F-> loop over WH (none -> leaf L10: no line),
                        one line per warehouse, status from S1-S3
                        on that warehouse's quantity
            after the loop: D5: G == "warehouse"
            |-T-> leaf L11: lines sorted by warehouse, then SKU
            `-F-> lines stay sorted by SKU

_stock_status(product, quantity) (used by both groupings):
S1: Q <= 0
|-T-> leaf L3: "out"
`-F-> S2: Q < MIN
      |-T-> leaf L4: "low"
      `-F-> S3: MAX > 0 and Q > MAX
            |-T-> leaf L5: "overstocked"
            `-F-> leaf L6: "in stock"  (MAX > 0, Q <= MAX)
                  leaf L7: "in stock"  (MAX = 0, no maximum)

Path conditions (PC) and one solution per leaf:
L1: G not in GROUP_OPTIONS                     G="supplier"
L2: G ok & C != None & C not in CATS            C="Garden"
L3: G ok & C ok & D3 & Q <= 0                    Q=0,  MIN=5, MAX=50
L4: ... & Q > 0 & Q < MIN                        Q=3,  MIN=5, MAX=50
L5: ... & Q >= MIN & MAX > 0 & Q > MAX           Q=60, MIN=5, MAX=50
L6: ... & Q >= MIN & MAX > 0 & Q <= MAX          Q=20, MIN=5, MAX=50
L7: ... & Q >= MIN & MAX = 0                     Q=60, MIN=5, MAX=0
L8: G ok & C ok & no products                    empty store -> []
L9: G ok & C ok & (ST = "archived"
    or (C != None & CAT != C))                   ST="archived", or C="Paint"
                                                 for a Tools product
L10: G = "warehouse" & D3 & WH empty             WH={} -> no line
L11: G = "warehouse" & D3 & WH not empty         WH={"WH2": 5, "WH1": 15}
                                                 -> WH1 line before WH2

Note: an empty store (or no product in C) skips the loop and returns [],
which is rule 4. With G = "warehouse" the status of each line uses that
warehouse's quantity, not the product total.
```

## Concolic testing

```
Concolic = concrete + symbolic. Start from one concrete input, record the
path condition actually followed, negate the LAST decision not yet
explored, solve for a new concrete input, repeat until every branch is covered.

Iteration 0 (seed): G="product", C=None, Q=20, MIN=5, MAX=50
  observed PC: !D1 & !D2 & D3 & D4 & !S1 & !S2 & !S3 & !D5
               -> L6 "in stock"
Iteration 1: negate S3 -> MAX > 0 & Q > MAX   => Q=51       (L5 overstocked)
Iteration 2: negate S2 -> Q < MIN             => Q=4        (L4 low)
Iteration 3: negate S1 -> Q <= 0              => Q=0        (L3 out)
Iteration 4: negate D2 -> C not in CATS       => C="Garden" (L2)
Iteration 5: negate D1 -> G not in options    => G="supplier" (L1)
Iteration 6: negate D3 (status part) -> ST = "archived"
                                                 => TLS-0001 archived (L9, left out)
Iteration 7: negate D3 (category part) -> C != None & CAT != C
                                                 => C="Paint" (L9, Tools product left out)
Iteration 8: negate D4 -> G = "warehouse", WH={"WH1": 20}
                                                 => one WH1 line, "in stock"; D5 true (L11)
Iteration 9: negate the warehouse loop -> WH = {}
                                                 => no line (L10)
Iteration 10: negate the products loop -> no products
                                                 => [] (L8)
After iteration 10 no unexplored branch remains: 11 inputs cover every branch.
```
