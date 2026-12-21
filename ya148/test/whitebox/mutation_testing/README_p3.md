# Mutation testing for P3 remove_product (Lectures 10 and 11)

## Reproduce the selected mutations

From the repository root run `python -m ya148.test.whitebox.mutation_testing.run 3`.
The runner first runs the story's tests unchanged. Then, one mutant at a
time, it writes the edited source from `mutants.py` into the module file,
runs the tests in a separate Python process and puts the original file
back. A test failure or error kills the mutant.

Measured results for P3 - 12 killed, 0 equivalent, 0 survived.
The score is killed / (total − equivalent). See
[the run log](../../../../docs/evidence/ya148_mutation_results.txt)
for the first detecting test for each kill.

| # | Mutant | Result |
|---|--------|--------|
| 1 | `movement.sku == sku` to `!=` in `_has_stock_history` | killed |
| 2 | `order.status in CLOSED_ORDER_STATUSES` to `not in` | killed |
| 3 | remove `"received"` from `CLOSED_ORDER_STATUSES` | killed |
| 4 | remove `"closed"` from `CLOSED_ORDER_STATUSES` | killed |
| 5 | `continue` to `pass` for closed orders | killed |
| 6 | `line.sku == sku` to `!=` in `_is_on_open_order` | killed |
| 7 | `return True` to `return False` in `_is_on_open_order` | killed |
| 8 | `quantity == 0 and` to `quantity == 0 or` | killed |
| 9 | `and not _has_stock_history` to `and _has_stock_history` | killed |
| 10 | `quantity == 0` to `quantity <= 0` | killed |
| 11 | `del store.products[sku]` to `pass` | killed |
| 12 | `"archived"` to `"inactive"` in the status | killed |

## Earlier Pynguin experiment

These historical generator results are separate from the selected mutations above.

    PYNGUIN_DANGER_AWARE=1 PYTHONHASHSEED=0 pynguin --project-path . \
        --output-path pynguin-out/mut/catalogue \
        --module-name stock_control.products.catalogue --algorithm RANDOM \
        --seed 0 --assertion-generation MUTATION_ANALYSIS \
        --maximum-iterations 30 -v

Pynguin 0.48 made 167 mutants of `catalogue.py` and generated 29 tests; its own
assertions killed 24 of them (score 14.4%). Most generated calls stopped before constructing a valid store.
