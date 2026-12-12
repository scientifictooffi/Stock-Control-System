# R5 abc_classify: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs: A (a_limit), B (b_limit), SALES (yearly sales by SKU);
store state: PRODUCTS, and for each product P (price) and S (units sold,
0 when the SKU is not in SALES). Value of a product = S x P.
BEFORE = value of the products ranked above it, TOTAL = value of all.

abc_classify(store, SALES, A, B) tree (left = True):

D1: A or B is not a number above 0
|-T-> leaf L1: raise "limits must be numbers above 0"
`-F-> D2: A + B > 100
      |-T-> leaf L2: raise "limits cannot add up to more than 100"
      `-F-> loop over the products (by SKU):
            D3: S is not a number 0 or more
            |-T-> leaf L3: raise "sales for ... must be a number 0 or more"
            `-F-> line with value S x P
            the lines are ranked by value, highest first
            loop over the lines:
            D4: value == 0
            |-T-> leaf J1: class C (unused)
            `-F-> D5: BEFORE / TOTAL x 100 < A
                  |-T-> leaf J2: class A
                  `-F-> D6: BEFORE / TOTAL x 100 < A + B
                        |-T-> leaf J3: class B
                        `-F-> leaf J4: class C
            after the loop:
            leaf L4: return the lines (empty list when there are no
            products)

Path conditions and one solution per leaf (tools store: drill 700,
saw 100, tape 10, nut 0, TOTAL 810, A = 80, B = 15 unless written):
L1: A <= 0                               A = 0
L2: A, B ok & A + B > 100                A = 90, B = 11
L3: limits ok & S < 0                    drill S = -1
L4: no products                          empty store -> []
J1: value = 0                            nut -> C
J2: value > 0 & BEFORE < 80%             drill, BEFORE 0% -> A
J3: BEFORE >= 80% & BEFORE < 95%         saw, BEFORE 86.4% -> B
J4: BEFORE >= 95%                        tape, BEFORE 98.8% -> C
```

## Concolic testing

```
Start with a concrete input, run it, write down the path condition,
negate the last condition and solve it to get the next input.

It1 input: A = -80
    path: D1=T -> L1                 PC: A not above 0
    negate: A above 0                -> A = 80, B = 21
It2 input: A = 80, B = 21
    path: D1=F D2=T -> L2            PC: A + B > 100
    negate: A + B <= 100             -> B = 15, saw S = -10
It3 input: saw S = -10
    path: D2=F D3=T -> L3            PC: S < 0
    negate: S >= 0                   -> store with no products
It4 input: no products
    path: D3 not reached -> L4       PC: no products, result []
    negate: one product              -> drill, nothing sold
It5 input: drill, S = 0
    path: D3=F D4=T -> J1            PC: value = 0
    negate: value > 0                -> drill S = 1
It6 input: drill, S = 1
    path: D4=F D5=T -> J2            PC: BEFORE 0% < 80%
    negate: BEFORE >= 80%            -> tools store, needs more products
It7 input: tools store
    path: drill J2, saw D5=F D6=T -> J3, tape D6=F -> J4, nut J1

All leaves have been run and there is nothing left to negate.
The tests are in aaa192/test/whitebox/concolic_testing/test_r5_abc_classify.py.
```

## Category partition

Specification:
`aaa192/test/blackbox/category_partition/r5_abc_classify.tsl`.
Two parameters and one environment, 3 error choices and 2 single choices.
Frames: 3 errors + 2 singles + (2 x 1 x 1) = 7 frames, one test per
frame in `test_r5_abc_classify.py` in the same package.
