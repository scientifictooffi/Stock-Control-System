# P7 helper functions: symbolic execution and concolic testing

The price rules are in `P7_calculate_price.md`. This file covers the
private helper in `stock_control/products/pricing.py`.

## Helper: _round_up_to_penny

```
Symbolic input: V (a float, a price or a cost).

_round_up_to_penny(V)
  return ceil(round(V * 100, 6)) / 100

The helper has no if and no loop. There is one leaf, L1, and its path
condition is "true" (every V takes it).

  L1: true     V=7.5225  -> round(752.25, 6) = 752.25 -> ceil 753 -> 7.53
```

The branching is inside the two library calls. The tests therefore take
one value from each class of V * 100, all on the same path L1:

```
  V * 100 is not whole      V=7.5225              -> 7.53
  V * 100 is whole          V=5.0                 -> 5.0
  float noise above whole   V=7.000000000000001   -> 7.0
    (V * 100 = 700.0000000000001, round(.., 6) removes the noise so
     ceil does not push the answer up to 7.01)
```

Concolic run:

```
Iteration 0 (seed): V=7.5225 -> 7.53   observed PC: true
  There is no decision of our own to negate. The two library decisions
  are negated instead.
Iteration 1: negate "V*100 has a fraction" => V=5.0                -> 5.0
Iteration 2: negate "no float noise"       => V=7.000000000000001  -> 7.0
No other path exists (1 leaf, 3 inputs).
```
