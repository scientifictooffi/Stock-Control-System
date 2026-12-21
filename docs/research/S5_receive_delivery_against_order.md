# S5 — Receive Delivery Against Purchase Order

## User story and acceptance criteria
As Alex, I want to check a delivery against its order so that we only pay for what arrived.

- The order must have been sent.
- A partial delivery records only the quantity received.
- A full delivery closes the order.
- Up to 5% extra is accepted; more is refused.

## Interface and assumptions
The implementation preserves the supplied signature: `receive_against_po(store, po_id, received, warehouse, date, user='')`. The `received` argument is a mapping of SKU to the quantity received in the current delivery. The 5% tolerance is applied cumulatively per order line, using the integer floor of 105% of the ordered quantity. This rounding interpretation should be confirmed with the product owner for small order quantities.

A successful receipt updates the order line's received quantity, product stock, stock by warehouse, and inbound movement history. The order remains `partially_received` until all lines are fulfilled, then becomes `received`. Validation is completed before mutations are applied.

## Test design
The tests cover order status, partial and complete deliveries, the 5% tolerance, invalid quantities and SKUs, warehouse/date validation, and representative white-box paths. Symbolic and concolic files provide representative path-condition tests; they do not claim execution by a dedicated symbolic-analysis engine.

## Symbolic execution tree and path conditions

Inputs: PO_ID, STATUS, WAREHOUSE, DATE, RECEIVED mapping, SKU, QUANTITY and product state.

```text
D1: order exists?
 | False -> L1 KeyError
 | True -> D2: status sent or partially_received?
            | False -> L2 ValueError
            | True -> D3: warehouse is nonblank text?
                       | False -> L3 ValueError
                       | True -> D4: warehouse exists?
                                  | False -> L4 KeyError
                                  | True -> D5: valid ISO date?
                                             | False -> L5 ValueError
                                             | True -> D6: received is nonempty dict?
                                                        | False -> L6 ValueError
                                                        | True -> iterate received items
```

For each item:
- D7: SKU belongs to order? Otherwise reject.
- D8: quantity is positive integer and not bool? Otherwise reject.
- D9: cumulative quantity exceeds floor(ordered quantity * 1.05)? Otherwise reject.
- D10: product exists? Otherwise reject.
- Valid item is added to the validation collection.

After all items validate, a second loop applies stock, warehouse and movement updates. The order becomes received if all lines are fulfilled; otherwise partially_received.

Path conditions:
- Missing order: PO_ID not found.
- Invalid status: status not in sent/partially_received.
- Invalid warehouse: blank/non-string warehouse.
- Unknown warehouse: warehouse not in store.warehouses.
- Invalid date: date fails ISO parsing or round-trip validation.
- Invalid mapping: received is not a nonempty dictionary.
- Invalid item: SKU not on order, quantity invalid, allowance exceeded or product missing.
- Success: every supplied item passes validation.
- Complete: all line.received >= line.quantity.
- Partial: at least one line remains below ordered quantity.

## Concolic-style iterations

Seed: sent order, valid warehouse/date and partial quantity.
- Iteration 0: valid partial receipt.
- Iteration 1: receive remaining quantity; complete order.
- Iteration 2: use an unsent order; reject status.
- Iteration 3: use a blank warehouse; reject input.
- Iteration 4: use an invalid date; reject input.
- Iteration 5: use a SKU absent from the order; reject item.
- Iteration 6: use zero quantity; reject quantity.
- Iteration 7: exceed the cumulative 5% allowance; reject delivery.
- Iteration 8: remove the product from the store; reject missing product.

The two-loop design is important: validation completes before any stock or order mutation is applied.
