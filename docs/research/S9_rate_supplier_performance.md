# S9 – Rate Supplier Performance

## User story
As David, I want each supplier rated on reliability so that we know who to
keep using.

## Acceptance criteria
- Based on on-time deliveries and rejected goods.
- Grade A to D.
- Fewer than 3 deliveries shows "not rated yet".

## Rating method (documented assumption)
The brief does not specify weights or grade boundaries. This package uses
an equal-weight score:
- On-time rate = deliveries_on_time / deliveries_total.
- Accepted-delivery proxy = max(0, 1 - rejected_goods / deliveries_total).
- Score = mean of the two rates.

Grades: A >= 0.90; B >= 0.80; C >= 0.70; otherwise D.
Fewer than three deliveries returns "not rated yet" with no numeric score.

## Validation
Unknown supplier raises KeyError. Counts must be non-negative whole numbers;
on-time deliveries cannot exceed total deliveries. The function does not
mutate the store.

## Limitation
The model has no separate denominator for rejected goods, so this uses
rejected goods per recorded delivery as a proxy. Confirm thresholds/formula
with the team if a formal grading rubric exists.
