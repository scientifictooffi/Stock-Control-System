# Mutation testing for P2 update_product (Lectures 10 and 11)

## Reproduce the selected mutations

From the repository root run `python -m ya148.test.whitebox.mutation_testing.run 2`.
The runner first runs the story's tests unchanged. Then, one mutant at a
time, it writes the edited source from `mutants.py` into the module file,
runs the tests in a separate Python process and puts the original file
back. A test failure or error kills the mutant.

Measured results for P2 - 13 killed, 0 equivalent, 0 survived.
The score is killed / (total − equivalent). See
[the run log](../../../../docs/evidence/ya148_mutation_results.txt)
for the first detecting test for each kill.

M13 uses an order with no movement history. A history check alone cannot protect this SKU.

| # | Mutant | Result |
|---|--------|--------|
| 1 | `sku not in store.products` to `sku in store.products` | killed |
| 2 | `product.status == "archived"` to `"active"` | killed |
| 3 | `not changes` to `changes` | killed |
| 4 | `field not in EDITABLE_FIELDS` to `field in EDITABLE_FIELDS` | killed |
| 5 | `_has_stock_history(...)` to `not _has_stock_history(...)` (sku branch) | killed |
| 6 | `value in store.products` to `value not in store.products` (sku branch) | killed |
| 7 | `return value.strip()` to `return value` (name branch) | killed |
| 8 | `value not in store.categories` to `value in` (category branch) | killed |
| 9 | `value <= 0` to `value < 0` (price branch) | killed |
| 10 | `value < 0` to `value <= 0` (cost branch) | killed |
| 11 | `"sku" in cleaned` to `"sku" not in cleaned` | killed |
| 12 | `del store.products[sku]` to `pass` (old key stays) | killed |
| 13 | Replace the open-order check in the SKU branch with False | killed |

## Earlier Pynguin experiment

These historical generator results are separate from the selected mutations above.

    PYNGUIN_DANGER_AWARE=1 PYTHONHASHSEED=0 pynguin --project-path . \
        --output-path pynguin-out/mut/catalogue \
        --module-name stock_control.products.catalogue --algorithm RANDOM \
        --seed 0 --assertion-generation MUTATION_ANALYSIS \
        --maximum-iterations 30 -v

Pynguin 0.48 made 167 mutants of `catalogue.py` and generated 29 tests; its own
assertions killed 24 of them (score 14.4%). Most generated calls stopped before constructing a valid store.
