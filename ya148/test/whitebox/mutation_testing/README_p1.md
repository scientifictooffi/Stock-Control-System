# Mutation testing for P1 add_product (Lecture 10 and 11)

Same idea as in README_p7.md: change the code a little (a mutant), rerun the
tests, a failing test kills the mutant. Mutation score = killed mutants /
total mutants.

Tools: hand-made mutants (one `sed` change at a time, Lecture 10 operators:
relational, arithmetic, logical, constant and statement deletion) checked
with the unittest run below, plus Pynguin from Lab 9/10 with
`--assertion_generation MUTATION_ANALYSIS` (see the "Pynguin" section at
the end). Mutation score follows Lecture 10: killed / (total - equivalent).

    python3 -m unittest discover -s ya148/test -t . -p "test_p1*"

Expected result: the P1 tests kill every mutant except the equivalent one in the SKU pattern. `re.match` already anchors at the start of the string, so removing `^` from `SKU_PATTERN` changes nothing.

Checked by hand (one sed change at a time, then the P1 tests, then the
file was restored): 13 mutants, 12 killed, 1 survived and it is equivalent. Mutation score 12/13. Afterwards
`git diff --stat` shows nothing for catalogue.py. The mutants are in `add_product`.

| # | Mutant | Result |
|---|--------|--------|
| 1 | `not isinstance(sku, str)` to `isinstance(sku, str)` in `_is_valid_sku` | killed (15 tests fail) |
| 2 | `sku in store.products` to `sku not in store.products` | killed (18 tests fail) |
| 3 | `name.strip() == ""` to `name.strip() == " "` | killed (9 tests fail) |
| 4 | `not isinstance(name, str) or` to `and` | killed (9 tests fail) |
| 5 | `price <= 0` to `price < 0` | killed (6 tests fail), price 0 is rejected |
| 6 | `quantity < 0` to `quantity <= 0` | killed (5 tests fail), starting quantity 0 is allowed |
| 7 | `category not in store.categories` to `in` | killed (18 tests fail) |
| 8 | `name=name.strip()` to `name=name` | killed (1 tests fail), padded name |
| 9 | `cost=cost` to `cost=0.0` | killed (1 tests fail) |
| 10 | `quantity=quantity` to `quantity=0` | killed (3 tests fail) |
| 11 | `store.products[sku] = product` to `pass` | killed (6 tests fail) |
| 12 | `[0-9]{4}` to `[0-9]{3}` in `SKU_PATTERN` | killed (14 tests fail) |
| 13 | `^[A-Z]` to `[A-Z]` in `SKU_PATTERN` | survived, equivalent mutant (`match` only looks at the start anyway) |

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
