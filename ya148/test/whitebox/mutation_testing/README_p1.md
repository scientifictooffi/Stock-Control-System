# Mutation testing for P1 add_product (Lectures 10 and 11)

## Reproduce the selected mutations

From the repository root run `python -m ya148.test.whitebox.mutation_testing.run 1`.
The runner first runs the story's tests unchanged. Then, one mutant at a
time, it writes the edited source from `mutants.py` into the module file,
runs the tests in a separate Python process and puts the original file
back. A test failure or error kills the mutant.

Measured results for P1 - 12 killed, 1 equivalent, 0 survived.
The score is killed / (total − equivalent). See
[the run log](../../../../docs/evidence/ya148_mutation_results.txt)
for the first detecting test for each kill.

The leading anchor is redundant because `fullmatch` requires the entire SKU to match.

| # | Mutant | Result |
|---|--------|--------|
| 1 | `not isinstance(sku, str)` to `isinstance(sku, str)` in `_is_valid_sku` | killed |
| 2 | `sku in store.products` to `sku not in store.products` | killed |
| 3 | `name.strip() == ""` to `name.strip() == " "` | killed |
| 4 | `not isinstance(name, str) or` to `and` | killed |
| 5 | `price <= 0` to `price < 0` | killed |
| 6 | `quantity < 0` to `quantity <= 0` | killed |
| 7 | `category not in store.categories` to `in` | killed |
| 8 | `name=name.strip()` to `name=name` | killed |
| 9 | `cost=cost` to `cost=0.0` | killed |
| 10 | `quantity=quantity` to `quantity=0` | killed |
| 11 | `store.products[sku] = product` to `pass` | killed |
| 12 | `[0-9]{4}` to `[0-9]{3}` in `SKU_PATTERN` | killed |
| 13 | `^[A-Z]` to `[A-Z]` in `SKU_PATTERN` | equivalent |

## Earlier Pynguin experiment

These historical generator results are separate from the selected mutations above.

    PYNGUIN_DANGER_AWARE=1 PYTHONHASHSEED=0 pynguin --project-path . \
        --output-path pynguin-out/mut/catalogue \
        --module-name stock_control.products.catalogue --algorithm RANDOM \
        --seed 0 --assertion-generation MUTATION_ANALYSIS \
        --maximum-iterations 30 -v

Pynguin 0.48 made 167 mutants of `catalogue.py` and generated 29 tests; its own
assertions killed 24 of them (score 14.4%). Most generated calls stopped before constructing a valid store.
