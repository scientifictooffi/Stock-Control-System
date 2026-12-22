# M9 get_movements: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs: SKU, W (warehouse), T (type), SD (start date), ED (end
date); store state: WAREHOUSES, MOVEMENTS (each with sku, warehouse, type,
date). One movement M = (DRL-0001, MAIN, issue, 2026-12-05) is used so the
loop runs once.

Symbolic execution tree (one branch per decision, left = True). Every
False branch goes down to the next decision:

  D1: W given & W not in WAREHOUSES      -T-> leaf L1: raise ValueError
   |F
  D2: T given & (T not text or blank)    -T-> leaf L2: raise ValueError
   |F
  D3: SD given & SD not a valid date     -T-> leaf L3: raise ValueError
   |F
  D4: ED given & ED not a valid date     -T-> leaf L4: raise ValueError
   |F
  D5: SD & ED given & SD > ED            -T-> leaf L5: raise ValueError
   |F
  loop over MOVEMENTS (no movements      ---> leaf L13)
   |
  D6: SKU given & M.sku != SKU           -T-> leaf L6: left out
   |F
  D7: W given & M.warehouse != W         -T-> leaf L7: left out
   |F
  D8: T given & M.type != T (any case)   -T-> leaf L8: left out
   |F
  D9: (SD or ED given) & M.date bad      -T-> leaf L9: left out
   |F
  D10: SD given & M.date < SD            -T-> leaf L10: left out
   |F
  D11: ED given & M.date > ED            -T-> leaf L11: left out
   |F
  leaf L12: M kept
   |
  D12: nothing kept
   |-T-> raise LookupError (L6 to L11 and L13 end here)
   `-F-> return kept movements, newest first (L12)

Path conditions and one solution per leaf:
  L1:  W not in WAREHOUSES                         W="NORTH"
  L2:  W ok & T blank                              T=""
  L3:  ... & SD not a date                         SD=5
  L4:  ... & ED not a date                         ED="2026-02-30"
  L5:  ... & SD > ED                               SD=2026-12-06, ED=12-05
  L6:  ... & M.sku != SKU                          SKU="SAW-0001"
  L7:  ... & M.warehouse != W                      W="NORTH" (added)
  L8:  ... & M.type != T                           T="receive"
  L9:  ... & M.date not a date                     M.date="", SD=2026-01-01
  L10: ... & M.date < SD                           SD=2026-12-06
  L11: ... & M.date > ED                           ED=2026-12-04
  L12: ... & SD <= M.date <= ED                    SD=ED=2026-12-05
  L13: MOVEMENTS empty                             no movements
L6 to L11 and L13 end in LookupError because nothing is kept. With one
movement the tree has 13 leaves; more movements repeat D6 to D11 once each.
```

## Concolic testing

```
Iteration 0 (seed): SKU=DRL-0001, SD=2026-12-01, ED=2026-12-31,
                    one movement M on 2026-12-05
    observed PC: !D1 & ... & !D5 & !D6 & ... & !D11 & !D12 -> [MV0001]
Iteration 1:  negate D11 -> ED=2026-12-04          -> LookupError
Iteration 2:  negate D10 -> SD=2026-12-06          -> LookupError
Iteration 3:  negate D9  -> M.date="", SD given    -> LookupError
Iteration 4:  negate D8  -> T="adjust"             -> LookupError
Iteration 5:  negate D7  -> W="NORTH"              -> LookupError
Iteration 6:  negate D6  -> SKU="SAW-0001"         -> LookupError
Iteration 7:  negate loop entry -> no movements    -> LookupError
Iteration 8:  negate D5  -> SD=12-31, ED=12-01     -> ValueError
Iteration 9:  negate D4  -> ED="end"               -> ValueError
Iteration 10: negate D3  -> SD="start"             -> ValueError
Iteration 11: negate D2  -> T=""                   -> ValueError
Iteration 12: negate D1  -> W="EAST"               -> ValueError
All 12 decisions and the loop entry have been taken both ways.
```

## Condition testing, loop testing and category partition

The warehouse check `W given and W not in WAREHOUSES` is tested with
(F, -) no warehouse, (T, F) MAIN and (T, T) EAST. The type check
`T given and (T not text or T blank)` is tested with (F, -, -) None,
(T, T, -) the number 7, (T, F, T) spaces and (T, F, F) "adjust"; (T, F, -)
cannot happen because the blank check is only made when T is text. The
date range check `SD given and ED given and SD > ED` is tested with start
only, end only, start before end and start after end, and start equal to
end is accepted. The date filter `(SD or ED given) and M.date not a date`
leaves out the movement with no date only when a date filter is given;
without one it is still shown, last. Types are matched without case or
spaces, so "ISSUE" finds "issue". The SKU is not checked against the
catalogue, so the history of a removed product can still be traced. Nothing
found raises LookupError, like P4's "no products match the search". The
loop over movements is tested with 0, 1, 2, m, n-1, n and n+1 passes
(n = 6), with and without a product filter that keeps every second
movement. The category partition in `m9_get_movements.tsl` has 6
categories. The error choices (unknown warehouse, blank type, start after
end, invalid date, nothing matches) give 5 frames and the single choices
(empty history, existing warehouse, type given, start equal to end) give
4. The other choices give 2 product filter choices x 4 date range choices
= 8 frames, so 17 frames in total.

## Mutation testing

Lecture 10 and Lab 10. Mutation score = killed / (total - equivalent).
Both parts are in `bpt5/test/whitebox/mutation_testing/test_m9_get_movements.py`.

```
Pynguin (Lab 10): --algorithm RANDOM --assertion_generation MUTATION_ANALYSIS
--seed 0 --maximum_iterations 30 --constant_seeding False, PYTHONHASHSEED=0
    73 mutants created, 18 killed, score 25.7%, branch coverage 24%
    test_3 and test_18 kill all 18, so they are the ones kept in
    TestGetMovementsPynguinMutation.

Hand-made mutants in TestGetMovementsMutants (one change each, all other
M9 tests run against it):
    ROR  relational operator   11 mutants   10 killed, 1 equivalent
                                            (day is None -> not day: a
                                            date is never false)
    COR  conditional operator   5 mutants   all killed
    SVR  value replacement      7 mutants   all killed
    UOI  unary operator         2 mutants   all killed
    score = 24 / (25 - 1) = 100%
```

The Pynguin random tests from Lab 9 are in
`bpt5/test/blackbox/random_testing/pynguin/test_m9_get_movements_pynguin.py`.

## Helper: _day

Private helper in `stock_control/movements/history.py`.
Tests: `TestDaySymbolic` in
`bpt5/test/whitebox/symbolic_execution/test_m9_get_movements.py` and
`TestDayConcolic` in
`bpt5/test/whitebox/concolic_testing/test_m9_get_movements.py`.

```
Symbolic input: T (text). Used by M9 to read the date saved in a
movement, so a bad saved date is left out instead of stopping the search.

  D1: date.fromisoformat(T) raises TypeError or ValueError
   |-T-> leaf L1: return None
   `-F-> leaf L2: return the date

PC and solutions:
  L1: T not text                           T=None
      T text but not a date                T=""
  L2: T is a date                          T="2026-12-05"
```

```
Concolic: Iteration 0 (seed): T="2026-12-05"       -> 5 Dec 2026
Iteration 1: negate D1 -> not a date               => T="" -> None
Iteration 2: negate D1 with another type           => T=None -> None
```
