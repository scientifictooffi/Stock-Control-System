# Mutation testing for P7 calculate_price (Lecture 10 and 11)

Coverage only says a line ran, not that the result was checked. Mutation
testing changes the code a little (a mutant, for example `>=` to `>`) and
reruns the tests. A test that fails kills the mutant. Mutation score =
killed mutants / total mutants.

Tools: hand-made mutants (one `sed` change at a time, Lecture 10 operators:
relational, arithmetic, logical, constant and statement deletion) checked
with the unittest run below, plus Pynguin from Lab 9/10 with
`--assertion_generation MUTATION_ANALYSIS` (see the "Pynguin" section at
the end). Mutation score follows Lecture 10: killed / (total - equivalent).

    python3 -m unittest discover -s ya148/test -t . -p "test_p7*"

Expected result: the P7 tests kill every mutant except the equivalent ones,
for example `price < lowest` to `price <= lowest`, which gives the same
price because the value is equal on the boundary.

Checked by hand (one sed change at a time, then the P7 tests, then
pricing.py was restored): 11 mutants, 9 killed, 2 equivalent.
Mutation score = 9 / (11 - 2) = 100%. One test per mutant is in
test_p7_calculate_price.py in this folder.

| # | Mutant | Result |
|---|--------|--------|
| 1 | `quantity <= 0` to `quantity < 0` | killed (quantity 0 is accepted) |
| 2 | `quantity >= 50` to `quantity > 50` | killed (50 items get 5% not 10%) |
| 3 | `quantity >= 10` to `quantity > 10` | killed (10 items get no discount) |
| 4 | `price * 0.90` to `price * 0.95` | killed |
| 5 | `price * 0.95` to `price * 0.90` | killed |
| 6 | `offer_start <= day` to `offer_start < day` | killed (offer on its first day) |
| 7 | `day <= offer_end` to `day < offer_end` | killed (offer on its last day) |
| 8 | `product.price * 0.75` to `* 0.80` | killed (cap moves from 7.5 to 8.0) |
| 9 | `round(price, 2)` to `price` | killed (9.5285 instead of 9.53) |
| 10 | `price < lowest` to `price <= lowest` | equivalent (same value on the boundary) |
| 11 | `price < product.cost` to `price <= product.cost` | equivalent (same value on the boundary) |

## Pynguin (Lab 9/10, `--assertion_generation MUTATION_ANALYSIS`)

    PYNGUIN_DANGER_AWARE=1 PYTHONHASHSEED=0 pynguin --project-path . \
        --output-path pynguin-out/mut/pricing \
        --module-name stock_control.products.pricing --algorithm RANDOM \
        --seed 0 --assertion-generation MUTATION_ANALYSIS \
        --maximum-iterations 30 -v

Pynguin 0.48 made 80 mutants of `pricing.py` and generated 30 tests; its own
assertions killed 0 of them (score 0.0%). The score is low for
the same reason as the Pynguin random tests: without type hints it cannot
build a `Store`, so most generated calls stop at the first attribute
access. The hand-made mutants above are the real check, the Pynguin run
is kept as the tool evidence (raw output in pynguin-out/ is not
committed).
