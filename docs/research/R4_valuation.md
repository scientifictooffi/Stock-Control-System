# R4 value_inventory: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs: M (method), for each product Q (quantity) and
PC (product cost), for each batch BQ (quantity), BC (cost),
BR (received quantity).

value_inventory(store, M) tree (left = True):

D1: M not in (fifo, average)
|-T-> leaf V1: raise "method must be fifo or average"
`-F-> loop over the products (none -> leaf V2: empty list, total 0)
      D2: Q <= 0
      |-T-> leaf V3: value 0
      `-F-> D3: M == fifo
            |-T-> leaf V4: value from _fifo_value
            `-F-> leaf V5: value from _average_value

_batch_cost(batch, product) tree:

D4: BC is None
|-T-> leaf C1: PC
`-F-> leaf C2: BC

_fifo_value(store, product) tree:

D8: batch is for this product (filter before the loop)
|-T-> batch kept
`-F-> batch skipped
loop over the kept batches, newest first, each one gives
min(BQ, left); no decision inside the loop.
After the loop:  left > 0 -> leaf F2: left x PC added
                 left = 0 -> leaf F1: only batch costs

_average_value(store, product) tree:

loop over all batches, D5: batch is for this product
      D6: BR is None -> received = BQ, else received = BR
D7: total_units == 0
|-T-> leaf A1: Q x PC
`-F-> leaf A2: Q x total_cost / total_units

Path conditions and one solution per leaf:
V1: M not valid                      M = "lifo"
V2: M valid & no products            empty store
V3: M valid & Q <= 0                 Q = 0
V4: M = fifo & Q > 0                 hammer store, fifo -> 70
V5: M = average & Q > 0              hammer store, average -> 60
C1: BC is None                       batch without cost -> PC
C2: BC given                         batch cost 7 -> 7
F1: sum(BQ) >= Q                     Q = 10, BQ = 10 -> 70
F2: sum(BQ) < Q                      Q = 15, BQ = 10 at 7 -> 95
A1: no batch for the product         no batches -> 50
A2: batches for the product          hammer store -> 60
D5=F: batch of another product       TLS-0002 batch skipped -> A1, 50
D6=T: BR is None                     BQ = 10 at 8 used -> 80
```

## Concolic testing

```
Start with a concrete input, run it, write down the path condition,
negate the last condition and solve it to get the next input.

It1 input: M = "lifo"
    path: D1=T -> V1            PC: M not valid
    negate: M valid             -> M = "average", empty store
It2 input: M = "average", empty store
    path: D1=F, no products -> V2
    negate: one product         -> Q = 0
It3 input: Q = 0
    path: D1=F D2=T -> V3       PC: Q <= 0
    negate: Q > 0               -> Q = 10, no batches
It4 input: M = "average", Q = 10, no batches
    path: D2=F D3=F D7=T -> A1  PC: Q > 0 & M = average & no batches
    negate D7: batches          -> hammer store
It5 input: M = "average", hammer store
    path: D3=F D5=T D6=F D7=F -> A2   PC: received quantity given
    negate D6: BR is None       -> batch with no received quantity
It6 input: M = "average", Q = 10, batch BQ = 10, BR None, BC None
    path: D6=T D4=T -> C1       PC: BR is None & BC is None
    negate D3: M = fifo         -> hammer store, fifo
It7 input: M = "fifo", hammer store
    path: D3=T D4=F -> V4, C2, F1    PC: sum(BQ) >= Q
    negate: sum(BQ) < Q         -> Q = 15, BQ = 10
It8 input: M = "fifo", Q = 15, one batch BQ = 10 at 7
    path: D3=T -> F2            PC: sum(BQ) < Q
    negate D5: batch for another product
It9 input: M = "average", Q = 10, batch for another product
    path: D5=F D7=T -> A1

All leaves have been run and there is nothing left to negate.
The tests are in aaa192/test/whitebox/concolic_testing/test_r4_value_inventory.py.
```

## Category partition

Specification: `aaa192/test/blackbox/category_partition/r4_value_inventory.tsl`.
Two parameters and one environment, 1 error choice and 1 single choice.
Frames: 1 error + 1 single + (2 methods x 3 batch choices) = 8 frames,
one test per frame in `test_r4_value_inventory.py` in the same package.
