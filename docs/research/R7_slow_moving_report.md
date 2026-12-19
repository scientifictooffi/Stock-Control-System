# R7 slow_moving_report: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs: T (today), D (days), N (slow limit); store state:
PRODUCTS and the status ST of each one; for each movement: MK (sku),
MT (type), MQ (quantity), MD (date). AGE = T - MD in days.
SOLD = units sold in the last D days.

_check_date(V) tree (left = True):

D1: V is not a date or V is not in YYYY-MM-DD form
|-T-> leaf K1: raise "must be a date in YYYY-MM-DD format"
`-F-> leaf K2: return the date

slow_moving_report(store, T, D, N) tree:

D1 on T
|-T-> leaf L1: raise (today)
`-F-> D2: D or N is not a whole number above 0
      |-T-> leaf L2: raise "limits must be whole numbers above 0"
      `-F-> loop over the products (by SKU):
            D3: ST == archived
            |-T-> leaf J1: product skipped
            `-F-> loop over the movements:
                  D4: MK == SKU and MT == issue
                  |-F-> leaf M1: movement skipped
                  `-T-> D5: 0 <= AGE < D
                        |-F-> leaf M2: sale not counted
                        `-T-> leaf M3: SOLD += MQ
                  after the movements:
                  D6: SOLD == 0
                  |-T-> leaf S1: not moving
                  `-F-> D7: SOLD < N
                        |-T-> leaf S2: slow
                        `-F-> leaf S3: active
            after the products:
            leaf L3: return the lines (empty list when there are no
            products)

Path conditions and one solution per leaf (T = 2026-12-11, D = 90,
N = 5, one product TLS-0001 unless written):
L1: T not a date                         T = "11/12/2026"
L2: T ok & D <= 0                        D = 0
L3: no products                          empty store -> []
J1: ST = archived                        archived -> []
M1: MK != SKU or MT != issue             receive 5 today -> not moving
M2: issue & (AGE < 0 or AGE >= D)        sale on 2026-09-12 (AGE 90)
M3: issue & 0 <= AGE < D                 sale of 5 on 2026-09-13 (AGE 89)
S1: SOLD = 0                             no sales -> not moving
S2: 0 < SOLD < N                         4 sold today -> slow
S3: SOLD >= N                            5 sold today -> active
K1 is reached by L1, K2 by every other leaf.
```

## Concolic testing

```
Start with a concrete input, run it, write down the path condition,
negate the last condition and solve it to get the next input.

It1 input: T = "11 Dec"
    path: D1=T -> L1                 PC: T not a date
    negate: T a date                 -> T = 2026-12-11, D = -1
It2 input: D = -1
    path: D1=F D2=T -> L2            PC: D not above 0
    negate: D above 0                -> D = 90, no products
It3 input: no products
    path: D2=F -> L3                 result []
    negate: one product              -> TLS-0001 archived
It4 input: TLS-0001 archived
    path: D3=T -> J1                 result []
    negate: not archived             -> TLS-0001, no movements
It5 input: TLS-0001, no movements
    path: D3=F D6=T -> S1            PC: SOLD = 0
    negate: a sale                   -> 3 sold on 2026-06-01
It6 input: 3 sold on 2026-06-01 (AGE 193)
    path: D4=T D5=F -> M2, S1        PC: AGE >= D
    negate: AGE < D                  -> 3 sold on 2026-12-01
It7 input: 3 sold on 2026-12-01 (AGE 10)
    path: D5=T -> M3, D6=F D7=T -> S2   PC: 0 < SOLD < N
    negate: SOLD >= N                -> 10 sold on 2026-12-01
It8 input: 10 sold on 2026-12-01
    path: M3, D7=F -> S3
    negate D4: the movement is not a sale -> 10 received on 2026-12-01
It9 input: 10 received on 2026-12-01
    path: D4=F -> M1, D6=T -> S1     result "not moving"

All leaves of slow_moving_report have been run and there is nothing
left to negate.
The tests are in
aaa192/test/whitebox/concolic_testing/test_r7_slow_moving_report.py.
```

## Category partition

Specification:
`aaa192/test/blackbox/category_partition/r7_slow_moving_report.tsl`.
Two parameters and two environments, 2 error choices and 1 single choice.
Frames: 2 errors + 1 single + (1 x 2 x 3 x 1) = 9 frames, one test per
frame in `test_r7_slow_moving_report.py` in the same package.
