# Mutation testing for P8 import_products (Lecture 10 and 11)

Same idea as in README_p7.md: change the code a little (a mutant), rerun the
tests, a failing test kills the mutant. Mutation score = killed mutants /
total mutants.

Tools: hand-made mutants (one `sed` change at a time, Lecture 10 operators:
relational, arithmetic, logical, constant and statement deletion) checked
with the unittest run below, plus Pynguin from Lab 9/10 with
`--assertion_generation MUTATION_ANALYSIS` (see the "Pynguin" section at
the end). Mutation score follows Lecture 10: killed / (total - equivalent).

    python3 -m unittest discover -s ya148/test -t . -p "test_p8*"

Expected result: the P8 tests kill every mutant except the equivalent ones,
for example removing `newline=""` or `encoding="utf-8"` from `open`, which
changes nothing for the small ASCII files in the tests.

Checked by hand (one sed change at a time, then the P8 tests, then the file
was restored): 12 mutants, 10 killed, 2 survived and both are equivalent.

| # | Mutant | Result |
|---|--------|--------|
| 1 | `heading not in names` to `heading in names` | killed |
| 2 | delete `continue` after the skip | killed |
| 3 | `except (ValueError, TypeError)` to `except ValueError` | killed (short row) |
| 4 | `int(row["quantity"])` to `float(row["quantity"])` | killed (1.5 is accepted) |
| 5 | `cost = 0.0` to `cost = 1.0` | killed |
| 6 | `rejected += 1` to `rejected += 0` | killed |
| 7 | `reader.fieldnames or []` to `reader.fieldnames` | killed (empty file) |
| 8 | `row.get("cost")` to `row["cost"]` | killed (no cost column) |
| 9 | `float(row["cost"])` to `row["cost"]` | killed |
| 10 | `skipped += 1` to `added += 1` | killed |
| 11 | remove `newline=""` | survived, equivalent |
| 12 | remove `encoding="utf-8"` | survived, equivalent |

## Pynguin (Lab 9/10, `--assertion_generation MUTATION_ANALYSIS`)

    PYNGUIN_DANGER_AWARE=1 PYTHONHASHSEED=0 pynguin --project-path . \
        --output-path pynguin-out/mut/importer \
        --module-name stock_control.products.importer --algorithm RANDOM \
        --seed 0 --assertion-generation MUTATION_ANALYSIS \
        --maximum-iterations 30 -v

Pynguin 0.48 made 73 mutants of `importer.py` and generated 30 tests; its own
assertions killed 13 of them (score 17.8%). The score is low for
the same reason as the Pynguin random tests: without type hints it cannot
build a `Store`, so most generated calls stop at the first attribute
access. The hand-made mutants above are the real check, the Pynguin run
is kept as the tool evidence (raw output in pynguin-out/ is not
committed).
