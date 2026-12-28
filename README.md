# Stock Control System (CO7095 Group Project)

Backend stock control system for a small building-supplies business.
Python only, text menu, JSON file storage. No GUI, no database.

Public repository: https://github.com/scientifictooffi/Stock-Control-System

Team and packages:

| Member | Student ID | Area | Code | Tests |
|---|---|---|---|---|
| Member 1, Yerlan Aubakirov | ya148 | Products P1-P9 | `stock_control/products/` | `ya148/test/` |
| Member 2, Bhone Pyae Thwe | bpt5 | Stock movements M1-M9 | `stock_control/movements/` | `bpt5/test/` |
| Member 3, Abishek Bantumalli | ab1409 | Purchasing S1-S9 | `stock_control/purchasing/` | `ab1409/test/` |
| Member 4, Abdulkarim | aaa192 | Reports and users R1-R9 | `stock_control/reporting/` | `aaa192/test/` |

## 1. What you need

- Python 3.9 or later (tested on 3.9, 3.11 and 3.12). The program itself
  uses only the standard library.
- PyCharm (Community or Professional).
- `coverage` from `requirements.txt`, only needed for the coverage reports.

## 2. Unzip and open in PyCharm (Percy Gee lab, Windows)

1. Copy the submitted `Stock-Control-System.zip` to a local folder, for
   example `C:\Users\<you>\Documents`.
