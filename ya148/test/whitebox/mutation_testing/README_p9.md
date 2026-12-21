# Mutation testing for P9 convert_quantity (Lectures 10 and 11)

## Reproduce the selected mutations

From the repository root run `python -m ya148.test.whitebox.mutation_testing.run 9`.
The runner first runs the story's tests unchanged. Then, one mutant at a
time, it writes the edited source from `mutants.py` into the module file,
runs the tests in a separate Python process and puts the original file
back. A test failure or error kills the mutant.

Measured results for P9 - 8 killed, 0 equivalent, 0 survived.
The score is killed / (total − equivalent). See
[the run log](../../../../docs/evidence/ya148_mutation_results.txt)
for the first detecting test for each kill.

| # | Mutant | Result |
|---|--------|--------|
| 1 | `sku not in store.products` to `sku in store.products` | killed |
| 2 | `box_size < 1` to `box_size < 0` | killed |
| 3 | `from_unit not in UNITS or to_unit not in UNITS` to `and` | killed |
| 4 | `quantity < 1` to `quantity < 0` | killed |
| 5 | `quantity * box_size` to `quantity + box_size` | killed |
| 6 | `quantity % box_size != 0` to `quantity % box_size > 1` | killed |
| 7 | `quantity // box_size` to `quantity / box_size` | killed |
| 8 | `from_unit == to_unit` to `from_unit != to_unit` | killed |

## Earlier Pynguin experiment

These historical generator results are separate from the selected mutations above.

    PYNGUIN_DANGER_AWARE=1 PYTHONHASHSEED=0 pynguin --project-path . \
        --output-path pynguin-out/mut/units \
        --module-name stock_control.products.units --algorithm RANDOM \
        --seed 0 --assertion-generation MUTATION_ANALYSIS \
        --maximum-iterations 30 -v

Pynguin 0.48 made 48 mutants of `units.py` and generated 30 tests; its own
assertions killed 4 of them (score 8.3%). Most generated calls stopped before constructing a valid store.
