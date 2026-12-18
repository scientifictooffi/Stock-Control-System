# Mutation testing for P3 remove_product (Lecture 10 and 11)

Same idea as in README.md: change the code a little (a mutant), rerun the
tests, a failing test kills the mutant. Mutation score = killed mutants /
total mutants.

Tool (not installed in the project venv, use a separate one):

    python3 -m venv /tmp/mut && /tmp/mut/bin/pip install mutmut
    # mutmut 2.x, run from the project root
    /tmp/mut/bin/mutmut run --paths-to-mutate stock_control/products/catalogue.py \
        --runner "python -m unittest discover -s ya148/test -t . -p test_p3*"
    /tmp/mut/bin/mutmut results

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
