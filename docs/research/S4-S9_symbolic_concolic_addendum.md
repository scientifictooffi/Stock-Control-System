# S4–S9 Symbolic Execution and Concolic Testing Addendum

This addendum supplements the individual S4–S9 research notes. It records the decision predicates in the implemented functions, representative path conditions, concrete inputs used by the checked-in tests, and the limits of the analysis. The test cases are manually constructed concrete representatives; no claim is made that an automated SMT-based symbolic execution engine was run.

## Method used

For each function, inputs and relevant store state are treated as symbolic variables. Each conditional is split into a true and false outcome. A path condition (PC) is the conjunction of the outcomes taken along one path. A concrete test input is selected to satisfy that PC. For concolic-style testing, a concrete seed is executed, a relevant predicate is flipped while earlier conditions are held fixed where possible, and a second concrete input is run to reach the neighbouring path. The test modules named below are the executable evidence.

---

## S4 - `approve_order`

**Inputs/state:** purchase-order id `p`, approver username `u`, decision `d`, order status `s`, ex-VAT total `a`, and user record `U` (role, active, locked).

### Decision tree (predicate order follows the implementation)

```text
D1: order p exists?
 ├─ F: KeyError
 └─ T → D2: status in {draft, submitted}?
          ├─ F: ValueError
          └─ T → D3: decision in {approve, reject}?
                   ├─ F: ValueError
                   └─ T → D4: total converts to float and is non-negative?
                            ├─ F: ValueError
                            └─ T → D5: a < 1000?
                                     ├─ T: no approver required → outcome
                                     └─ F → D6: a <= 5000?
                                              ├─ T: required role=manager
                                              └─ F: required role=admin
                                              D7: user u exists?
                                               ├─ F: PermissionError
                                               └─ T → D8: active and unlocked?
                                                        ├─ F: PermissionError
                                                        └─ T → D9: role matches?
                                                                 ├─ F: PermissionError
                                                                 └─ T: apply decision
```

### Representative path conditions and test values

- Automatic approval: `p_exists ∧ s∈{draft,submitted} ∧ d_valid ∧ 0≤a<1000`; test uses `a=999.99`, no approver.
- Manager approval: preceding predicates and `1000≤a≤5000 ∧ user_exists ∧ active ∧ ¬locked ∧ role=manager`; test uses `a=1000`, `manager1`.
- Admin approval: preceding predicates and `a>5000 ∧ user_exists ∧ active ∧ ¬locked ∧ role=admin`; test uses `a=5000.01`, `owner1`.
- Wrong role: `1000≤a≤5000 ∧ user_exists ∧ role≠manager`; test uses `a=2500`, `buyer1` and expects `PermissionError`.

### Concolic flips

`test_s4_concolic.py` flips the £1,000 boundary (`999.99` → `1000`), the £5,000 boundary (`5000` → `5000.01`), and the role predicate (`manager1` rejected for an admin-level order → `owner1` accepted). Symbolic representatives: `test_s4_symbolic.py`.

---

## S5 - `receive_against_po`

**Inputs/state:** order id `p`, received mapping `R`, warehouse `w`, date `dt`, order status `s`, order-line quantity `q`, previously received amount `r`, and product/warehouse state.

### Decision tree

```text
D1: order exists?                         F → KeyError
D2: status is sent or partially_received? F → ValueError
D3: warehouse is nonblank text?           F → ValueError
D4: warehouse exists?                     F → KeyError
D5: date is valid strict YYYY-MM-DD?      F → ValueError
D6: R is a non-empty dict?                F → ValueError
For each (sku, qty) in R:
 D7: sku is on the order?                 F → ValueError
 D8: qty is positive int and not bool?    F → ValueError
 D9: r + qty <= floor(q * 1.05)?          F → ValueError
 D10: product exists?                     F → KeyError
After every entry validates, apply all updates.
D11: every order line received >= ordered? T → status received
                                             F → status partially_received
```

The validation loop is repeated for each mapping entry. Mutations occur only after the entire mapping validates; this is an important atomicity property.

### Representative path conditions and test values

