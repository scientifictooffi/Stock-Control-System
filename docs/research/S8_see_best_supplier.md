# S8 – See the Best Supplier

## User story
As Bee, I want to see the best supplier for a product so that I get good
value and fast delivery.

## Acceptance criteria
- Score uses price, delivery time and rating.
- Suspended suppliers are left out.
- A tie goes to the preferred supplier, then the cheapest.
- Error if no one sells it.

## Scoring design
Each factor has equal weight (one third). Price uses estimated total purchase
cost: quantity is rounded up to whole supplier packs, then multiplied by pack
size and unit price. Total cost and lead time are min-max normalised across
active suppliers for the SKU; lower values score better.
If all candidates have the same value for a factor, all receive 1 for it.

Reliability is the mean of on-time delivery rate and rejection-free rate:
- on-time rate = deliveries_on_time / deliveries_total
- rejection-free rate = max(0, 1 - rejected_goods / deliveries_total)

Fewer than three deliveries receives a neutral 0.5 reliability score,
consistent with S9's "not rated yet" rule. Equal total scores are resolved
by preferred status, then lower estimated purchase cost, then supplier ID.

## Assumptions
The brief does not specify weights or a rating formula. The equal weighting
and reliability calculation are explicit, testable assumptions. The current
model has no separate rejected-goods denominator, so rejected_goods is
compared with deliveries_total. The function does not mutate the store.

## Symbolic execution tree and path conditions

Inputs: SKU, QUANTITY, product-supplier links and supplier records.

```text
D1: product exists?
 | False -> KeyError
 | True -> D2: quantity valid positive integer and not bool?
            | False -> ValueError
            | True -> iterate product-supplier links
                       D3: link belongs to requested SKU?
                        | False -> continue
                        | True -> D4: supplier exists and active?
                                   | False -> exclude candidate
                                   | True -> append candidate
                       D5: any eligible candidates?
                        | False -> ValueError
                        | True -> calculate costs and scores
                                  D6: all values equal during normalisation?
                                   | True -> equal scores
                                   | False -> min-max normalise
                                  D7: rank candidates using score,
                                      preferred status, cost and supplier ID
```

Path conditions:
- Unknown product: SKU not in store.products.
- Invalid quantity: not integer, bool, or quantity < 1.
- Unrelated link: link.sku != SKU.
- Excluded candidate: supplier missing or status != active.
- No candidate: no active supplier link for SKU.
- Equal normalisation values: minimum == maximum (within math.isclose).
- Reliability fallback: deliveries_total < 3 gives 0.5.
- Final ordering: descending score, preferred first, lower cost, then supplier ID.

## Concolic-style iterations

Seed: valid product, quantity 1 and two active suppliers.
- Iteration 0: compare active supplier candidates.
- Iteration 1: add a link for another SKU; it is skipped.
- Iteration 2: suspend a linked supplier; it is excluded.
- Iteration 3: use an unknown SKU; KeyError.
- Iteration 4: use quantity 0; ValueError.
- Iteration 5: use a supplier with fewer than three deliveries; neutral reliability score.
- Iteration 6: use equal costs and lead times; equal normalised scores.
- Iteration 7: create a score tie; preferred supplier and subsequent tie-breakers determine ordering.

These are designed path representatives, not evidence of automated symbolic execution.
