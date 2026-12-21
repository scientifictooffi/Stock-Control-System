# Mutation testing for P3 remove_product (Lecture 10 and 11)

Same idea as in README_p7.md: change the code a little (a mutant), rerun the
tests, a failing test kills the mutant. Mutation score = killed mutants /
total mutants.

Tools: hand-made mutants (one `sed` change at a time, Lecture 10 operators:
relational, arithmetic, logical, constant and statement deletion) checked
with the unittest run below, plus Pynguin from Lab 9/10 with
`--assertion_generation MUTATION_ANALYSIS` (see the "Pynguin" section at
the end). Mutation score follows Lecture 10: killed / (total - equivalent).

    python3 -m unittest discover -s ya148/test -t . -p "test_p3*"

Expected result: the P3 tests kill every mutant. There is a test for each closed status (received, cancelled, closed) and for an order that is still open, so the tuple `CLOSED_ORDER_STATUSES` is covered value by value.

Checked by hand (one sed change at a time, then the P3 tests, then the
file was restored): 12 mutants, 12 killed, 0 survived. Mutation score 12/12. Afterwards
`git diff --stat` shows nothing for catalogue.py. The mutants are in `remove_product` and its helpers.

| # | Mutant | Result |
|---|--------|--------|
| 1 | `movement.sku == sku` to `!=` in `_has_stock_history` | killed (21 tests fail) |
| 2 | `order.status in CLOSED_ORDER_STATUSES` to `not in` | killed (16 tests fail) |
| 3 | remove `"received"` from `CLOSED_ORDER_STATUSES` | killed (8 tests fail) |
| 4 | remove `"closed"` from `CLOSED_ORDER_STATUSES` | killed (1 tests fail) |
| 5 | `continue` to `pass` for closed orders | killed (8 tests fail) |
| 6 | `line.sku == sku` to `!=` in `_is_on_open_order` | killed (39 tests fail) |
| 7 | `return True` to `return False` in `_is_on_open_order` | killed (9 tests fail) |
| 8 | `quantity == 0 and` to `quantity == 0 or` | killed (9 tests fail) |
| 9 | `and not _has_stock_history` to `and _has_stock_history` | killed (27 tests fail) |
| 10 | `quantity == 0` to `quantity <= 0` | killed (1 tests fail), negative quantity is archived |
| 11 | `del store.products[sku]` to `pass` | killed (4 tests fail) |
| 12 | `"archived"` to `"inactive"` in the status | killed (2 tests fail) |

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
