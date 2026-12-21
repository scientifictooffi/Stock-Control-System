# S7 – Suggest Reorder

## User story
As Bee, I want the system to suggest when and how much to reorder so that I do not have to guess.

## Target
`stock_control/purchasing/reorder.py::suggest_reorder`

## Rules
- Reorder point = average daily sales × supplier delivery days + safety stock.
- `daily_sales=None` represents no sales history and returns no suggestion.
- A suggestion is made when current quantity is at or below the reorder point.
- The preferred product-supplier link supplies lead time and pack size.
- Suggested quantity uses complete supplier packs and must not take stock above `Product.max_level`.
- If no complete pack fits below the maximum, no suggestion is returned.

## Return
Returns `None` when no suggestion is appropriate. Otherwise returns a dictionary with `sku`, `supplier_id`, `reorder_point`, `suggested_quantity` and `pack_size`.

## Symbolic conditions
SC1: no sales history → None.
SC2: inactive product or missing preferred supplier link → None.
SC3: current quantity > reorder point → None.
SC4: no complete pack fits below max_level → None.
SC5: otherwise quantity = floor((max_level - current quantity) / pack_size) × pack_size.

## Test techniques
Black-box: boundary value analysis, equivalence partitioning, random invariant testing and Category Partition.
White-box: statement, branch, path and symbolic-condition tests.

## Symbolic execution tree and path conditions

Inputs: SKU, DAILY_SALES, SAFETY_STOCK, product status, preferred supplier, lead time, pack size, quantity and max level.

```text
D1: product exists?
 | False -> KeyError
 | True -> D2: daily_sales is None?
            | True -> None
            | False -> D3: valid finite nonnegative sales?
                       | False -> ValueError
                       | True -> D4: valid nonnegative integer safety stock?
                                  | False -> ValueError
                                  | True -> D5: product active and preferred supplier set?
                                             | False -> None
                                             | True -> D6: preferred link exists?
                                                        | False -> None
                                                        | True -> D7: valid lead time?
                                                                   | False -> ValueError
                                                                   | True -> D8: valid pack size?
                                                                              | False -> ValueError
                                                                              | True -> D9: valid max level?
                                                                                         | False -> None
                                                                                         | True -> D10: stock <= reorder point?
                                                                                                    | False -> None
                                                                                                    | True -> D11: complete pack fits?
                                                                                                               | False -> None
                                                                                                               | True -> suggestion
```

Path conditions:
- Reorder point = daily_sales * lead_time_days + safety_stock.
- Suggestion eligible when quantity <= reorder point.
- Capacity = max_level - quantity.
- Suggested quantity = floor(capacity / pack_size) * pack_size.
- No suggestion when suggested quantity <= 0.

## Concolic-style iterations

Seed: active product, valid preferred link, quantity at reorder point.
- Iteration 0: eligible stock level; suggestion generated.
- Iteration 1: quantity above reorder point; no suggestion.
- Iteration 2: daily_sales None; no suggestion.
- Iteration 3: inactive product; no suggestion.
- Iteration 4: missing preferred link; no suggestion.
- Iteration 5: invalid lead time; ValueError.
- Iteration 6: invalid pack size; ValueError.
- Iteration 7: max level invalid; no suggestion.
- Iteration 8: capacity smaller than one pack; no suggestion.

These examples represent manually selected concrete paths, not automated concolic execution.
