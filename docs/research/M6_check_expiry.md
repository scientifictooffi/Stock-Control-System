# M6 check_expiry: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs: N (days), T (today); for each batch: Q (quantity),
U (use-by date), L = U - T in days, S (stock of the product in the
batch's warehouse), W (the batch's warehouse); store state: BATCHES,
WAREHOUSES. A batch on a transfer (M4) has W = the transfer id.

Symbolic execution tree (one branch per decision, left = True):

  D1: N not int or N is bool or N <= 0
   |-T-> leaf L1: raise ValueError
   `-F-> D2: T not a valid date
          |-T-> leaf L2: raise
          `-F-> loop over BATCHES, sorted by use-by date
                (no batches at all -> leaf L9: both lists empty)
                D3: Q <= 0 or U is None or W not in WAREHOUSES
                 |-T-> leaf L3: batch skipped
                 `-F-> D4: U not a valid date
                        |-T-> leaf L4: raise (nothing changed)
                        `-F-> D5: L < 0
                               |-T-> removed = min(Q, S): S >= Q
                               |      |-T-> leaf L5: expired, S := S - Q
                               |      `-F-> leaf L6: expired, S := 0
                               `-F-> D6: L <= N
                                      |-T-> leaf L7: expiring
                                      `-F-> leaf L8: not shown
With more batches the loop repeats D3 to D6 once per batch.

Path conditions and one solution per leaf (T = 2026-11-30, N = 7,
one milk batch with Q = 10):
  L1: N is bool                                    N=False
  L2: N ok & T not a date                          T=None
  L3: ... & U is None                              U=None
      or the batch is in transit                   W="TR0001"
  L4: ... & Q > 0 & U not a date                   U="2026-11-31"
  L5: ... & L < 0 & S >= Q                         U=2026-11-29, S=12
  L6: ... & L < 0 & S < Q                          U=2026-11-29, S=3
  L7: ... & 0 <= L <= N                            U=2026-12-07
  L8: ... & L > N                                  U=2026-12-08
  L9: ... & BATCHES empty                          no batches
```

## Concolic testing

```
Iteration 0 (seed): one batch, Q=10, U=2026-12-03, T=2026-11-30, N=7
    observed PC: !D1 & !D2 & !D3 & !D4 & !D5 & D6 -> expiring, 3 days left
Iteration 1: negate D6 -> U=2026-12-10           -> not shown
Iteration 2: negate D5 -> U=2026-11-27           -> expired
Iteration 3: negate D3 -> Q=0                    -> skipped
Iteration 4: negate loop entry -> no batches     -> empty lists
Iteration 5: negate D4 -> U="tomorrow"           -> ValueError
Iteration 6: negate D2 -> T="Monday"             -> ValueError
Iteration 7: negate D1 -> N=0                    -> ValueError
Iteration 8: negate D3 -> W="TR0001" (in transit) -> skipped, batch kept
All 6 decisions have been taken both ways.
```

## Condition testing, loop testing and category partition

The compound condition on N is `N not int or N is bool or N <= 0`. Its
truth table has (F, F, F) accepted with 7 and (F, F, T) 0, (F, T, F) True,
(F, T, T) False, (T, F, F) 3.5 and (T, F, T) -3.5 rejected. (T, T, -)
cannot happen because a bool is always an int, so six rows give full
condition coverage. The compound condition `Q <= 0 or U is None or W not in
WAREHOUSES` is tested with (T, -, -) an empty batch, (F, T, -) no use-by
date, (F, F, T) a batch in transit and (F, F, F) a normal batch, and only
(F, F, F) is checked for expiry. The simple
conditions `L < 0` and `L <= N` are tested on both sides of their
boundary. The function has two loops: the first goes over every batch and
the second writes off the expired ones it found, so they are concatenated
but not independent. Each is tested with 0, 1, 2, m, n-1, n and n+1
passes (n = 6). The category partition in `m6_check_expiry.tsl` has 7
categories. The error choices (days zero or negative, days not a whole
number, invalid today, invalid use-by date) give 4 frames and the single
choices (batch quantity 0, no use-by date, batch in transit) give 3. The
other choices give 1 x (passed: 2 stock choices + today, within N, exactly
N, after N: 1 each) = 2 + 4 = 6 frames, so 13 frames in total.

## Mutation testing

Lecture 10 and Lab 10. Mutation score = killed / (total - equivalent).
Both parts are in `bpt5/test/whitebox/mutation_testing/test_m6_check_expiry.py`.

```
Pynguin (Lab 10): --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0
    77 mutants created, 2 killed, score 2 / 77 = 2.6%, branch coverage
    24%. test_0 kills all 2, so it is kept.

Hand-made mutants (one change each, all other M6 tests run against it):
    ROR  relational operator    6 mutants   all killed
    COR  conditional operator   3 mutants   all killed
    UOI  unary operator         1 mutant    killed
    AOR  arithmetic operator    2 mutants   all killed
    SVR  value replacement      6 mutants   all killed
    score = 18 / (18 - 0) = 100%
```

The Pynguin random tests from Lab 9 are in
`bpt5/test/blackbox/random_testing/pynguin/test_m6_check_expiry_pynguin.py`.
