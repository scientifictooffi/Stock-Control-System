# M5 reconcile_count: symbolic execution, concolic, condition and loop testing

## Symbolic execution

```
Symbolic inputs: W (warehouse), C (counted map);
for each counted SKU K: N (counted), S (system stock of K in W, 0 if none);
for each product P in the store: R (P has a stock record in W).
Symbolic execution tree (one branch per decision, left = True):

D1: W not in WAREHOUSES
|-T-> leaf L1: raise
`-F-> D2: C is not a dict
      |-T-> leaf L2: raise
      `-F-> L1 loop over C (validation), for each K:
            D3: K not in PRODUCTS
            |-T-> leaf L3: raise KeyError
            `-F-> D4: N not int or N is bool or N < 0
                  |-T-> leaf L4: raise
                  `-F-> next K
            L2 loop over sorted(C), for each line:
            D5: |N - S| * 100 <= 2 * S
            |-T-> leaf L5: "accepted"
            `-F-> leaf L6: "recount" (added to recount list)
            L3 loop over sorted(PRODUCTS), for each P:
            D6: R and P not in C
            |-T-> leaf L7: P added to not_counted
            `-F-> leaf L8: not listed (P was counted)
                  leaf L9: not listed (P has no record in W)
            no SKU counted and no products: every loop skipped -> leaf L10

Path conditions (PC) and one solution per leaf:
L1:  W not in WAREHOUSES                         W="NORTH" (only MAIN exists)
L2:  W ok & C not a dict                         C=("PIP-0001", 4)
L3:  ... & K not in PRODUCTS                     C={"XYZ-9999": 4}
L4:  ... & K ok & N is bool                      N=False
L5:  ... & |N - S|*100 <= 2*S                    S=50, N=49
L6:  ... & |N - S|*100 >  2*S                    S=50, N=52
L7:  ... & R & P not in C                        C={}, P has 50 in MAIN
L8:  ... & R & P in C                            C={P: 50}
L9:  ... & not R                                 P only in NORTH
L10: ... & C = {} & PRODUCTS = {}                empty store
The loops are handled per item (as in R3): each counted SKU follows
D3 -> D4 -> D5 and each product follows D6, so the leaves above cover
every outcome of one loop pass.
```

## Concolic testing

```
Concolic = concrete + symbolic. Start from one concrete input, record the
path condition actually followed, negate the LAST decision not yet
explored, solve for a new concrete input, repeat until every branch is covered.
Store: PIP-0001 = 100 in MAIN, TAP-0001 = 50 in MAIN.

Iteration 0 (seed): W="MAIN", C={PIP-0001: 100}
  observed PC: !D1 & !D2 & !D3 & !D4 & D5 & (PIP: !D6) & (TAP: D6)
  -> PIP accepted, TAP not counted
Iteration 1: negate D6 for TAP -> TAP in C      => C={PIP: 100, TAP: 50}
Iteration 2: negate D5 -> over 2%               => PIP counted 103 (recount)
Iteration 3: negate L1/L2 entry -> C empty      => C={}
Iteration 4: negate L3 entry -> no products     => empty store
Iteration 5: negate D4 -> N < 0                 => C={PIP: -1}
Iteration 6: negate D3 -> K not in PRODUCTS     => C={XYZ-9999: 1}
Iteration 7: negate D2 -> C not a dict          => C=[("PIP-0001", 100)]
Iteration 8: negate D1 -> W not in WAREHOUSES   => W="EAST"
After iteration 8 no unexplored branch remains: 9 inputs cover every branch.
```

## Condition testing

```
Every combination of the simple conditions inside each compound decision.

D4: C1 = N not int, C2 = N is bool, C3 = N < 0
  C1 C2 C3   input   outcome
  F  F  F    5       accepted
  F  F  T    -1      raise
  F  T  F    True    raise
  F  T  T    infeasible (True/False are never below 0)
  T  F  F    2.5     raise
  T  F  T    -1.5    raise
  T  T  -    infeasible (a bool is always an int)

D6: C4 = W in P's stock record, C5 = P not in C
  C4 C5   example                            outcome
  T  T    TAP has a MAIN record, not counted  listed
  T  F    PIPE has a MAIN record, counted     not listed
  F  T    BOX only in NORTH, not counted      not listed
  F  F    BOX only in NORTH, counted          not listed

Simple decisions D1, D2, D3 and D5 are each taken true and false.
```

## Loop testing

```
Three simple loops (Lecture 9: skip, 1, 2, m, n-1, n, n+1 passes).
L1 (validate counted) and L2 (one report line per counted SKU) are
concatenated and run over the same map, so they are not independent and
are tested together. n = products in the store = 5.
  passes:  0   1   2   3(m)   4(n-1)   5(n)   6(n+1: an unknown SKU, refused)
L3 (find products not counted) runs once per product, so it is tested on
stores of 0, 1, 2, 3, 4, 5 and 6 products with nothing counted.
```

## Category partition

Specification: `bpt5/test/blackbox/category_partition/m5_reconcile_count.tsl`.
Eight parameters. The properties `Positive` and `Zero` stop impossible
mixes: "within / over 2 percent" only happens when the system shows stock,
and "not zero" is the only other choice when it shows none.
Frames: 1 single + 5 error + (3 + 2 + 2 differences) x 2 uncounted
= 20 frames, one test per frame in `test_m5_reconcile_count.py` in the same
package.

## Mutation testing

Lecture 10 and Lab 10. Mutation score = killed / (total - equivalent).
Both parts are in `bpt5/test/whitebox/mutation_testing/test_m5_reconcile_count.py`.

```
Pynguin (Lab 10): --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0
    75 mutants created, 5 killed, score 6.7%, branch coverage 8%
    test_17 kills all 5, so it is kept.

Hand-made mutants (one change each, all other M5 tests run against it):
    ROR  relational operator    6 mutants   all killed
    UOI  unary operator         1 mutant    killed
    COR  conditional operator   2 mutants   all killed
    AOR  arithmetic operator    2 mutants   all killed
    ABS  abs() removal          1 mutant    killed
    SVR  value replacement      4 mutants   all killed
    score = 16 / (16 - 0) = 100%
```

The Pynguin random tests from Lab 9 are in
`bpt5/test/blackbox/random_testing/pynguin/test_m5_reconcile_count_pynguin.py`.
