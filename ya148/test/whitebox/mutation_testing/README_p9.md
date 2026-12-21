# Mutation testing for P9 convert_quantity (Lecture 10 and 11)

Same idea as in README_p7.md: change the code a little (a mutant), rerun the
tests, a failing test kills the mutant. Mutation score = killed mutants /
total mutants.

Tools: hand-made mutants (one `sed` change at a time, Lecture 10 operators:
relational, arithmetic, logical, constant and statement deletion) checked
with the unittest run below, plus Pynguin from Lab 9/10 with
`--assertion_generation MUTATION_ANALYSIS` (see the "Pynguin" section at
the end). Mutation score follows Lecture 10: killed / (total - equivalent).

    python3 -m unittest discover -s ya148/test -t . -p "test_p9*"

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

## Pynguin (Lab 9/10, `--assertion_generation MUTATION_ANALYSIS`)

    PYNGUIN_DANGER_AWARE=1 PYTHONHASHSEED=0 pynguin --project-path . \
        --output-path pynguin-out/mut/units \
        --module-name stock_control.products.units --algorithm RANDOM \
        --seed 0 --assertion-generation MUTATION_ANALYSIS \
        --maximum-iterations 30 -v

Pynguin 0.48 made 48 mutants of `units.py` and generated 30 tests; its own
assertions killed 4 of them (score 8.3%). The score is low for
the same reason as the Pynguin random tests: without type hints it cannot
build a `Store`, so most generated calls stop at the first attribute
access. The hand-made mutants above are the real check, the Pynguin run
is kept as the tool evidence (raw output in pynguin-out/ is not
committed).
