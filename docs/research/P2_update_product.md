# P2 update_product: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs: SKU, CHANGES (map FIELD -> VALUE);
store state: PRODUCTS, CATS, MOVEMENTS, PURCHASE_ORDERS.

update_product
  D1: SKU not in PRODUCTS
   |-T-> leaf L1: raise
   `-F-> D2: PRODUCTS[SKU].status == "archived"
          |-T-> leaf L2: raise
          `-F-> D3: CHANGES is empty
                 |-T-> leaf L3: raise
                 `-F-> for each (FIELD, VALUE) in CHANGES:
                        D4: FIELD not in EDITABLE_FIELDS
                         |-T-> leaf L4: raise
                         `-F-> _check_change (below)
                       after loop: apply values, rename key if FIELD "sku",
                       leaf L17: return product

_check_change(FIELD, VALUE)
  D5: FIELD == "sku"
   |-T-> D6: history(SKU)            T -> L5 raise
   |      `-F-> D6b: open_order(SKU) T -> L5b raise
   |             `-F-> D7: not valid(VALUE) T -> L6 raise
   |                    `-F-> D8: VALUE in PRODUCTS  T -> L7 raise, F -> L8 ok
   `-F-> D9: FIELD == "name"
          |-T-> D10: not str or strip(VALUE)==""  T -> L9 raise, F -> L10 ok
          `-F-> D11: FIELD == "category"
                 |-T-> D12: VALUE not in CATS     T -> L11 raise, F -> L12 ok
                 `-F-> D13: FIELD == "price"
                        |-T-> D14: VALUE <= 0     T -> L13 raise, F -> L14 ok
                        `-F-> (FIELD == "cost")
                               D15: VALUE < 0     T -> L15 raise, F -> L16 ok

Path conditions (PC) and one solution per leaf (one change per call):
  L1:  SKU not in PRODUCTS                          SKU="NOP-0000"
  L2:  SKU in PRODUCTS & archived                   SKU="OLD-0001"
  L3:  exists & active & CHANGES == {}              CHANGES={}
  L4:  ... & FIELD not editable                     FIELD="box_size"
  L5:  ... & FIELD="sku" & history(SKU)             SKU="PIP-0001"
  L5b: ... & FIELD="sku" & !history & open_order   TAP-0001 on sent PO-1
  L6:  ... & !history & !open_order & !valid(VALUE) VALUE="TAP-1"
  L7:  ... & valid & VALUE in PRODUCTS              VALUE="PIP-0001"
  L8:  ... & valid & VALUE not in PRODUCTS          VALUE="TAP-0003"
  L9:  ... & FIELD="name" & strip(VALUE)==""        VALUE="\t"
  L10: ... & FIELD="name" & strip(VALUE)!=""        VALUE="N"
  L11: ... & FIELD="category" & VALUE not in CATS   VALUE="Z"
  L12: ... & FIELD="category" & VALUE in CATS       VALUE="Tools"
  L13: ... & FIELD="price" & VALUE <= 0             VALUE=-3
  L14: ... & FIELD="price" & VALUE > 0              VALUE=3
  L15: ... & FIELD="cost" & VALUE < 0               VALUE=-3
  L16: ... & FIELD="cost" & VALUE >= 0              VALUE=0
The loop is unrolled once for the tree; path 17 in the path-coverage
tests runs it twice (second change fails, first is not applied).
```

## Concolic testing

```
Concolic = concrete + symbolic. Start from one concrete input, record
the path condition that was followed, negate the last unexplored
decision, solve for a new concrete input, repeat.

Iteration 0 (seed): SKU="TAP-0001", CHANGES={"price": 9.0}
  observed PC: !D1 & !D2 & !D3 & !D4 & !D5 & !D9 & !D11 & D13 & !D14
  -> success (L14)
Iteration 1:  negate D14 -> VALUE <= 0            => price 0.0      (L13)
Iteration 2:  negate D13 -> FIELD != "price"      => {"cost": 1.0}  (L16)
Iteration 3:  negate D15 -> VALUE < 0             => cost -1.0      (L15)
Iteration 4:  negate D11 -> FIELD == "category"   => "Tools"        (L12)
Iteration 5:  negate D12 -> VALUE not in CATS     => "Zoo"          (L11)
Iteration 6:  negate D9  -> FIELD == "name"       => "Tap"          (L10)
Iteration 7:  negate D10 -> strip(VALUE) == ""    => ""             (L9)
Iteration 8:  negate D5  -> FIELD == "sku"        => "TAP-0002"     (L8)
Iteration 8b: keep 8, negate !D6b by adding PO-1 for TAP-0001      (L5b)
Iteration 9:  negate D8  -> VALUE in PRODUCTS     => "PIP-0001"     (L7)
Iteration 10: negate D7  -> !valid(VALUE)         => "TAP0002"      (L6)
Iteration 11: negate D6  -> history(SKU)          => SKU="PIP-0001" (L5)
Iteration 12: negate D4  -> FIELD not editable    => {"owner": "x"} (L4)
Iteration 13: negate D3  -> CHANGES empty         => {}             (L3)
Iteration 14: negate D2  -> archived              => SKU="OLD-0001" (L2)
Iteration 15: negate D1  -> SKU not in PRODUCTS   => "NOP-0000"     (L1)
These 17 inputs cover the single-field outcomes of the tree. Each
successful check continues to L17. A separate two-field path test
verifies that a blocked rename leaves the earlier name edit unapplied.
```

