# Mutation testing for P6 set_stock_levels (Lectures 10 and 11)

## Reproduce the selected mutations

From the repository root run `python -m ya148.test.whitebox.mutation_testing.run 6`.
The runner first runs the story's tests unchanged. Then, one mutant at a
time, it writes the edited source from `mutants.py` into the module file,
runs the tests in a separate Python process and puts the original file
back. A test failure or error kills the mutant.

Measured results for P6 - 12 killed, 0 equivalent, 0 survived.
The score is killed / (total − equivalent). See
[the run log](../../../../docs/evidence/ya148_mutation_results.txt)
for the first detecting test for each kill.

| # | Mutant | Result |
|---|--------|--------|
| 1 | `product is None` to `is not None` | killed |
| 2 | `min_level < 0` to `min_level <= 0` | killed |
| 3 | `max_level <= min_level` to `<` | killed |
| 4 | `reorder_level < min_level` to `<=` | killed |
| 5 | `reorder_level > max_level` to `>=` | killed |
| 6 | `reorder_level < min_level or reorder_level > max_level` to `and` | killed |
| 7 | `product.min_level = min_level` to `= max_level` | killed |
| 8 | `product.max_level = max_level` to `pass` | killed |
| 9 | `product.reorder_level = reorder_level` to `pass` | killed |
| 10 | `product.quantity < min_level` to `<=` (warning) | killed |
| 11 | `product.quantity < min_level` to `< max_level` | killed |
| 12 | `return None` to `return ''` | killed |

## Earlier Pynguin experiment

These historical generator results are separate from the selected mutations above.

    PYNGUIN_DANGER_AWARE=1 PYTHONHASHSEED=0 pynguin --project-path . \
        --output-path pynguin-out/mut/levels \
        --module-name stock_control.products.levels --algorithm RANDOM \
        --seed 0 --assertion-generation MUTATION_ANALYSIS \
        --maximum-iterations 30 -v

Pynguin 0.48 made 30 mutants of `levels.py` and generated 30 tests; its own
assertions killed 0 of them (score 0.0%). Most generated calls stopped before constructing a valid store.
