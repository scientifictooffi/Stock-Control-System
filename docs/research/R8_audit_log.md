# R8 query_audit_log and record: symbolic execution and concolic testing

## Symbolic execution

```
Symbolic inputs of query_audit_log: R (requesting user), U (user filter),
A (action filter), S (start date), E (end date); store state: USERS and
the role of R; for each entry: EU (user), EA (action), ED (day of the
timestamp).
Symbolic inputs of record: U0 (user), A0 (action), N (entity),
O (old value), W (new value).

_check_date(V) tree (left = True):

D1: V is not a date or V is not in YYYY-MM-DD form
|-T-> leaf K1: raise "must be a date in YYYY-MM-DD format"
`-F-> leaf K2: return

record(store, U0, A0, N, O, W) tree:

D2: U0 is empty
|-T-> leaf W1: raise "user is required"
`-F-> D3: A0 not in (add, edit, delete)
      |-T-> leaf W2: raise "action must be add, edit or delete"
      `-F-> leaf W3: new entry added and returned

query_audit_log(store, R, U, A, S, E) tree:

D4: R not in USERS or the role of R is unknown (check_permission, R2)
|-T-> leaf L1: raise ValueError
`-F-> D5: the role of R cannot view the audit log (clerk)
      |-T-> leaf L2: raise PermissionError
      `-F-> D6: A given and A not in (add, edit, delete)
            |-T-> leaf L3: raise "action must be add, edit or delete"
            `-F-> D7: S given, then D1 on S
                  |-T-> leaf L4: raise (start date)
                  `-F-> D8: E given, then D1 on E
                        |-T-> leaf L5: raise (end date)
                        `-F-> D9: S and E given and S > E
                              |-T-> leaf L6: raise "start date cannot be
                              |              after end date"
                              `-F-> loop over the entries, for each entry:
                                    D10: U given and EU != U
                                    |-T-> leaf J1: skipped
                                    `-F-> D11: A given and EA != A
                                          |-T-> leaf J2: skipped
                                          `-F-> D12: S given and ED < S
                                                |-T-> leaf J3: skipped
                                                `-F-> D13: E given and ED > E
                                                      |-T-> leaf J4: skipped
                                                      `-F-> leaf J5: kept
                                    after the loop:
                                    leaf L7: return the kept entries

Path conditions and one solution per leaf (one entry: manager, add,
5 Dec 2026, unless written):
K1: V not a date                          V = "5 Dec"
K2: V a date                              V = 2026-12-05
W1: U0 empty                              U0 = ""
W2: U0 given & A0 not an action           A0 = "view"
W3: U0 given & A0 an action               manager, delete, old "Hammer"
L1: R not a user                          R = "nobody"
L2: R a user & role is clerk              R = clerk
L3: R can view & A not an action          A = "view"
L4: A ok & S not a date                   S = "5 Dec"
L5: S ok or not given & E not a date      E = "5 Dec"
L6: S, E dates & S > E                    S = 2026-12-06, E = 2026-12-05
L7: no entries                            empty log -> []
J1: U given & EU != U                     U = admin -> []
J2: A given & EA != A                     A = delete -> []
J3: S given & ED < S                      S = 2026-12-06 -> []
J4: E given & ED > E                      E = 2026-12-04 -> []
J5: no filter fails                       all four filters match -> [AU0001]
K1 and K2 have no test of their own: K1 is reached by L4 and L5,
K2 by every leaf after D8.
```

## Concolic testing

```
Start with a concrete input, run it, write down the path condition,
negate the last condition and solve it to get the next input.
The store is the December store: manager add 1 Dec, admin edit 5 Dec,
manager delete 9 Dec.

It1 input: R = "nobody"
    path: D4=T -> L1                 PC: R not a user
    negate: R a user                 -> R = clerk
It2 input: R = clerk
    path: D4=F D5=T -> L2            PC: role cannot view
    negate: role can view            -> R = manager, A = "view"
It3 input: A = "view"
    path: D5=F D6=T -> L3            PC: A not an action
    negate: A not given              -> S = "1 Dec"
It4 input: S = "1 Dec"
    path: D6=F D7=T -> L4            PC: S not a date
    negate: S a date                 -> S = 2026-12-01, E = "x"
It5 input: S = 2026-12-01, E = "x"
    path: D7=F D8=T -> L5            PC: E not a date
    negate: E a date                 -> E = 2026-11-30
It6 input: S = 2026-12-01, E = 2026-11-30
    path: D8=F D9=T -> L6            PC: S > E
    negate: S <= E                   -> E = 2026-12-31
It7 input: S = 2026-12-01, E = 2026-12-31
    path: D9=F, every entry D10-D13=F -> J5, J5, J5, L7
    negate D13: ED > E               -> E = 2026-12-05
It8 input: S = 2026-12-01, E = 2026-12-05
    path: 9 Dec entry D13=T -> J4    result AU0001, AU0002
    negate D12: ED < S               -> S = 2026-12-02
It9 input: S = 2026-12-02, E = 2026-12-05
    path: 1 Dec entry D12=T -> J3    result AU0002
    negate D11: EA != A              -> A = edit
It10 input: A = edit, S = 2026-12-02, E = 2026-12-05
    path: 1 Dec and 9 Dec entries D11=T -> J2, 5 Dec entry -> J5
    negate D10: EU != U              -> U = manager
It11 input: U = manager, A = edit, same dates
    path: 5 Dec entry D10=T -> J1    result []
It12 input (record): U0 = ""
    path: D2=T -> W1                 PC: U0 empty
    negate: U0 given                 -> U0 = manager, A0 = "view"
It13 input: U0 = manager, A0 = "view"
    path: D2=F D3=T -> W2            PC: A0 not an action
    negate: A0 an action             -> A0 = add
It14 input: U0 = manager, A0 = add
    path: D2=F D3=F -> W3
It15 input (query): R = manager, no filters (U, A, S and E not given)
    path: D6=F D7=F D8=F D9=F (each filter skipped), every entry
          D10-D13=F -> J5, J5, J5, L7    result AU0001, AU0002, AU0003

All leaves have been run and there is nothing left to negate.
The tests are in aaa192/test/whitebox/concolic_testing/test_r8_audit_log.py.
```

## Category partition

Specification: `aaa192/test/blackbox/category_partition/r8_audit_log.tsl`.
Two parameters and one environment, 4 error choices and 1 single choice.
Frames: 4 errors + 1 single + (1 x 3 x 1) = 8 frames, one test per
frame in `test_r8_audit_log.py` in the same package.
