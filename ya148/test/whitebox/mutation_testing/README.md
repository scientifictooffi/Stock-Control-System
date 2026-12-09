# Mutation testing for P7 calculate_price (Lecture 10 and 11)

Coverage only says a line ran, not that the result was checked. Mutation
testing changes the code a little (a mutant, for example `>=` to `>`) and
reruns the tests. A test that fails kills the mutant. Mutation score =
killed mutants / total mutants.

Tool (not installed in the project venv, use a separate one):

    python3 -m venv /tmp/mut && /tmp/mut/bin/pip install mutmut
    # mutmut 2.x, run from the project root
    /tmp/mut/bin/mutmut run --paths-to-mutate stock_control/products/pricing.py \
        --runner "python -m unittest discover -s ya148/test -t . -p test_p7*"
    /tmp/mut/bin/mutmut results

Expected result: the P7 tests kill every mutant except the equivalent ones,
for example `price < lowest` to `price <= lowest`, which gives the same
price because the value is equal on the boundary.

Checked by hand (one sed change at a time, then the P7 tests): 11 mutants,
9 killed, 2 survived and both are equivalent mutants (`<` to `<=` on the
cap and on the cost check).
