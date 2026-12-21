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

Decision tree (D3 x bulk x D6 x D7 after D1 and D2 passed):
  offer? no  -> bulk 0 / 5 / 10 -> cap never hit (max 10% off) -> cost?
  offer? yes -> bulk 0 / 5 / 10 -> cap? -> cost?
2 early exits + 17 feasible leaves (24 combinations, 7 impossible).

Path conditions and one input per leaf (list price P = 10, DAY inside
START..END when an offer is used; BLT-0001 C=4, NUT-0001 C=9.8,
BOX-0001 C=8):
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
```

An offer that is outside its dates (DAY < START or DAY > END) takes the
no-offer side of D3, so it follows L3 to L7 with the list price.

## Concolic testing

```
Iteration 0 (seed): BLT-0001, QTY=5, no offer
    observed PC: !D1 & !D2 & !D3 & QTY<50 & QTY<10 & !D6 & !D7 -> 10.0
Iteration 1: negate QTY<10 -> QTY=10                     -> 9.5
    (negating D7 alone is infeasible here: with no offer and QTY<10 the
    price is P >= C, so D7 cannot be true)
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
offer, (T,F,T) before the start and (T,T,F) after the end. (T,F,F) cannot
happen while start <= end, so four rows give full condition coverage. The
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
`ya148/test/whitebox/mutation_testing/README.md`.