- Partial receipt: valid order/status/warehouse/date/mapping, known SKU, valid quantity, within allowance, and `r+qty<q`; test uses quantity `1` against ordered quantity `10` and expects `partially_received`.
- Completion: same prefix and `r+qty≥q`; test uses `10` against `10` and expects `received`.
- Allowance accepted: `q=20`, `r=0`, `qty=21`, because `floor(20×1.05)=21`.
- Allowance rejected: `q=20`, `r=0`, `qty=22`; expects `ValueError`.

### Concolic flips

`test_s5_concolic.py` flips partial to complete (`9` → `10` against a ten-unit line) and flips the 5% allowance (`21` accepted → `22` rejected against a twenty-unit line). Symbolic representatives: `test_s5_symbolic.py`.

---

## S6 - `generate_alerts`

**Inputs/state:** each product's status `s`, quantity `q`, minimum/safety level `m`, and reorder level `r`.

### Decision tree and path conditions

```text
For each product:
 D1: status == archived?       T → skip
                               F → D2: quantity <= 0?
                                      T → urgent
                                      F → D3: quantity < min_level?
                                             T → high
                                             F → D4: quantity < reorder_level?
                                                    T → medium
                                                    F → no alert
```

- Archived: `s=archived`; test quantity `0`, no alert.
- Urgent: `s≠archived ∧ q≤0`; test `q=0`.
- High: `s≠archived ∧ q>0 ∧ q<m`; test `q=4` with `m=5`.
- Medium: `s≠archived ∧ q≥m ∧ q<r`; test `q=5` with `m=5`, `r=10`.
- No alert: `s≠archived ∧ q≥r`; test `q=10`.

### Concolic flips

`test_s6_concolic.py` flips `q=0` to `q=1`, `q=4` to `q=5`, and `q=9` to `q=10`, crossing the urgent/high, high/medium, and medium/no-alert boundaries. Symbolic representatives: `test_s6_symbolic.py`.

**Model assumption:** the product model has `min_level`, not a separate `safety_level`; the implementation treats `min_level` as the safety threshold. This assumption must remain explicit in the report.

---

## S7 - `suggest_reorder`

**Inputs/state:** SKU `k`, daily sales `v`, safety stock `b`, product status `s`, current quantity `q`, preferred supplier id `p`, matching link `L`, lead time `t`, pack size `z`, and max level `M`.

### Decision tree and path conditions

```text
D1: product exists?                         F → KeyError
D2: daily_sales is None?                    T → None
D3: daily_sales finite numeric, non-bool, >=0? F → ValueError
D4: safety_stock non-negative int, non-bool?  F → ValueError
D5: product active and preferred id set?     F → None
D6: matching preferred supplier link exists? F → None
D7: lead time positive whole number?         F → ValueError
D8: pack size positive whole number?         F → ValueError
D9: max_level positive int?                  F → None
D10: q <= v*t+b (reorder point)?             F → None
D11: floor((M-q)/z)*z > 0?                   F → None
T → return reorder suggestion
```

- No history: `D1=T ∧ daily_sales=None`; `test_sc1_no_history`.
- Above reorder point: valid inputs and `q>v*t+b`; `test_sc2_above_reorder_point`.
- At reorder point: valid inputs and `q=v*t+b`; `test_sc3_at_reorder_point`.
- Pack cannot fit: reorder condition holds but `floor((M-q)/z)*z≤0`; `test_sc4_pack_does_not_fit`.
- Successful suggestion: valid product/link and `q≤v*t+b` with at least one full pack fitting; tested by `test_stock_reorder_boundary` and other S7 functional tests.

### Concolic flips

`test_s7_concolic.py` flips no-history to a numeric sales value, stock above the reorder point to stock at/below it, and a fitting capacity to a capacity smaller than one pack. Symbolic representatives: `test_s7_symbolic.py`.

---

## S8 - `select_best_supplier`

**Inputs/state:** SKU `k`, quantity `n`, product map, product-supplier links, supplier status and reliability counters. For each eligible link, estimated cost is `ceil(n/pack_size)×pack_size×price`.

### Decision tree and path conditions

