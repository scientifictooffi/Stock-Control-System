# Mutation testing for P4 search_products (Lecture 10 and 11)

Same idea as in README_p7.md: change the code a little (a mutant), rerun the
tests, a failing test kills the mutant. Mutation score = killed mutants /
total mutants.

Tools: hand-made mutants (one `sed` change at a time, Lecture 10 operators:
relational, arithmetic, logical, constant and statement deletion) checked
with the unittest run below, plus Pynguin from Lab 9/10 with
`--assertion_generation MUTATION_ANALYSIS` (see the "Pynguin" section at
the end). Mutation score follows Lecture 10: killed / (total - equivalent).

    python3 -m unittest discover -s ya148/test -t . -p "test_p4*"

Expected result: the P4 tests kill every mutant. Both ends of the stock boundary (quantity 0, quantity equal to the minimum level) and both price limits (equal to min_price and equal to max_price) have a test.

Checked by hand (one sed change at a time, then the P4 tests, then the
file was restored): 12 mutants, 12 killed, 0 survived. Mutation score 12/12. Afterwards
`git diff --stat` shows nothing for search.py. The mutants are in `search_products` and its helpers.

| # | Mutant | Result |
|---|--------|--------|
| 1 | `quantity <= 0` to `quantity < 0` in `_availability` | killed (14 tests fail) |
| 2 | `quantity < min_level` to `<=` in `_availability` | killed (2 tests fail), quantity equal to the minimum is in stock |
| 3 | `min_price < 0` to `min_price <= 0` | killed (4 tests fail) |
| 4 | `min_price > max_price` to `>=` | killed (4 tests fail), equal limits are allowed |
| 5 | `min_price is not None and max_price` to `or` | killed (34 tests fail) |
| 6 | `name.strip().lower()` without `.lower()` (needle) | killed (2 tests fail) |
| 7 | `status == "archived"` to `"active"` | killed (72 tests fail) |
| 8 | `continue` to `pass` for archived products | killed (29 tests fail) |
| 9 | `product.price < min_price` to `<=` | killed (4 tests fail), price equal to min_price is kept |
| 10 | `product.price > max_price` to `>=` | killed (4 tests fail), price equal to max_price is kept |
| 11 | `_availability(product) != availability` to `==` | killed (35 tests fail) |
| 12 | `if not found` to `if found` | killed (89 tests fail) |

## Pynguin (Lab 9/10, `--assertion_generation MUTATION_ANALYSIS`)

    PYNGUIN_DANGER_AWARE=1 PYTHONHASHSEED=0 pynguin --project-path . \
        --output-path pynguin-out/mut/search \
        --module-name stock_control.products.search --algorithm RANDOM \
        --seed 0 --assertion-generation MUTATION_ANALYSIS \
        --maximum-iterations 30 -v

Pynguin 0.48 made 98 mutants of `search.py` and generated 30 tests; its own
assertions killed 28 of them (score 28.6%). The score is low for
the same reason as the Pynguin random tests: without type hints it cannot
build a `Store`, so most generated calls stop at the first attribute
access. The hand-made mutants above are the real check, the Pynguin run
is kept as the tool evidence (raw output in pynguin-out/ is not
committed).
