# Mutation testing for P4 search_products (Lecture 10 and 11)

Same idea as in README.md: change the code a little (a mutant), rerun the
tests, a failing test kills the mutant. Mutation score = killed mutants /
total mutants.

Tool (not installed in the project venv, use a separate one):

    python3 -m venv /tmp/mut && /tmp/mut/bin/pip install mutmut
    # mutmut 2.x, run from the project root
    /tmp/mut/bin/mutmut run --paths-to-mutate stock_control/products/search.py \
        --runner "python -m unittest discover -s ya148/test -t . -p test_p4*"
    /tmp/mut/bin/mutmut results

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
