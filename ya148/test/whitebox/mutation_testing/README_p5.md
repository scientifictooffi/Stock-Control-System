# Mutation testing for P5 manage_category (Lectures 10 and 11)

## Reproduce the selected mutations

From the repository root run `python -m ya148.test.whitebox.mutation_testing.run 5`.
The runner first runs the story's tests unchanged. Then, one mutant at a
time, it writes the edited source from `mutants.py` into the module file,
runs the tests in a separate Python process and puts the original file
back. A test failure or error kills the mutant.

Measured results for P5 - 12 killed, 0 equivalent, 0 survived.
The score is killed / (total − equivalent). See
[the run log](../../../../docs/evidence/ya148_mutation_results.txt)
for the first detecting test for each kill.

M4 and M5 can still raise ValueError for the wrong reason. The tests check the self-parent message. M11 checks that moving to the current parent succeeds.

| # | Mutant | Result |
|---|--------|--------|
| 1 | `key.lower() == name.lower()` to `key == name` in `_find` | killed |
| 2 | `continue` to `pass` in `_sibling_exists` (ignore key) | killed |
| 3 | `not isinstance(name, str) or not name.strip()` to `and` (the `or` before `not name.strip()`) | killed |
| 4 | `parent.strip().lower() == name.lower()` to `parent.strip() == name` (add, rule 2) | killed |
| 5 | Disable the self-parent guard on add | killed |
| 6 | `existing is not None` to `existing is None` (add, duplicate) | killed |
| 7 | rename: `ignore=existing` to `ignore=None` | killed |
| 8 | rename: `other != existing` to `other == existing` | killed |
| 9 | rename: `product.category == existing` to `!=` | killed |
| 10 | move: `parent_key == existing or` to `and` | killed |
| 11 | move: `ignore=existing` to `ignore=None` in `_sibling_exists` | killed |
| 12 | delete: `if in_use` to `if not in_use` | killed |

## Earlier Pynguin experiment

These historical generator results are separate from the selected mutations above.

    PYNGUIN_DANGER_AWARE=1 PYTHONHASHSEED=0 pynguin --project-path . \
        --output-path pynguin-out/mut/categories \
        --module-name stock_control.products.categories --algorithm RANDOM \
        --seed 0 --assertion-generation MUTATION_ANALYSIS \
        --maximum-iterations 30 -v

Pynguin 0.48 made 116 mutants of `categories.py` and generated 30 tests; its own
assertions killed 11 of them (score 9.5%). Most generated calls stopped before constructing a valid store.
