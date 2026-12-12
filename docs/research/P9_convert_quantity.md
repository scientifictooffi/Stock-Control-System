# P9 convert_quantity: symbolic execution and concolic testing

Story: As a trade counter assistant, I want to sell items as singles or by
the box so that I can reduce stock by the correct number of items.

## Symbolic execution

```
Symbolic inputs: SKU, Q (quantity), FROM, TO; store state: B = box_size of
the product (BLT-0001 has B = 12), UNITS = ("each", "box").

D1: SKU not in store.products                 T -> ValueError
D2: B < 1                                     T -> ValueError (box size)
D3: FROM not in UNITS or TO not in UNITS      T -> ValueError (unit)
D4: Q is not an int or Q < 1                  T -> ValueError (quantity)
D5: FROM == TO                                T -> return Q
D6: FROM == "box"                             T -> return Q * B
D7: Q % B != 0                                T -> ValueError (not whole)
                                              F -> return Q // B
```

Decision tree (there is no loop, every check ends the call early):

```
SKU in the store?
  no                          -> ValueError
  yes: box size B >= 1?
    no                        -> ValueError
    yes: both units known?
      no                      -> ValueError
      yes: Q a whole number >= 1?
        no                    -> ValueError
        yes: FROM == TO?
          yes                 -> Q
          no: FROM == box?
            yes               -> Q * B
            no (each -> box): Q divides by B?
              no              -> ValueError
              yes             -> Q // B
```

Path conditions and one input per leaf (BLT-0001, B = 12, ODD-0001, B = 0):

```
  L1  SKU not in store                          NOPE-0001, 1, box, each
  L2  in store & B < 1                          ODD-0001, 1, box, each
  L3  B >= 1 & FROM not in UNITS                BLT-0001, 1, x, each
  L4  B >= 1 & FROM ok & TO not in UNITS        BLT-0001, 1, each, x
  L5  units ok & Q not an int                   BLT-0001, "1", each, box
  L6  units ok & Q int & Q < 1                  BLT-0001, 0, each, box
  L7  Q >= 1 & FROM == TO                       BLT-0001, 1, each, each -> 1
  L8  Q >= 1 & FROM != TO & FROM == box         BLT-0001, 1, box, each -> 12
  L9  FROM == each, TO == box & Q % B != 0      BLT-0001, 1, each, box
  L10 FROM == each, TO == box & Q % B == 0      BLT-0001, 12, each, box -> 1
```

These are the 10 tests in `symbolic_execution/test_p9_convert_quantity.py`.
The path coverage file has 8 paths, because it does not split the two
unit errors and the two quantity errors.

## Concolic testing

```
Iteration 0 (seed): BLT-0001, Q = 5, each -> each
    PC: !D1 & !D2 & !D3 & !D4 & D5                       -> 5
Iteration 1: negate D5          -> FROM = each, TO = box
    PC: ... & !D5 & !D6 & D7  (5 % 12 = 5)               -> ValueError
Iteration 2: negate D7          -> Q = 12 (12 % 12 == 0)   -> 1
Iteration 3: negate !D6         -> FROM = box              -> 60
Iteration 4: negate !D4 (Q < 1) -> Q = 0                   -> ValueError
Iteration 5: negate !D4 (int)   -> Q = 5.5                 -> ValueError
Iteration 6: negate !D3 (TO)    -> TO = lot                -> ValueError
Iteration 7: negate !D3 (FROM)  -> FROM = lot              -> ValueError
Iteration 8: negate !D2         -> B = 0 (ODD-0001)        -> ValueError
Iteration 9: negate !D1         -> new SKU                 -> ValueError
Every decision has been taken both ways.
```

## Condition testing, loop testing and category partition

The compound conditions are `from_unit not in UNITS or to_unit not in
UNITS` and `not isinstance(quantity, int) or quantity < 1`. For `A or B`
the truth table has F F (goes on), T with B not looked at, and F T. The
first one is also tried with both true. The simple conditions are the
unknown sku, `box_size < 1` (0 and a negative number are true, 1 is
false), `from_unit == to_unit`, `from_unit == "box"` and `quantity %
box_size != 0`. All tables are in
`condition_testing/test_p9_convert_quantity.py`.

The function has no loop. Loop testing therefore says so in a comment and
only varies the size of the store (0, 1 and 500 products) and repeats the
call 100 times on one store.

The category partition in `p9_convert_quantity.tsl` has 5 categories.
Product (in the store, not in the store), box size (1, 2 or more, not
set), from unit (each, box, not a unit), to unit (each, box, not a unit)
and quantity (exact multiple, not a multiple, zero or less, not a whole
number). The error choices each give one frame: product not in the store,
box size not set, from unit not a unit, to unit not a unit, quantity zero
or less and quantity not a whole number (6 frames). The other frames are
box size 1 with 2 from units, 2 to units and "exact multiple" (4 frames),
and box size 2 or more with 2 x 2 x 2 quantity choices (8 frames, "not a
multiple" is only used with 2 or more). The expected total is 6 + 4 + 8 =
18 frames.

## Mutation testing

See `ya148/test/whitebox/mutation_testing/README_p9.md`.
