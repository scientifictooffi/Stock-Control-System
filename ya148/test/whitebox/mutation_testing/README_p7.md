# Mutation testing for P7 calculate_price (Lectures 10 and 11)

## Reproduce the selected mutations

From the repository root run `python -m ya148.test.whitebox.mutation_testing.run 7`.
The runner first runs the story's tests unchanged. Then, one mutant at a
time, it writes the edited source from `mutants.py` into the module file,
runs the tests in a separate Python process and puts the original file
back. A test failure or error kills the mutant.

Measured results for P7 - 9 killed, 2 equivalent, 0 survived.
The score is killed / (total − equivalent). See
[the run log](../../../../docs/evidence/ya148_mutation_results.txt)
for the first detecting test for each kill.

For finite prices in the tested money range, equality at either floor leaves the already penny-rounded price unchanged. M10 and M11 therefore survive as expected.

| # | Mutant | Result |
|---|--------|--------|
| 1 | `quantity <= 0` to `quantity < 0` | killed |
| 2 | `quantity >= 50` to `quantity > 50` | killed |
| 3 | `quantity >= 10` to `quantity > 10` | killed |
| 4 | `price * 0.90` to `price * 0.95` | killed |
| 5 | `price * 0.95` to `price * 0.90` | killed |
| 6 | `offer_start <= day` to `offer_start < day` | killed |
| 7 | `day <= offer_end` to `day < offer_end` | killed |
| 8 | `product.price * 0.75` to `* 0.80` | killed |
| 9 | `round(price, 2)` to `price` | killed |
| 10 | `price < lowest` to `price <= lowest` | equivalent |
| 11 | `price < product.cost` to `price <= product.cost` | equivalent |

## Earlier Pynguin experiment

These historical generator results are separate from the selected mutations above.

    PYNGUIN_DANGER_AWARE=1 PYTHONHASHSEED=0 pynguin --project-path . \
        --output-path pynguin-out/mut/pricing \
        --module-name stock_control.products.pricing --algorithm RANDOM \
        --seed 0 --assertion-generation MUTATION_ANALYSIS \
        --maximum-iterations 30 -v

Pynguin 0.48 made 80 mutants of `pricing.py` and generated 30 tests; its own
assertions killed 0 of them (score 0.0%). Most generated calls stopped before constructing a valid store.
