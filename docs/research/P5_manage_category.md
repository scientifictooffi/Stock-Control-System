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
  D6: PARENT given                                   F -> L6 add at root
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

L6 creates a root. L7 attaches the child to an existing parent.
L16 requires a store with case variants under different parents. The
normal add path prevents this state, so the test supplies it directly.
L12 covers renaming both a leaf and a parent with children.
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
Iterations 1–5 change the seed to exercise D5, D4, D7, D6 and D5:
  1: sibling "SAWS" exists      -> L3 (duplicate name)
  2: PARENT="saws"              -> L5     3: PARENT="Garden"    -> L4
  4: PARENT=None                -> L6     5: NAME="Tools"       -> L3
Iteration 6 negates D3 (ACTION=rename) and the rename sub-tree is explored
the same way (7: NEW="plumbing" -> L11, 8: NEW="Hand tools" -> L10,
9: NEW missing -> L9). In 6b the renamed Drills has a child, Tips,
so the child-update branch changes its parent to Bits.
Iterations 10–13 cover moves. In 10b the destination already contains
"drills", so D18 is true (L16). The other move paths are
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

## Helper: _find

```
Symbolic inputs: NAME; store state: CATEGORIES (keys).

_find(NAME)  (loop over CATEGORIES, unrolled once)
  D1: CATEGORIES is empty
   |-T-> leaf L1: return None
   `-F-> D2: key.lower() == NAME.lower()
          |-T-> leaf L2: return key
          `-F-> leaf L3: loop ends, return None

Path conditions (PC) and one solution per leaf:
  L1: CATEGORIES empty                          NAME="Tools" -> None
  L2: key.lower() == NAME.lower()               NAME="tOOLS" -> "Tools"
  L3: non-empty & no key matches                NAME="Saws"  -> None
```

Concolic run:

```
Iteration 0 (seed): NAME="tools" -> "Tools"   observed PC: !D1 & D2
Iteration 1: negate D2 (key matches)    => NAME="Saws"      -> None
Iteration 2: negate !D1 (non-empty)     => empty store      -> None
Every decision has been taken both ways (3 leaves, 3 inputs).
```

## Helper: _ancestors

```
Symbolic inputs: NAME; store state: CATEGORIES (name -> parent).

_ancestors(NAME)  (while loop, unrolled once)
  chain = [], current = CATEGORIES.get(NAME)
  D1: current is None
   |-T-> leaf L1: return []
   `-F-> D2: current.parent is None
          |-T-> leaf L2: return []
          `-F-> chain.append(parent), current = CATEGORIES.get(parent)
                (loop test again: D1 on the new current, D2 on its parent)
                 |-D1 T-> leaf L4: return [parent]  (parent not a key)
                 `-D2 T-> leaf L3: return [parent]  (parent is top level)

The loop condition is "current is not None and current.parent is not
None" so D1 and D2 are its two halves.

Termination: every pass moves current one step up to its parent. The loop
stops when current becomes None (the parent name is not a key) or when
current.parent is None (top level reached). In a tree this takes at most
as many passes as there are categories. If the parent links ever formed
a cycle the loop would not stop, which is why manage_category rejects a
move into itself or a descendant before the data is changed.

Path conditions (PC) and one solution per leaf:
  L1: NAME not in CATEGORIES                        "Saws"   -> []
  L2: NAME in CATEGORIES & parent(NAME) is None     "Tools"  -> []
  L3: parent(NAME)=P & P in CATEGORIES & parent(P) is None
                                                    "Drills" -> ["Tools"]
  L4: parent(NAME)=P & P not in CATEGORIES
                                                    "Lost"   -> ["Gone"]
```

Concolic run:

```
Iteration 0 (seed): NAME="Drills" -> ["Tools"]
  observed PC: !D1 & !D2, then !D1 & D2 on Tools   (L3)
Iteration 1: negate !D2 (first test)   => NAME="Tools"  -> []   (L2)
Iteration 2: negate !D1 (first test)   => NAME="Saws"   -> []   (L1)
Iteration 3: negate !D1 (second test)  => "Lost" with parent "Gone"
                                          not a key     -> ["Gone"] (L4)
Every decision has been taken both ways (4 leaves, 4 inputs).
```

## Helper: _sibling_exists

```
Symbolic inputs: NAME, PARENT, IGNORE; store state: CATEGORIES.

_sibling_exists(NAME, PARENT, IGNORE)  (loop, unrolled once)
  D1: CATEGORIES is empty
   |-T-> leaf L1: return False
   `-F-> D2: key == IGNORE
          |-T-> leaf L2: continue, loop ends, return False
          `-F-> D3: key.lower() == NAME.lower()
                 |-F-> leaf L3: loop ends, return False
                 `-T-> D4: category.parent == PARENT
                        |-T-> leaf L5: return True
                        `-F-> leaf L4: loop ends, return False

Path conditions (PC) and one solution per leaf (Drills is under Tools):
  L1: CATEGORIES empty                        "drills", "Tools" -> False
  L2: key == IGNORE                           "Drills", "Tools", ignore
                                              "Drills"           -> False
  L3: key != IGNORE & name differs            "Saws", "Tools"   -> False
  L4: name equal & parent != PARENT           "drills", None    -> False
  L5: name equal & parent == PARENT           "drills", "Tools" -> True
```

Concolic run:

```
Iteration 0 (seed): "drills", "Tools" -> True   observed PC: !D1 & !D2 & D3 & D4
Iteration 1: negate D4 (parent equal)   => PARENT=None        -> False
Iteration 2: negate D3 (name equal)     => NAME="Saws"        -> False
Iteration 3: negate !D2 (key ignored)   => IGNORE="Drills"    -> False
Iteration 4: negate !D1 (non-empty)     => empty store        -> False
Every decision has been taken both ways (5 leaves, 5 inputs).
```
