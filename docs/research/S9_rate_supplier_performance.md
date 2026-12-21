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

## Symbolic execution tree and path conditions

Inputs: SUPPLIER_ID, TOTAL, ON_TIME and REJECTED.

```text
D1: supplier exists?
 | False -> KeyError
 | True -> D2: all counts nonnegative integers and not bool?
            | False -> ValueError
            | True -> D3: on_time > total?
                       | True -> ValueError
                       | False -> D4: total < 3?
                                  | True -> not rated yet
                                  | False -> calculate rates
                                             D5: score >= 0.90?
                                              | True -> A
                                              | False -> D6: score >= 0.80?
                                                         | True -> B
                                                         | False -> D7: score >= 0.70?
                                                                    | True -> C
                                                                    | False -> D
```

Path conditions:
- Unknown supplier: SUPPLIER_ID not in store.suppliers.
- Invalid counts: any count is not a nonnegative integer or is bool.
- Invalid on-time count: ON_TIME > TOTAL.
- Not rated: TOTAL < 3.
- On-time rate = ON_TIME / TOTAL.
- Accepted rate = max(0, 1 - REJECTED / TOTAL).
- Score = (on-time rate + accepted rate) / 2.
- A: score >= 0.90.
- B: 0.80 <= score < 0.90.
- C: 0.70 <= score < 0.80.
- D: score < 0.70.

## Concolic-style iterations

Seed: supplier with 3 deliveries, all on time and none rejected.
- Iteration 0: score 1.0; grade A.
- Iteration 1: adjust counts to produce score in B range.
- Iteration 2: adjust counts to produce score in C range.
- Iteration 3: adjust counts to produce score below 0.70; grade D.
- Iteration 4: total 2; not rated yet.
- Iteration 5: on-time count greater than total; ValueError.
- Iteration 6: negative count; ValueError.
- Iteration 7: unknown supplier ID; KeyError.

Use concrete count combinations in the tests to verify each grade boundary. These are manually designed path representatives, not automated symbolic-engine output.
