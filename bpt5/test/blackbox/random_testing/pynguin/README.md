# Pynguin random testing (Lab 9)

Pynguin was run once per module of the movements package with a fixed
seed. Command (module name changed each time):

    PYTHONHASHSEED=0 pynguin --project-path . \
        --module-name stock_control.movements.<module> \
        --output-path pynguin-out/<module> --algorithm RANDOM --seed 0 \
        --assertion-generation NONE --maximum-iterations 30 \
        --constant-seeding False --coverage-metrics BRANCH

| story | module | tests kept | branch coverage |
|-------|--------|------------|-----------------|
| M1 receive_stock | receiving | 6 | 9% |
| M2 issue_stock | issuing | 6 | 4% |
| M3 adjust_stock | adjustments | 1 | 5% |
| M4 transfer_stock | transfers | 30 | 11% |
| M5 reconcile_count | stocktake | 10 | 8% |
| M6 check_expiry | batches | 30 | 24% |
| M7 reserve_stock | reservations | 30 | 6% |
| M8 process_return | returns | 6 | 8% |
| M9 get_movements | history | 30 | 24% |

Coverage is low because the functions have no type hints, so Pynguin
cannot know that the first argument must be a `Store`. It passes random
strings, numbers, sets and bytes instead, and most calls stop at the first
check or at the first attribute access on the store.

The `test_m<n>_<function>_pynguin.py` files here hold all the tests
Pynguin generated, changed from pytest to unittest. Each one asserts the
exception that the call really raises. The raw output in `pynguin-out/`
is not committed. The hand-written `random_testing/test_m*.py` files use
`random` with a fixed seed and a real Store, so they get the real branch
coverage.

Pynguin mutation testing (Lab 10) is in `whitebox/mutation_testing`.
