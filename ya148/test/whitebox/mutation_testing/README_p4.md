# Mutation testing for P4 search_products (Lectures 10 and 11)

## Reproduce the selected mutations

From the repository root run `python -m ya148.test.whitebox.mutation_testing.run 4`.
The runner first runs the story's tests unchanged. Then, one mutant at a
time, it writes the edited source from `mutants.py` into the module file,
runs the tests in a separate Python process and puts the original file
back. A test failure or error kills the mutant.

Measured results for P4 - 12 killed, 0 equivalent, 0 survived.
The score is killed / (total − equivalent). See
[the run log](../../../../docs/evidence/ya148_mutation_results.txt)
for the first detecting test for each kill.

| # | Mutant | Result |
|---|--------|--------|
| 1 | `quantity <= 0` to `quantity < 0` in `_availability` | killed |
| 2 | `quantity < min_level` to `<=` in `_availability` | killed |
| 3 | `min_price < 0` to `min_price <= 0` | killed |
| 4 | `min_price > max_price` to `>=` | killed |
| 5 | `min_price is not None and max_price` to `or` | killed |
| 6 | `name.strip().lower()` without `.lower()` (needle) | killed |
| 7 | `status == "archived"` to `"active"` | killed |
| 8 | `continue` to `pass` for archived products | killed |
| 9 | `product.price < min_price` to `<=` | killed |
| 10 | `product.price > max_price` to `>=` | killed |
| 11 | `_availability(product) != availability` to `==` | killed |
| 12 | `if not found` to `if found` | killed |

## Earlier Pynguin experiment

These historical generator results are separate from the selected mutations above.

    PYNGUIN_DANGER_AWARE=1 PYTHONHASHSEED=0 pynguin --project-path . \
        --output-path pynguin-out/mut/search \
        --module-name stock_control.products.search --algorithm RANDOM \
        --seed 0 --assertion-generation MUTATION_ANALYSIS \
        --maximum-iterations 30 -v

Pynguin 0.48 made 98 mutants of `search.py` and generated 30 tests; its own
assertions killed 28 of them (score 28.6%). Most generated calls stopped before constructing a valid store.
