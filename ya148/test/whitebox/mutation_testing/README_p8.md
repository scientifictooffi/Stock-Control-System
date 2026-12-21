# Mutation testing for P8 import_products (Lectures 10 and 11)

## Reproduce the selected mutations

From the repository root run `python -m ya148.test.whitebox.mutation_testing.run 8`.
The runner first runs the story's tests unchanged. Then, one mutant at a
time, it writes the edited source from `mutants.py` into the module file,
runs the tests in a separate Python process and puts the original file
back. A test failure or error kills the mutant.

Measured results for P8 - 12 killed, 0 equivalent, 0 survived.
The score is killed / (total − equivalent). See
[the run log](../../../../docs/evidence/ya148_mutation_results.txt)
for the first detecting test for each kill.

M11 changes a quoted CRLF inside a product name. M12 is detected by checking the explicit UTF-8 argument as well as importing a non-ASCII name. A machine with UTF-8 as its default can otherwise hide this change.

| # | Mutant | Result |
|---|--------|--------|
| 1 | `heading not in names` to `heading in names` | killed |
| 2 | delete `continue` after the skip | killed |
| 3 | `except (ValueError, TypeError)` to `except ValueError` | killed |
| 4 | `int(row["quantity"])` to `float(row["quantity"])` | killed |
| 5 | `cost = 0.0` to `cost = 1.0` | killed |
| 6 | `rejected += 1` to `rejected += 0` | killed |
| 7 | `reader.fieldnames or []` to `reader.fieldnames` | killed |
| 8 | `row.get("cost")` to `row["cost"]` | killed |
| 9 | `float(row["cost"])` to `row["cost"]` | killed |
| 10 | `skipped += 1` to `added += 1` | killed |
| 11 | remove `newline=""` | killed |
| 12 | remove `encoding="utf-8"` | killed |

## Earlier Pynguin experiment

These historical generator results are separate from the selected mutations above.

    PYNGUIN_DANGER_AWARE=1 PYTHONHASHSEED=0 pynguin --project-path . \
        --output-path pynguin-out/mut/importer \
        --module-name stock_control.products.importer --algorithm RANDOM \
        --seed 0 --assertion-generation MUTATION_ANALYSIS \
        --maximum-iterations 30 -v

Pynguin 0.48 made 73 mutants of `importer.py` and generated 30 tests; its own
assertions killed 13 of them (score 17.8%). Most generated calls stopped before constructing a valid store.
