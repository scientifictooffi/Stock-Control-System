# P5 manage_category: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs: ACTION, NAME, PARENT, NEW; store state: CATS, PRODUCTS.
Helper _find does a case-insensitive lookup, EXISTING = _find(NAME).

D1: ACTION not in {add, rename, delete, move}        T -> L1 raise
D2: NAME not str or blank                            T -> L2 raise
D3: ACTION == add
  D4: PARENT given and PARENT == NAME (no case)      T -> L5 raise
  D5: EXISTING is not None                           T -> L3 raise
  D6: PARENT given
    D7: _find(PARENT) is None                        T -> L4 raise
                                                     F -> L7 add, return
  (no separate sibling check on add: names are dict keys, so rule 1
   is already enforced by D5)
D9: EXISTING is None (rename/delete/move)            T -> L8 raise
D10: ACTION == rename
  D11: NEW not str or blank                          T -> L9 raise
  D12: sibling clash (ignoring itself)               T -> L10 raise
  D13: _find(NEW) exists and is another category     T -> L11 raise
                                                     F -> L12 rename, return
D14: ACTION == move
  D15: PARENT is None                                T -> L13 move to root
  D16: _find(PARENT) is None                         T -> L14 raise
  D17: PARENT == EXISTING or EXISTING in ancestors   T -> L15 raise
  D18: sibling clash under new parent                T -> L16 raise
                                                     F -> L17 move, return
delete:
  D19: any product uses EXISTING                     T -> L18 raise
  D20: any category has EXISTING as parent           T -> L19 raise
                                                     F -> L20 delete, return

Nineteen reachable leaves (L6 does not exist on the add path); the
symbolic_execution package keeps one test per leaf plus a sibling-name
test that exercises the same decision on rename.
Solutions come from the fixture in make_store (Plumbing, Tools,
Tools/Drills, Tools/Hand tools, products in Plumbing and Drills), e.g.
  L5:  ACTION=add, NAME="Saws", PARENT="Saws"
  L15: ACTION=move, NAME="Tools", PARENT="Drills"
  L18: ACTION=delete, NAME="Drills"
```

## Concolic testing

```
Iteration 0 (seed): add "Saws" under "Tools"
  observed PC: !D1 & !D2 & D3 & !D4 & !D5 & D6 & !D7 -> L7
Iterations 1-5 negate D7, D6, D5, D4 in turn (last decision first):
  1: sibling "SAWS" exists      -> L3 (duplicate name)
  2: PARENT="saws"              -> L5     3: PARENT="Garden"    -> L4
  4: PARENT=None                -> L7     5: NAME="Tools"       -> L3
Iteration 6 negates D3 (ACTION=rename) and the rename sub-tree is explored
the same way (7: NEW="plumbing" -> L11, 8: NEW="Hand tools" -> L10,
9: NEW missing -> L9). Iterations 10-13 do the move sub-tree
(10: ok -> L17, 11: PARENT="Hand tools" -> L15, 12: "Garden" -> L14,
13: PARENT=None -> L13), 14-16 the delete sub-tree (14: ok -> L20,
15: "Tools" has children -> L19, 16: "Drills" has a product -> L18),
and 17-19 negate D9, D2, D1 (-> L8, L2, L1). All 20 leaves reached.
```

## Condition and loop testing (Lecture 9)

Four compound conditions are listed in `whitebox/condition_testing`, with
the (T/F) row of the truth table above each test as in Lab 9.
Four loops are run for 0, 1 and several iterations in
`whitebox/loop_testing`: the parent-chain walk in `_ancestors`, the two
re-pointing loops in rename, and the product count in delete.

## Category partition

Specification `blackbox/category_partition/p5_manage_category.tsl` uses
properties on Action so that Parent and New name choices only combine
with the actions that use them. Generated frames are in
`p5_manage_category.frames.txt` (TSLGenerator output).
