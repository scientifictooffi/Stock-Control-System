# Mutation testing for P2 update_product (Lecture 10 and 11)

Same idea as in README_p7.md: change the code a little (a mutant), rerun the
tests, a failing test kills the mutant. Mutation score = killed mutants /
total mutants.

Tools: hand-made mutants (one `sed` change at a time, Lecture 10 operators:
relational, arithmetic, logical, constant and statement deletion) checked
with the unittest run below, plus Pynguin from Lab 9/10 with
`--assertion_generation MUTATION_ANALYSIS` (see the "Pynguin" section at
the end). Mutation score follows Lecture 10: killed / (total - equivalent).

    python3 -m unittest discover -s ya148/test -t . -p "test_p2*"

Expected result: the P2 tests kill every mutant. Each field has its own branch in `_check_change` and there is a test for the valid and the invalid value of each one, including price 0 and cost 0 on the boundary.

Checked by hand (one sed change at a time, then the P2 tests, then the
file was restored): 12 mutants, 12 killed, 0 survived. Mutation score 12/12. Afterwards
`git diff --stat` shows nothing for catalogue.py. The mutants are in `update_product` and its helpers.

| # | Mutant | Result |
|---|--------|--------|
| 1 | `sku not in store.products` to `sku in store.products` | killed (39 tests fail) |
| 2 | `product.status == "archived"` to `"active"` | killed (39 tests fail) |
| 3 | `not changes` to `changes` | killed (40 tests fail) |
| 4 | `field not in EDITABLE_FIELDS` to `field in EDITABLE_FIELDS` | killed (40 tests fail) |
| 5 | `_has_stock_history(...)` to `not _has_stock_history(...)` (sku branch) | killed (15 tests fail) |
| 6 | `value in store.products` to `value not in store.products` (sku branch) | killed (15 tests fail) |
| 7 | `return value.strip()` to `return value` (name branch) | killed (4 tests fail) |
| 8 | `value not in store.categories` to `value in` (category branch) | killed (14 tests fail) |
| 9 | `value <= 0` to `value < 0` (price branch) | killed (7 tests fail), price 0 is rejected |
| 10 | `value < 0` to `value <= 0` (cost branch) | killed (2 tests fail), cost 0 is allowed |
| 11 | `"sku" in cleaned` to `"sku" not in cleaned` | killed (4 tests fail) |
| 12 | `del store.products[sku]` to `pass` (old key stays) | killed (2 tests fail) |

## Pynguin (Lab 9/10, `--assertion_generation MUTATION_ANALYSIS`)

    PYNGUIN_DANGER_AWARE=1 PYTHONHASHSEED=0 pynguin --project-path . \
        --output-path pynguin-out/mut/catalogue \
        --module-name stock_control.products.catalogue --algorithm RANDOM \
        --seed 0 --assertion-generation MUTATION_ANALYSIS \
        --maximum-iterations 30 -v

Pynguin 0.48 made 167 mutants of `catalogue.py` and generated 29 tests; its own
assertions killed 24 of them (score 14.4%). The score is low for
the same reason as the Pynguin random tests: without type hints it cannot
build a `Store`, so most generated calls stop at the first attribute
access. The hand-made mutants above are the real check, the Pynguin run
is kept as the tool evidence (raw output in pynguin-out/ is not
committed).
