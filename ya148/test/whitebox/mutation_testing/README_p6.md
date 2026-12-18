# Mutation testing for P6 set_stock_levels (Lecture 10 and 11)

Same idea as in README.md: change the code a little (a mutant), rerun the
tests, a failing test kills the mutant. Mutation score = killed mutants /
total mutants.

Tool (not installed in the project venv, use a separate one):

    python3 -m venv /tmp/mut && /tmp/mut/bin/pip install mutmut
    # mutmut 2.x, run from the project root
    /tmp/mut/bin/mutmut run --paths-to-mutate stock_control/products/levels.py \
        --runner "python -m unittest discover -s ya148/test -t . -p test_p6*"
    /tmp/mut/bin/mutmut results

Expected result: the P6 tests kill every mutant. Both ends of the reorder range, a minimum of 0, maximum equal to minimum, and stock equal to the minimum (no warning) each have a test.

Checked by hand (one sed change at a time, then the P6 tests, then the
file was restored): 12 mutants, 12 killed, 0 survived. Mutation score 12/12. Afterwards
`git diff --stat` shows nothing for levels.py. The mutants are in `set_stock_levels`.

| # | Mutant | Result |
|---|--------|--------|
| 1 | `product is None` to `is not None` | killed (52 tests fail) |
| 2 | `min_level < 0` to `min_level <= 0` | killed (7 tests fail), minimum 0 is allowed |
| 3 | `max_level <= min_level` to `<` | killed (7 tests fail), maximum equal to minimum is rejected |
| 4 | `reorder_level < min_level` to `<=` | killed (10 tests fail) |
| 5 | `reorder_level > max_level` to `>=` | killed (10 tests fail) |
| 6 | `reorder_level < min_level or reorder_level > max_level` to `and` | killed (10 tests fail) |
| 7 | `product.min_level = min_level` to `= max_level` | killed (5 tests fail) |
| 8 | `product.max_level = max_level` to `pass` | killed (10 tests fail) |
| 9 | `product.reorder_level = reorder_level` to `pass` | killed (4 tests fail) |
| 10 | `product.quantity < min_level` to `<=` (warning) | killed (5 tests fail), stock equal to minimum gives no warning |
| 11 | `product.quantity < min_level` to `< max_level` | killed (17 tests fail) |
| 12 | `return None` to `return ''` | killed (25 tests fail) |
