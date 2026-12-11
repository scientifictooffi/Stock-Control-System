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
