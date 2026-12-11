# Mutation testing for P8 import_products (Lecture 10 and 11)

Same idea as in README.md: change the code a little (a mutant), rerun the
tests, a failing test kills the mutant. Mutation score = killed mutants /
total mutants.

Tool (not installed in the project venv, use a separate one):

    python3 -m venv /tmp/mut && /tmp/mut/bin/pip install mutmut
    # mutmut 2.x, run from the project root
    /tmp/mut/bin/mutmut run --paths-to-mutate stock_control/products/importer.py \
        --runner "python -m unittest discover -s ya148/test -t . -p test_p8*"
    /tmp/mut/bin/mutmut results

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