## Helper: _has_stock_history

```
Symbolic inputs: SKU; store state: MOVEMENTS.

_has_stock_history(SKU)  (any() loop over MOVEMENTS, unrolled once)
  D1: MOVEMENTS is empty
   |-T-> leaf L1: return False
   `-F-> D2: MOVEMENTS[0].sku == SKU
          |-T-> leaf L2: return True
          `-F-> leaf L3: loop ends, return False

Path conditions (PC) and one solution per leaf:
  L1: MOVEMENTS empty                          SKU="PIP-0001" -> False
  L2: MOVEMENTS[0].sku == SKU                  SKU="PIP-0001" -> True
  L3: MOVEMENTS non-empty & no sku == SKU      SKU="TAP-0001" -> False
```

Concolic run:

```
Iteration 0 (seed): SKU="PIP-0001", one movement for PIP-0001 -> True
  observed PC: !D1 & D2
Iteration 1: negate D2 (sku equals)    => SKU="TAP-0001"      -> False
Iteration 2: negate !D1 (non-empty)    => no movements        -> False
Every decision has been taken both ways (3 leaves, 3 inputs).
```

## Helper: _check_change

```
Symbolic inputs: FIELD, VALUE, product (SKU0); store state: PRODUCTS,
CATEGORIES, MOVEMENTS, PURCHASE_ORDERS.

_check_change(product, FIELD, VALUE)
  D1: FIELD == "sku"
   |-T-> D2: history(SKU0)           T -> leaf L1: raise
   |      `-F-> D2b: open_order(SKU0) T -> leaf L1b: raise
   |             `-F-> D3: !valid(VALUE) T -> leaf L2: raise
   |                    `-F-> D4: VALUE in PRODUCTS
   |                           |-T-> leaf L3: raise
   |                           `-F-> leaf L4: return VALUE
   `-F-> D5: FIELD == "name"
          |-T-> D6: not str or strip(VALUE) == ""
          |      |-T-> leaf L5: raise
          |      `-F-> leaf L6: return strip(VALUE)
          `-F-> D7: FIELD == "category"
                 |-T-> D8: VALUE not in CATEGORIES
                 |      |-T-> leaf L7: raise
                 |      `-F-> leaf L8: return VALUE
                 `-F-> D9: FIELD == "price"
                        |-T-> D10: VALUE <= 0
                        |      |-T-> leaf L9: raise
                        |      `-F-> leaf L10: return VALUE
                        `-F-> D11: VALUE < 0   (field is "cost")
                               |-T-> leaf L11: raise
                               `-F-> leaf L12: return VALUE

D2, D2b and D3 call _has_stock_history, _is_on_open_order (P3) and
_is_valid_sku (P1). L2–L4 require no open order. A sent order with a
matching line makes D2b true even before the first receipt.

Path conditions (PC) and one solution per leaf (TAP-0001 has no history,
PIP-0001 has):
  L1:  FIELD=="sku" & history(SKU0)                  PIP-0001, "NEW-0001"
  L1b: FIELD=="sku" & !history & open_order          TAP-0001 on sent PO-1
  L2:  FIELD=="sku" & !history & !valid(VALUE)       TAP-0001, "tap2"
  L3:  FIELD=="sku" & !history & valid & in PRODUCTS TAP-0001, "PIP-0001"
  L4:  FIELD=="sku" & !history & valid & not in      TAP-0001, "NEW-0001"
  L5:  FIELD=="name" & strip(VALUE)==""              "   "
  L6:  FIELD=="name" & strip(VALUE)!=""              " Tap " -> "Tap"
  L7:  FIELD=="category" & VALUE not in CATEGORIES   "Garden"
  L8:  FIELD=="category" & VALUE in CATEGORIES       "Tools"
  L9:  FIELD=="price" & VALUE <= 0                   0
  L10: FIELD=="price" & VALUE > 0                    9.0
  L11: FIELD=="cost" & VALUE < 0                     -1.0
  L12: FIELD=="cost" & VALUE >= 0                    0
```

Concolic run:

```
Iteration 0 (seed): FIELD="cost", VALUE=1.0 -> 1.0     (L12)
  observed PC: !D1 & !D5 & !D7 & !D9 & !D11
Iteration 1: negate D11 -> VALUE=-1.0                  => raise (L11)
Iteration 2: negate D9  -> FIELD="price", VALUE=9.0    => 9.0   (L10)
Iteration 3: negate D10 -> VALUE=0                     => raise (L9)
Iteration 4: negate D7  -> FIELD="category", "Tools"   => "Tools" (L8)
Iteration 5: negate D8  -> VALUE="Garden"              => raise (L7)
Iteration 6: negate D5  -> FIELD="name", " Tap "       => "Tap" (L6)
Iteration 7: negate D6  -> VALUE="  "                  => raise (L5)
Iteration 8: negate D1  -> FIELD="sku", "NEW-0001"     => value (L4)
Iteration 8b: keep 8, negate !D2b by adding PO-1        => raise (L1b)
Iteration 9: negate D4  -> VALUE="PIP-0001"            => raise (L3)
Iteration 10: negate D3 -> VALUE="tap2"                => raise (L2)
Iteration 11: negate D2 -> product PIP-0001            => raise (L1)
The 13 inputs include both outcomes of D2b with history held false.
```