2. Right-click the zip, **Extract All...**, keep the suggested folder name,
   **Extract**. The result is a folder that contains `main.py`,
   `README.md`, `requirements.txt`, `stock_control\` and the four test
   packages `ya148\`, `bpt5\`, `ab1409\`, `aaa192\`.
3. Start PyCharm. On the welcome screen choose **Open** (inside PyCharm:
   **File > Open**), select the extracted folder, the one that contains
   `main.py`, and click **OK**. If PyCharm asks "Trust project?", choose
   **Trust Project**.
4. Interpreter, if PyCharm did not create one on its own:
   **File > Settings > Project: Stock-Control-System > Python Interpreter >
   Add Interpreter > Add Local Interpreter > Virtualenv Environment > New**,
   base interpreter = the lab Python, **OK**.
5. Open the **Terminal** tab at the bottom of PyCharm. It opens in the
   project root (the prompt ends with `Stock-Control-System>`). Install the
   one extra package:
   ```
   pip install -r requirements.txt
   ```
6. So that the PyCharm test runner resolves imports, right-click the top
   folder in the Project tree and choose **Mark Directory as > Sources
   Root**. The terminal commands below do not need this step.

Every command in this file is run from the project root, the folder that
contains `main.py`.

## 3. Run the program

In PyCharm: right-click `main.py` in the Project tree, **Run 'main'**.
In the terminal:

```
python main.py
```

The program asks for a login, then shows a numbered menu with all 36 user
stories (1-9 = P1-P9, 10-18 = M1-M9, 19-27 = S1-S9, 28-36 = R1-R9). Type the
number, answer the prompts, `0` saves and exits. Data is written to
`data/stock.json`; delete that file to start again from the demo data.

On first start the store is empty, so `stock_control/seed.py` loads a small
demo data set: three users, two warehouses, five categories and six
products (for example `PIP-0001`, `TAP-0001`, `CAB-0001`).

| Username | Password | Role |
|---|---|---|
| `admin` | `admin123` | admin |
| `manager` | `manager123` | manager |
| `clerk` | `clerk123` | clerk |

Warehouses: `MAIN`, `NORTH`. Categories: Plumbing, Electrical, Timber,
Tools, Fixings.

Short demo path: log in as `admin`; `1` add a product (SKU `TAP-0002`,
category `Plumbing`, price `12.5`); `4` search for `tap`; `6` set stock
levels for `TAP-0002`; `10` receive stock into `MAIN`; `11` issue some;
`30` stock level report; `0` exit.

## 4. Run the tests

All tests use the standard `unittest` module, no pytest. Each member has
one package per technique, named as the brief requires:

```
<student_id>/test/blackbox/<technique>/
<student_id>/test/whitebox/<technique>/
```

for example `ya148.test.blackbox.category_partition`. Every test file
starts with a docstring naming the story, the function, the technique and
the tools used.

### 4.1 Everything, one member at a time

```
python -m unittest discover -t . -s ya148
python -m unittest discover -t . -s bpt5
python -m unittest discover -t . -s ab1409
python -m unittest discover -t . -s aaa192
```

Expected: every run ends with `OK`. Counts at submission time:

| Package | Tests |
|---|---|
| ya148 | 1631 |
| bpt5 | 1550 |
| ab1409 | 611 |
| aaa192 | 1014 |
| **Total** | **4806** |

Add `-v` to list every test with its result.

### 4.2 One technique at a time (what the marking asks for)

Black-box, Member 1 as the example; swap the student ID for the others:

```
python -m unittest discover -t . -s ya148/test/blackbox/equivalence_partitioning -v
python -m unittest discover -t . -s ya148/test/blackbox/boundary_value_analysis -v
python -m unittest discover -t . -s ya148/test/blackbox/category_partition -v
python -m unittest discover -t . -s ya148/test/blackbox/random_testing -v
```

White-box:

```
python -m unittest discover -t . -s ya148/test/whitebox/statement_coverage -v
python -m unittest discover -t . -s ya148/test/whitebox/branch_coverage -v
python -m unittest discover -t . -s ya148/test/whitebox/path_coverage -v
python -m unittest discover -t . -s ya148/test/whitebox/condition_testing -v
python -m unittest discover -t . -s ya148/test/whitebox/loop_testing -v
python -m unittest discover -t . -s ya148/test/whitebox/mutation_testing -v
python -m unittest discover -t . -s ya148/test/whitebox/symbolic_execution -v
python -m unittest discover -t . -s ya148/test/whitebox/concolic_testing -v
```

One story only, for example P7:

```
python -m unittest discover -t . -s ya148 -p "test_p7*"
```

In PyCharm: right-click a technique folder in the Project tree, for example
`ya148/test/blackbox/category_partition`, and choose
**Run 'Unittests in category_partition'**. Results appear in the Run tool
window with a green or red bar.

### 4.3 Test coverage

Line and branch coverage of each member's own code with `coverage.py`
(Lecture 9):

```
coverage run --branch --source=stock_control/products   -m unittest discover -t . -s ya148
coverage report -m
coverage run --branch --source=stock_control/movements  -m unittest discover -t . -s bpt5
coverage report -m
coverage run --branch --source=stock_control/purchasing -m unittest discover -t . -s ab1409
coverage report -m
coverage run --branch --source=stock_control/reporting  -m unittest discover -t . -s aaa192
coverage report -m
```

Coverage of one technique on its own:

```
coverage run --branch --source=stock_control/products -m unittest discover -t . -s ya148/test/whitebox/branch_coverage
coverage report -m
```

`coverage html` writes `htmlcov/index.html`; open it in a browser for the
line-by-line view. In PyCharm the same thing is **Run with Coverage** on any
test folder.

### 4.4 Mutation testing

Each `mutation_testing` package holds normal unittest files, one test per
mutant, plus the mutant lists. For Member 1 the whole experiment can be
rerun from the terminal:

```
python -m ya148.test.whitebox.mutation_testing.run        # all P stories
python -m ya148.test.whitebox.mutation_testing.run 7      # one story
```

The runner writes each mutant into the module file, runs that story's
tests in a separate process and restores the file. The saved log is
`docs/evidence/ya148_mutation_results.txt`.

### 4.5 Tools used to build the tests

- TSLGenerator (Lab 8) for category partition: the `.tsl` spec and the
  generated `.frames.txt` sit next to each test file, for example
  `TSLgenerator -s p7_calculate_price.tsl > p7_calculate_price.frames.txt`.
- Pynguin 0.48 (Lab 9) for random testing, run once per module with
  `--algorithm RANDOM --seed 0`; the generated cases were rewritten as
  `unittest` classes in `random_testing/`. Pynguin is not needed to run the
  tests and its raw output is not part of the submission.
- `coverage.py` for statement and branch coverage.
- Symbolic execution and concolic testing (Lecture 11): trees, path
  conditions and iteration lists are in `docs/research/<ID>_<function>.md`;
  the tests are in `symbolic_execution/` and `concolic_testing/`.

### 4.6 Saved results

`docs/evidence/` holds verbose test runs, coverage reports and the
mutation log saved at submission time, so the numbers in the report can be
checked without rerunning anything.

## 5. Troubleshooting

- `ModuleNotFoundError: No module named 'stock_control'`: the command was
  not run from the project root. `cd` to the folder with `main.py` and keep
  `-t .` in the `unittest discover` command.
- `'coverage' is not recognized`: run `pip install -r requirements.txt` in
  the PyCharm terminal, or write `python -m coverage ...` instead of
  `coverage ...`.
- PyCharm shows red imports but the tests pass: do step 6 of section 2
  (Mark Directory as Sources Root) and let PyCharm re-index.
- The program starts with a login error or an empty menu: delete
  `data/stock.json`; the demo data is created again on the next start.

## 6. Project layout

```
main.py                         text menu only, no business logic
requirements.txt                coverage
stock_control/
  models.py                     shared dataclasses (Product, Category, ...)
  store.py                      in-memory Store passed to every function
  seed.py                       demo data for a fresh start
  products/    (Member 1)       catalogue, search, categories, levels, pricing, importer, units
  movements/   (Member 2)       receiving, issuing, adjustments, transfers, stocktake, batches, reservations, returns, history
  purchasing/  (Member 3)       suppliers, orders, approval, receiving, alerts, reorder, selection, performance
  reporting/   (Member 4)       auth, reports, valuation, analysis, audit, storage
ya148/ bpt5/ ab1409/ aaa192/    test packages, see section 4
docs/research/                  symbolic execution and concolic testing write-ups
docs/evidence/                  saved test runs, coverage and mutation logs
docs/sprints.md                 sprint calendar
data/                           stock.json is created on first save
```

## 7. Development rules used during the project

- One user story = one GitHub issue = one branch (`feature/<ID>-...`) = one
  pull request reviewed by another member. Branches are never deleted.
- Each function's docstring lists its **Rules**; those are the
  specification for all black-box tests.
- Logic functions are pure: no `input()` or `print()` inside
  `stock_control/`.
- PEP 8, checked with PyCharm inspections and `pycodestyle`.
- Package names `ya148`, `bpt5`, `ab1409`, `aaa192` are the four student
  user IDs required by the brief.
