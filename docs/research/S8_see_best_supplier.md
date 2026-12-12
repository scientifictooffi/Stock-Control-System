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
