# Mutation testing for P6 set_stock_levels (Lecture 10 and 11)

Same idea as in README_p7.md: change the code a little (a mutant), rerun the
tests, a failing test kills the mutant. Mutation score = killed mutants /
total mutants.

Tools: hand-made mutants (one `sed` change at a time, Lecture 10 operators:
relational, arithmetic, logical, constant and statement deletion) checked
with the unittest run below, plus Pynguin from Lab 9/10 with
`--assertion_generation MUTATION_ANALYSIS` (see the "Pynguin" section at
the end). Mutation score follows Lecture 10: killed / (total - equivalent).

    python3 -m unittest discover -s ya148/test -t . -p "test_p6*"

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

## Pynguin (Lab 9/10, `--assertion_generation MUTATION_ANALYSIS`)

    PYNGUIN_DANGER_AWARE=1 PYTHONHASHSEED=0 pynguin --project-path . \
        --output-path pynguin-out/mut/levels \
        --module-name stock_control.products.levels --algorithm RANDOM \
        --seed 0 --assertion-generation MUTATION_ANALYSIS \
        --maximum-iterations 30 -v

Pynguin 0.48 made 30 mutants of `levels.py` and generated 30 tests; its own
assertions killed 0 of them (score 0.0%). The score is low for
the same reason as the Pynguin random tests: without type hints it cannot
build a `Store`, so most generated calls stop at the first attribute
access. The hand-made mutants above are the real check, the Pynguin run
is kept as the tool evidence (raw output in pynguin-out/ is not
committed).
