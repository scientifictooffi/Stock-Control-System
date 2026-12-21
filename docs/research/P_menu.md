# P1–P9 text menu

The wrappers in `main.py` read text through `ask`. These tests replace only
terminal input and the date. Each call reaches the product function with a
real in-memory store. The fixed date is 2026-06-15. The initial drill has
SKU DRL-0001, price 10, cost 4, stock 20, and five items per box.

## Symbolic execution

Let R be the stripped reply, D the default and T the conversion function.
A missing default is represented by None. The input helper follows this tree.

```
R empty?
  true  -> D supplied?
             true  -> return D
             false -> T("")
  false -> T(R)
T applied?
  valid for T   -> return converted value
  invalid for T -> ValueError before the product call
```

The following trees describe wrapper decisions. Domain decisions continue
in the corresponding P1–P9 trees. A dash means that the wrapper has no
additional decision before the product call.

```
P1  quantity blank? yes -> 0       no -> int(R)
    cost blank?     yes -> 0.0     no -> float(R)
P2  field in {price, cost}?
      yes -> float(R)              no -> str(R)
P3  - -> remove_product(stripped SKU)
P4  for each price bound, R empty?
      yes -> None                  no -> float(R)
    category and availability use None for an empty reply
    for each match -> format one row in the result
P5  action in {add, move}?
      yes -> parent blank? yes -> None   no -> parent text
      no  -> action == rename? yes -> ask for new name   no -> no extra prompt
P6  - -> set_stock_levels(SKU, int(min), int(max), int(reorder))
P7  offer blank?
      yes -> price at today's date
      no  -> convert offer and read start and end dates
P8  - -> import_products(stripped path)
P9  - -> convert_quantity(SKU, int(quantity), source, target)
```

The symbolic tests check the results and the exact number of answers
consumed on successful calls. P4 uses the Cartesian product of blank and
10 for both bounds. All four combinations include the drill at price 10.

## Concolic runs

Each row starts with a concrete seed. Changes target the listed decision
while keeping earlier checks satisfied. For straight-line wrappers the
decision belongs to the called product function.

| Story | Seed and observed condition | Changed input and result |
|---|---|---|
| P1 | Blank quantity selects 0 | Enter 3 and observe quantity 3 |
| P2 | Price converts 7.50 to 7.5 | Name preserves the text 7.50 |
| P3 | No orders or history, stock 0 deletes the product | Stock 1 archives it |
| P4 | Blank filters return the drill | Set one filter at a time to saw, Bits, min 11, max 9 or out. Each excludes the only item |
| P5 | Moving Bits to the root gives no parent | Choose Tools to set a parent. Switch to rename or delete to exercise the other prompts |
| P6 | Stock 20 equals minimum 20, no warning | Minimum 21 gives a warning with reorder 25 and maximum 30 unchanged |
| P7 | Blank offer gives 10 | Offer 8 ending today gives 8. Moving the end to yesterday restores 10 |
| P8 | Missing path raises FileNotFoundError | Create the same path with only the required headings and observe zero additions |
| P9 | Five items divide evenly into one box | Six items leave a remainder and raise ValueError |

Tests are in `ya148.test.whitebox.symbolic_execution.test_p_menu` and
`ya148.test.whitebox.concolic_testing.test_p_menu`. These runs model the
nine product actions, excluding login, persistence and other menu groups.
