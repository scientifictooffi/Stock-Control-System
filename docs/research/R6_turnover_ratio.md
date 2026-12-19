# R6 turnover_ratio: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs: S (start date), E (end date), K (sku); store state:
PRODUCTS, Q (current quantity), C (cost); for each movement: MK (sku),
MD (date), MT (type), MQ (quantity).

_check_date(V) tree (left = True):

D1: V is not a date or V is not in YYYY-MM-DD form
|-T-> leaf K1: raise "must be a date in YYYY-MM-DD format"
`-F-> leaf K2: return

_change(M) tree:

D2: MT in (receive, IN, adjust)
|-T-> leaf C1: MQ
`-F-> D3: MT in (issue, expired)
      |-T-> leaf C2: -MQ
      `-F-> leaf C3: 0

turnover_ratio(store, K, S, E) tree:

D1 on S
|-T-> leaf L1: raise (start date)
`-F-> D1 on E
      |-T-> leaf L2: raise (end date)
      `-F-> D4: S > E
            |-T-> leaf L3: raise "start date cannot be after end date"
            `-F-> D5: K not in PRODUCTS
                  |-T-> leaf L4: raise "product does not exist"
                  `-F-> loop over the movements:
                        D6: MK == K (else the movement is skipped)
                        D7: MD > E  -> opening and closing go back by
                                       _change(M)
                        D8: MD >= S -> opening goes back by _change(M)
                                       (else the movement is skipped)
                        D9: MT == issue -> sold += MQ
                        after the loop:
                        D10: average stock value != 0
                        |-F-> leaf L5: turnover and days 'not available'
                        `-T-> D11: ratio != 0
                              |-F-> leaf L6: turnover 0, days
                              |              'not available'
                              `-T-> leaf L7: turnover and days of stock

Path conditions and one solution per leaf:
L1: S not a date                         S = "1 Nov"
L2: S ok & E not a date                  E = "30 Nov"
L3: S, E ok & S > E                      S = 2026-11-30, E = 2026-11-01
L4: S <= E & K not in PRODUCTS           K = "XYZ-9999"
L5: K ok & (opening + closing) x C = 0   Q = 0, no movements
L6: average > 0 & nothing sold           Q = 10, no movements -> 0
L7: average > 0 & something sold         hammer store -> 1.2, 304
C1: MT receive                           receive 4 -> 4
C2: MT issue                             issue 4 -> -4
C3: MT transfer                          transfer in 4 -> 0
Loop decisions, one solution each (Q = 10, C = 1, November):
D6=F: MK != K                            issue of TLS-0002 -> average 10
D7=T: MD > E                             issue 5 on 2026-12-05 -> average 15
D8=F: MD < S                             issue 5 on 2026-10-31 -> average 10
K1 is reached by L1 and L2, K2 by every other leaf.
```

## Concolic testing

```
Start with a concrete input, run it, write down the path condition,
negate the last condition and solve it to get the next input.

It1 input: S = "1 Nov"
    path: D1=T -> L1             PC: S not a date
    negate: S is a date          -> S = 2026-11-01, E = "30 Nov"
It2 input: E = "30 Nov"
    path: D1(S)=F D1(E)=T -> L2  PC: E not a date
    negate: E is a date          -> S = 2026-11-30, E = 2026-11-01
It3 input: S = 2026-11-30, E = 2026-11-01
    path: D4=T -> L3             PC: S > E
    negate: S <= E               -> November, K = "XYZ-9999"
It4 input: K = "XYZ-9999"
    path: D4=F D5=T -> L4        PC: K not in PRODUCTS
    negate: K in PRODUCTS        -> TLS-0001, Q = 0, no movements
It5 input: Q = 0, no movements
    path: D5=F D10=F -> L5       PC: average = 0
    negate: average != 0         -> Q = 10, no movements
It6 input: Q = 10, no movements
    path: D10=T D11=F -> L6      PC: average > 0 & sold = 0
    negate: something sold       -> hammer store
It7 input: hammer store, November
    path: D6=T D7=F D8=T D9=T D10=T D11=T -> L7
    negate D7: movement after E  -> hammer store, E = 2026-11-10
It8 input: hammer store, 1-10 Nov
    path: D7=T (sale on 20 Nov) D11=F -> L6
    negate D6: movement of another product
It9 input: Q = 10, an issue of TLS-0002 in November
    path: D6=F D11=F -> L6
    negate D8: movement before S -> issue 5 on 2026-10-31, and a
                                    transfer out 2 on 2026-12-05
It10 input: Q = 10, C = 5, those two movements, November
    path: D6=T D8=F (October sale skipped); D6=T D7=T with C3 (transfer
          gives 0) -> average 50, D11=F -> L6

All leaves and loop branches of turnover_ratio have been run and there
is nothing left to negate. C1 and C2 are run in It7, C3 in It10.
The tests are in aaa192/test/whitebox/concolic_testing/test_r6_turnover_ratio.py.
```

## Category partition

Specification: `aaa192/test/blackbox/category_partition/r6_turnover_ratio.tsl`.
Two parameters and two environments, 3 error choices and 1 single choice.
Frames: 3 errors + 1 single + (1 x 1 x 1 x 2) = 6 frames, one test per
frame in `test_r6_turnover_ratio.py` in the same package.