```text
D1: product k exists?                       F → KeyError
D2: n is int, not bool, and n >= 1?          F → ValueError
Loop through links for k:
 D3: link SKU matches k?                     F → continue
 D4: linked supplier exists and is active?   F → continue
After loop, D5: candidate list non-empty?     F → ValueError
For candidates:
 D6: all costs equal?                        T → all price scores = 1
                                              F → min-max normalise costs
 D7: all lead times equal?                   T → all delivery scores = 1
                                              F → min-max normalise lead times
 D8: deliveries_total < 3?                   T → reliability = 0.5
                                              F → calculate on-time and rejection-free mean
Score each candidate; sort by score, preferred, cost, supplier id; return first.
```

Representative PCs: missing product (`¬product_exists`); invalid quantity (`product_exists ∧ n<1`); no eligible supplier (`product_exists ∧ n≥1 ∧ no active matching link`); eligible candidate (`product_exists ∧ n≥1 ∧ at least one active matching link`). The checked-in tests `test_quantity_path_condition`, `test_supplier_status_path_condition`, `test_missing_product_path`, and `test_no_candidate_path` exercise these outcomes.

### Concolic flips

`test_s8_concolic.py` flips quantity `0` to `1`, and exercises missing-product and empty-candidate paths. The selection function also calls `_reliability_score` and `_lower_is_better`; these helpers are exercised by the S8 suite, including equal and differing normalisation inputs and the fewer-than-three-deliveries fallback.

---

## S9 - `rate_supplier`

**Inputs/state:** supplier id `id`, total deliveries `T`, on-time deliveries `O`, rejected goods `G`.

### Decision tree and path conditions

```text
D1: supplier exists?                         F → KeyError
D2: T, O, G are non-negative ints, not bool? F → ValueError
D3: O <= T?                                 F → ValueError
D4: T < 3?                                 T → not rated yet
                                             F → compute rates and score
D5: score >= .90?                           T → A
                                             F → D6: score >= .80?
                                                      T → B
                                                      F → D7: score >= .70?
                                                               T → C
                                                               F → D
```

For `T≥3`, `on_time_rate=O/T`, `accepted_rate=max(0,1−G/T)`, and `score=(on_time_rate+accepted_rate)/2`.

- Not rated: `T<3`; tested by `test_delivery_count_boundary`.
- Rating boundary: `T=3`, `O=3`, `G=0` gives score `1.0`, grade A.
- Grade B representative: `T=10`, `O=8`, `G=2` gives score `0.8`, grade B.
- Grade A representative: `T=10`, `O=9`, `G=0` gives score `0.95`, grade A.
- Grade C representative: `T=10`, `O=7`, `G=3` gives score `0.7`, grade C.
- Invalid count: `O>T`; expects `ValueError`.

### Concolic flips

`test_s9_concolic.py` flips the delivery-count threshold (`T=2` → `T=3`), changes rate inputs across grade outcomes, and flips the validity condition with `O=11`, `T=10`. Symbolic representatives: `test_s9_symbolic.py`.

---

## Executable evidence and scope

The corresponding test files are under `ab1409/test/whitebox/symbolic_execution/` and `ab1409/test/whitebox/concolic_testing/`. S4–S9 files are named `test_s4_symbolic.py` through `test_s9_symbolic.py` and `test_s4_concolic.py` through `test_s9_concolic.py`.

The full `ab1409/test` suite was run with `python -m unittest discover -s ab1409/test -t .`: **611 tests passed**. The symbolic-execution package was run separately: **60 tests passed**. The concolic-testing package was run separately: **52 tests passed**.

Branch coverage was measured with `python -m coverage run --branch --source=stock_control.purchasing -m unittest discover -s ab1409/test -t .`. The purchasing package measured **339 statements, 176 branches, 100% statement/branch coverage** (0 missed statements and 0 partial branches). This is the user's purchasing-module scope, not whole-project coverage.

**Interpretation:** the tests are concrete, manually authored symbolic/concolic path representatives. They demonstrate the reasoning and exercise the selected paths, but do not establish exhaustive path coverage for unbounded loops or prove solver-generated path completeness. The S3 order-line loop is similarly bounded by the representative one- and two-line analysis in its main research note.
