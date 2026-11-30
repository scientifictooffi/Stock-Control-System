# S6 — Generate Low Stock Alerts

## User story
As Bee, I want a list of items that are running low so that I know what to order first.

## Acceptance criteria
- Out of stock = urgent
- Below safety level = high
- Below reorder level = medium
- Otherwise no alert
- Archived products are ignored

## Model interpretation requiring team confirmation
The current `Product` dataclass has `quantity`, `min_level`, `reorder_level`, and `status`, but no `safety_level` attribute. The implementation therefore treats `min_level` as the safety level. This is a transparent compatibility mapping, not an additional acceptance criterion. Confirm with the team that this is intended before merging. If a distinct safety level is required, the model and its product-level configuration must be extended.

## Decision order and path conditions
1. If `status == "archived"`, skip the product.
2. If `quantity <= 0`, priority is `urgent`.
3. Else if `quantity < min_level`, priority is `high`.
4. Else if `quantity < reorder_level`, priority is `medium`.
5. Otherwise, emit no alert.

Assuming `min_level <= reorder_level`, the representative path conditions are:
- Archived: `status = archived`
- Urgent: `status != archived AND quantity <= 0`
- High: `status != archived AND quantity > 0 AND quantity < min_level`
- Medium: `status != archived AND quantity >= min_level AND quantity < reorder_level`
- No alert: `status != archived AND quantity >= reorder_level`

## Output contract used by this implementation
`generate_alerts(store)` returns a list of dictionaries with `sku`, `name`, `quantity`, and `priority`. It does not mutate the store. Confirm that this return shape fits the team's expected interface.

## Testing approach
The package includes core functional tests, boundary-value analysis, equivalence partitioning, deterministic randomised tests, statement/branch/path representative tests, symbolic/concolic path representatives, and a Category Partition specification with representative Python tests. Symbolic and concolic files are manually designed path representatives; they do not claim execution by a dedicated symbolic/concolic engine.
