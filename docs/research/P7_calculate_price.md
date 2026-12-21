# P7 calculate_price: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs: SKU, QTY, OFFER, START, END, DAY; store state: PRODUCTS,
list price P and cost C of the product.

D1: SKU not in PRODUCTS                   T -> L1 raise ValueError
D2: QTY <= 0                              T -> L2 raise ValueError
D3: OFFER given and START <= DAY <= END   T -> price = OFFER, F -> price = P
D4: QTY >= 50                             T -> price * 0.90
    else D5: QTY >= 10                    T -> price * 0.95
    price = round(price, 2)
D6: price < 0.75 * P                      T -> price = ceil_penny(0.75 * P)
D7: price < C                             T -> price = ceil_penny(C)
    return price
(ceil_penny rounds up to the next penny, so a floor such as 7.5225 or a
cost such as 9.804 is kept after rounding; with two-decimal inputs it is
the same value as before.)

Decision tree for valid dates and list price P = 10.00.
R = round(base * multiplier, 2). Base is the live offer or P.
D1 unknown SKU?
  yes -> L1
  no  -> D2 quantity <= 0?
          yes -> L2
          no  -> D3 live offer?
                  no  -> D4/D5 quantity band -> D6 false -> D7
                  yes -> D4/D5 quantity band -> D6 either way -> D7

Each column below follows a distinct suffix of the tree.
D6 compares R with 7.50. D7 compares max(R, 7.50) with cost C.

D3     D4 D5  multiplier   D6=F,D7=F  D6=F,D7=T  D6=T,D7=F  D6=T,D7=T
false  F  F      1.00         L3         L20          -          -
false  F  T      0.95         L4         L6           -          -
false  T  -      0.90         L5         L7           -          -
true   F  F      1.00         L8         L11          L14        L17
true   F  T      0.95         L9         L12          L15        L18
true   T  -      0.90         L10        L13          L16        L19

Without an offer R is at least 9.00 for this P, so D6 cannot fire.
The two early exits and the 18 reachable suffixes give 20 paths in
this model. Each row assumes QTY > 0 and a known SKU.

Path conditions and one input per leaf (list price P = 10, DAY inside
START..END when an offer is used; BLT-0001 C=4, NUT-0001 C=9.8,
BOX-0001 C=8, except that L20 raises BLT cost to 10.25):
  L1  SKU not in PRODUCTS                          NOPE
  L2  QTY <= 0                                     BLT, QTY=0
  L3  no offer, QTY<10, price>=C                   BLT, 1          -> 10.0
  L4  no offer, 10<=QTY<50, price>=C               BLT, 10         -> 9.5
  L5  no offer, QTY>=50, price>=C                  BLT, 50         -> 9.0
  L6  no offer, 10<=QTY<50, 0.95P < C              NUT, 10         -> 9.8
  L7  no offer, QTY>=50, 0.9P < C                  NUT, 50         -> 9.8
  L8  offer, QTY<10, OFFER>=0.75P, OFFER>=C        BLT, 1, 8.0     -> 8.0
  L9  offer, 10<=QTY<50, 0.95*OFFER>=0.75P         BLT, 10, 8.0    -> 7.6
  L10 offer, QTY>=50, 0.9*OFFER>=0.75P             BLT, 50, 9.0    -> 8.1
  L11 offer, QTY<10, OFFER < C                     NUT, 1, 8.0     -> 9.8
  L12 offer, 10<=QTY<50, 0.95*OFFER < C            NUT, 10, 8.0    -> 9.8
  L13 offer, QTY>=50, 0.75P <= 0.9*OFFER < C       NUT, 50, 9.0    -> 9.8
  L14 offer, QTY<10, OFFER < 0.75P, 0.75P >= C     BLT, 1, 7.0     -> 7.5
  L15 offer, 10<=QTY<50, 0.95*OFFER < 0.75P        BLT, 10, 7.6    -> 7.5
  L16 offer, QTY>=50, 0.9*OFFER < 0.75P            BLT, 50, 8.0    -> 7.5
  L17 offer, QTY<10, OFFER < 0.75P, 0.75P < C      BOX, 1, 7.0     -> 8.0
  L18 offer, 10<=QTY<50, 0.95*OFFER < 0.75P < C    BOX, 10, 7.6    -> 8.0
  L19 offer, QTY>=50, 0.9*OFFER < 0.75P < C        BOX, 50, 8.0    -> 8.0
  L20 no offer, QTY<10, P<C                        BLT, 5, C=10.25 -> 10.25
```

An offer that is outside its dates (DAY < START or DAY > END) takes the
no-offer side of D3, so it takes the list-price path for the selected quantity and cost.

## Concolic testing

```
Iteration 0 (seed): BLT-0001, QTY=5, no offer
    observed PC: !D1 & !D2 & !D3 & QTY<50 & QTY<10 & !D6 & !D7 -> 10.0
Iteration 0b: keep the seed through !D6, negate !D7 by setting C=10.25.
    The catalogue permits C>P. At QTY=5 the price becomes 10.25 (L20).
Iteration 1: return to seed, negate QTY<10 -> QTY=10 -> 9.5
Iteration 2: negate D7 (QTY=10 kept) -> NUT-0001 (C=9.8), 9.5 < 9.8 -> 9.8
Iteration 3: negate QTY<50 -> QTY=50                     -> 9.0
Iteration 4: negate D3 (offer branch) -> OFFER=8.0 inside dates, QTY=5 -> 8.0
Iteration 5: negate D6 -> need price < 0.75P -> OFFER=7.0, QTY=5 -> 7.5
Iteration 6: negate the date part of D3 -> DAY after END -> 10.0
Iteration 7: negate D2 -> QTY=0                          -> ValueError
Iteration 8: negate D1 -> SKU="NOPE"                     -> ValueError
All 7 decisions have been taken both ways.
```

## Condition testing, loop testing and category partition

The offer condition is `offer_price is not None and start <= today <= end`,
three simple conditions A (offer given), B (start <= today) and C
(today <= end). The truth table needs (T,T,T) for the offer, (F,-,-) for no
offer, (T,F,-) before the start and (T,T,F) after the end. A dash marks a skipped
comparison. Invalid date strings in the skipped positions verify that
Python never tries to parse them. The
quantity, cap and cost comparisons are tested on both sides of their
boundary (9/10, 49/50, 7.4/7.5, below and equal to cost). The function has
no loop, so loop testing only varies the size of the store (0, 1 and many
products) to show that the lookup works and nothing else changes. The
category partition in `p7_calculate_price.tsl` has 3 categories. The error
choices (unknown sku, zero quantity, negative quantity) give 3 frames. The
other choices give 2 products x 3 quantity bands x 3 offers = 18 frames, so
21 frames in total.

## Mutation testing

Lectures 10 and 11 also cover mutation testing, see
`ya148/test/whitebox/mutation_testing/README_p7.md`.
