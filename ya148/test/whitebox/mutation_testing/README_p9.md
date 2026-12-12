# Mutation testing for P9 convert_quantity (Lecture 10 and 11)

Same idea as in README.md: change the code a little (a mutant), rerun the
tests, a failing test kills the mutant. Mutation score = killed mutants /
total mutants.

Tool (not installed in the project venv, use a separate one):

    python3 -m venv /tmp/mut && /tmp/mut/bin/pip install mutmut
    # mutmut 2.x, run from the project root
    /tmp/mut/bin/mutmut run --paths-to-mutate stock_control/products/units.py \
        --runner "python -m unittest discover -s ya148/test -t . -p test_p9*"
    /tmp/mut/bin/mutmut results

Expected result: the P9 tests kill every mutant. The function has no
equivalent mutants worth listing, because every comparison has a test on
each side of its boundary (quantity 0 and 1, box size 0 and 1, remainder
0 and not 0).

Checked by hand (one sed change at a time, then the P9 tests, then
units.py was restored): 8 mutants, 8 killed, 0 survived. Afterwards
`git diff --stat` shows units.py once, with only the P9 implementation.

| # | Mutant | Result |
|---|--------|--------|
| 1 | `sku not in store.products` to `sku in store.products` | killed |
| 2 | `box_size < 1` to `box_size < 0` | killed (box size 0 is accepted) |
| 3 | `from_unit not in UNITS or to_unit not in UNITS` to `and` | killed |
| 4 | `quantity < 1` to `quantity < 0` | killed (quantity 0 is accepted) |
| 5 | `quantity * box_size` to `quantity + box_size` | killed |
| 6 | `quantity % box_size != 0` to `quantity % box_size > 1` | killed (13 items, remainder 1) |
| 7 | `quantity // box_size` to `quantity / box_size` | killed (float result) |
| 8 | `from_unit == to_unit` to `from_unit != to_unit` | killed |
