# Mutation testing for P5 manage_category (Lecture 10 and 11)

Same idea as in README.md: change the code a little (a mutant), rerun the
tests, a failing test kills the mutant. Mutation score = killed mutants /
total mutants.

Tool (not installed in the project venv, use a separate one):

    python3 -m venv /tmp/mut && /tmp/mut/bin/pip install mutmut
    # mutmut 2.x, run from the project root
    /tmp/mut/bin/mutmut run --paths-to-mutate stock_control/products/categories.py \
        --runner "python -m unittest discover -s ya148/test -t . -p test_p5*"
    /tmp/mut/bin/mutmut results

Expected result: all 12 mutants are killed. On the first run 3 survived
(see below), two tests were added and the three were run again.

Checked by hand (one sed change at a time, then the P5 tests, then the
file was restored): first run 12 mutants, 9 killed, 3 survived (test gaps, not equivalent);
after adding two tests 12 killed, 0 survived. Mutation score 12/12. Afterwards
`git diff --stat` shows nothing for categories.py. The mutants are in `manage_category` and its helpers.

| # | Mutant | Result |
|---|--------|--------|
| 1 | `key.lower() == name.lower()` to `key == name` in `_find` | killed (10 tests fail) |
| 2 | `continue` to `pass` in `_sibling_exists` (ignore key) | killed (3 tests fail) |
| 3 | `not isinstance(name, str) or not name.strip()` to `and` (the `or` before `not name.strip()`) | killed (13 tests fail) |
| 4 | `parent.strip().lower() == name.lower()` to `parent.strip() == name` (add, rule 2) | survived first run, killed after new test (1 test fails) |
| 5 | delete the `raise` for rule 2 in add (`raise ...` to `pass`) | survived first run, killed after new test (13 tests fail) |
| 6 | `existing is not None` to `existing is None` (add, duplicate) | killed (25 tests fail) |
| 7 | rename: `ignore=existing` to `ignore=None` | killed (3 tests fail) |
| 8 | rename: `other != existing` to `other == existing` | killed (10 tests fail) |
| 9 | rename: `product.category == existing` to `!=` | killed (5 tests fail) |
| 10 | move: `parent_key == existing or` to `and` | killed (12 tests fail) |
| 11 | move: `ignore=existing` to `ignore=None` in `_sibling_exists` | survived first run, killed after new test (1 test errors) |
| 12 | delete: `if in_use` to `if not in_use` | killed (21 tests fail) |

Mutants that survived the first run:

- Mutants 4 and 5 (rule 2 in `add`, a category inside itself). Whether the
  check uses a case sensitive compare or the `raise` is deleted, `add`
  still raises ValueError, because the next checks (`existing is not None`
  or `parent category does not exist`) fail for the same input. Only the
  error text changes ("already exists" instead of "cannot be inside
  itself"). They are not equivalent, the tests just only check the
  exception type. Gap: add one test with `assertRaisesRegex(ValueError,
  "inside itself")` for add "Tools" with parent "tools". Added as
  `test_add_inside_itself_gives_rule_2_message` in the equivalence
  partitioning file, kills both.
- Mutant 11 (move, `ignore=None`). The category itself is no longer
  skipped, so moving a category under the parent it already has raises
  "already exists" instead of succeeding. Real gap: there is no test that
  moves a category to the parent it already has (for example move Drills
  under Tools when Drills is already under Tools). Added as
  `test_move_to_current_parent_is_allowed` in the same file, kills it.

Also tried, not in the table: changing `current = store.categories.get(
current.parent)` to `get(current.name)` in `_ancestors` makes the loop
never end, so the test run hit my 20 second timeout. A hang is treated as
killed, but it is not a clean failure.
