# P8 import_products: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs: PATH, the file text (HEADS = heading line, ROWS = the
data rows, each with SKU, NAME, CAT, PRICE, QTY, COST); store state:
STORE (existing SKUs) and the categories.

D0: open(PATH) fails                       T -> FileNotFoundError
D1: HEADS has no first line                T -> names = [], D2 is true
D2: some of the 5 headings not in HEADS    T -> ValueError
Loop L: for each row in ROWS (0, 1, 2 or many turns)
  D3: SKU in STORE                         T -> skipped += 1, next row
  D4: COST given (non-empty)               T -> float(COST), may fail
  D5: float(PRICE), int(QTY) and add_product(...) all succeed
                                           T -> added += 1
                                           F -> rejected += 1
  add_product has its own rules (P1): SKU format, name, price > 0,
  quantity >= 0, category exists
return {"added", "skipped", "rejected"}
```

Decision tree (after the file opened and the headings are right):

```
rows in file?
  none                                  -> 0 0 0
  one or more, for every row:
     SKU in store or earlier in file?   -> skipped
     else cost given and not a number?  -> rejected
     else price/quantity not a number,
          row too short, or a P1 rule
          fails (sku, name, price, qty,
          category)                     -> rejected
     else                               -> added
```

The loop is unrolled for 0, 1 and 2 rows. The second row depends on the
first one: an added row puts its SKU in the store, so the same SKU on a
second row is skipped. A rejected row stores nothing, so the same SKU on
the second row is checked again.

Path conditions and one input per leaf (store has EXS-0001, category
Hardware, HEAD = sku,name,category,price,quantity):

```
  L1  D0                                         missing file
  L2  !D0 & D1 (D2 true)                         empty file -> ValueError
  L3  !D0 & !D1 & D2                             HEAD without quantity
  L4  all headings, no row                       HEAD only -> 0 0 0
  L5  row, SKU == EXS-0001                       skipped
  L6  SKU new, COST = abc                        rejected
  L7  SKU new, PRICE = abc                       rejected
  L8  SKU new, QTY = ten                         rejected
  L9  SKU new, row has only 4 fields             rejected (TypeError)
  L10 SKU = nope (format)                        rejected
  L11 NAME blank                                 rejected
  L12 PRICE <= 0                                 rejected
  L13 QTY < 0                                    rejected
  L14 CAT = Garden                               rejected
  L15 all fine, no COST                          added
  L16 all fine, COST = 1.5                       added
  L17 two rows, SKU1 == SKU2, row 1 fine         added, skipped
  L18 two rows, SKU1 == SKU2, row 1 rejected     added, rejected
```

These are the 18 tests in `symbolic_execution/test_p8_import_products.py`.

## Concolic testing

```
Iteration 0 (seed): one good row, no cost column
    PC: !D0 & !D1 & !D2 & L(row) & !D3 & !D4 & D5 -> 1 0 0
Iteration 1: negate D5          -> PRICE = 0               -> 0 0 1
Iteration 2: negate !D4         -> cost column, COST = 0.75 -> 1 0 0
Iteration 3: negate float(COST) -> COST = x                -> 0 0 1
Iteration 4: negate !D3         -> SKU = EXS-0001          -> 0 1 0
Iteration 5: negate L(row)      -> no row                  -> 0 0 0
Iteration 6: negate !D2         -> heading quantity removed -> ValueError
Iteration 7: negate !D1         -> empty file              -> ValueError
Iteration 8: negate !D0         -> path does not exist     -> FileNotFoundError
Iteration 9: from iteration 0, a second row with the same SKU, now D3 is
             true because the first row put the SKU in the store -> 1 1 0
Every decision has been taken both ways.
```

## Condition testing, loop testing and category partition

The compound condition is `except (ValueError, TypeError)` and the short
circuit `reader.fieldnames or []`, plus the simple conditions
`heading not in names`, `row["sku"] in store.products` and
`row.get("cost")`. The truth tables are in
`condition_testing/test_p8_import_products.py`: `fieldnames or []` needs
None (empty file) and a list, `heading not in names` is true for each of the
five headings in turn and false when all are present, and `row.get("cost")`
is true for text, false for an empty cell and false for a missing column.
Both exception types are tested (a number that does not convert, and a row
that is too short). This function has a real loop over the rows, so loop
testing runs it with 0, 1, 2 and many rows (200), checks that a skipped or
rejected row does not stop the loop, and also tries the heading loop with
the first and the last heading missing. The category partition in
`p8_import_products.tsl` has 5 categories. The two error choices (file does
not exist, wrong headings) give 2 frames. The row count "none" gives 1
frame. "One" and "many" each combine 2 row kinds, 2 duplicate choices (no
duplicate, already in the store) and 2 cost choices (8 frames each), and
"many" adds "sku twice in the file" with 2 row kinds and 2 cost choices (4
more). The expected total is 2 + 1 + 8 + 12 = 23 frames.

## Mutation testing

See `ya148/test/whitebox/mutation_testing/README_p8.md`.
