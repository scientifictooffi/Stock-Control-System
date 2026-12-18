# Pynguin random testing (Lab 9)

Pynguin 0.48 was run once per module of the products package, with a
60 second budget and a fixed seed. Command (module name changed each
time, output in `pynguin-out/<module>`):

    pynguin --project-path . --module-name stock_control.products.<module> \
        --output-path pynguin-out/<module> --algorithm RANDOM --seed 0 \
        --assertion-generation NONE --coverage-metrics BRANCH \
        --maximum-search-time 60

| module | generated tests | branch coverage |
|--------|-----------------|-----------------|
| catalogue | 4698 | 5.4% |
| search | 4002 | 39.3% |
| categories | 4720 | 4.7% |
| levels | 5347 | 7.7% |
| pricing | 4723 | 5.3% |
| importer | 2870 | 29.4% |
| units | 5775 | 5.3% |

Coverage is low because the functions have no type hints, so Pynguin
cannot know that the first argument must be a `Store` and cannot build
one. It passes random strings, numbers, sets and bytes instead, and
almost every call fails at the first attribute access on the store.

The `test_<module>_pynguin.py` files here hold 7 of the generated calls
per module, copied by hand into unittest (long strings shortened), each
asserting the exception that the call really raises. The raw output in
`pynguin-out/` is not committed. The hand-written `random_testing/test_p*.py`
files use `random` with a fixed seed and a real Store, so they get the real
branch coverage.
