# X330 plan: split the support registry, and check each scope against its study both ways

Rev 3, 2026-12-25

Code is cited at cleverly-tmle `36e56a91`. `R` is `src/cleverly/_support_rows.py` (10,985 lines). No label, limit, note,
estimate, interval, refusal or study result changes. No study runs. There is no theory, estimand or new option, so the
template's sections 0, 2 and 5 do not apply, and every plot and assessment operation is unchanged because each reads the
registry through the same names and gets equal values.

## 1. Scope

Two pull requests, both named X330.

- **Part A, the split.** `R` keeps its path and joins the rows. The rows move to the new package
  `src/cleverly/_support_families/`, one module per estimator family. It merges first, because batches C, K and L and the
  open branches wait for it.
- **Part B, the two-way checks.** Tests only (section 5). The waiting branches do not edit these tests, so they need not wait.

A hand-written scope that part B finds wrong gets its own row. X330 records it and leaves the label.

## 2. How part A stays free of changes

The move is done by a script, `rows/X330/split_registry.py`, so it can run again on a newer main in a minute. Nothing is
retyped by hand. `R` has three kinds of content:

| content | what the script does |
| --- | --- |
| row builders | moves each one whole. `_long_rows` (R:5899, 972 lines) is a run of `rows += [...]` statements, each holding rows of one family. The script cuts it between statements into 13 builders, and each one repeats the short local names it reads |
| tables keyed by row id | moves each entry, with the comment above it, to the module of the family that builds the row |
| shared code, and tables with no row id | one module each (section 3) |

Three facts decide the design:

1. **Row order is behaviour.** `_classify` (`_support.py:4205`) names the nearest row, and a tie goes to the first. So
   `_support_rows.py` lists every builder in today's order.
2. **Readers and tests look names up on `cleverly._support_rows` at call time** (`_support.py:4137`, `_design_width.py`,
   `longitudinal/estimator.py`, `_node_widths.py`, `estimators/base.py`), and tests patch them there. Every public name stays
   there, and so do the functions that read the joined tables.
3. **Two study records list the path** `src/cleverly/_support_rows.py` as a module of their run, and
   `test_method_evidence.py:761` requires the file to exist. So the path stays. This is why `R` does not become a package.

## 3. The modules

`_support_rows.py` holds the ordered list of builders, the join of the family tables, `_with_shortfalls`, `_with_targets`,
`POINT_ROWS`, `LONGITUDINAL_ROWS` and `point_ratio_study`. In `_support_families/`:

| module | holds |
| --- | --- |
| `_build.py` | `point_row`, `long_row`, `rows_over`, `merge_rows`, `default_options`, `RatioCell`, and each name that two families or more read |
| `_limits.py` | `DESIGN_WIDTH_LIMIT`, `CLUSTER_WIDTH_CAP`, `LEARNED_RULE_DESIGN`, `OPTION_ALLOWLIST` |
| `_exempt.py` | `EXEMPT_STUDIES`, `UNMAPPED_BAND_CELLS` |
| `_theory.py` | `TheoryAnchor`, `FAMILY_THEORY` |
| `_tmle.py` | the `T` rows not named below, and the shift pairs |
| `_drtmle.py`, `_ctmle.py`, `_adaptive_iptw.py` | `D`, `C` and `AI` |
| `_projection.py` | `T49`, `T50` and the projection band |
| `_sampling.py` | `T56`, `T59`, two-phase and case-control |
| `_riesz.py` | `RZ01` to `RZ05` |
| `_ltmle.py` | `G01` to `G08`, `G11` to `G13`, `G19` to `G21`, `G27`, `G43`, `G44`, `G47`, `G55` to `G57`, `G64`, `G67`, `G68` |
| `_sdr.py` | `G23` to `G26`, `G38` |
| `_mtp.py` | `G10`, `G35`, `G36`, `G39` to `G41` |
| `_ipsi.py` | `G33`, `G34`, `G37` |
| `_survival.py` | `G14` to `G18`, `G30` to `G32`, `G45`, `G48` to `G51` |
| `_hazard.py` | `G60` to `G63`, `G65` |
| `_gformula.py` | `G28`, `G29` |
| `_structural.py` | `G42`, `G66` |
| `_long_horizon.py` | `G46` |

A name that one family reads moves to that family. The rule is applied by the script.

**Family tables.** `FAMILY_TABLES` in `_support_rows.py` names the 21 tables that a family may define, each for its own rows.
Splitting could lose an entry silently, so the import raises on a key that two families define, on a mapping that is not in the
list (a misspelt or private table), on a family table in a shared module, and on an entry that names no row or whose half of
the registry does not read the table. A test covers what the import cannot see (section 4).

The targets that several rows share are local names today (`two_visits`, `held_five`). Each family repeats the ones it uses,
so an edit for one family cannot widen the label of another.

## 4. Tests of part A

1. **Identity.** `tools/registry_dump.py` writes the rows in order with every field, every table by key, and the source of
   every function, as canonical text with sets sorted. It runs on the merge base and on the head. The two must be equal byte for
   byte. It leaves out import paths and the key order of a table, which no code reads. It lists the comment lines
   separately, so a lost comment shows.
2. **The dump can fail.** 99 single changes to the split tree (the first entry of every table removed, two builders swapped, a
   builder dropped, one digit of a limit, one visit of a target) each change the dump or stop the import.
3. **Every support case.** `case_labels.py` classifies each case of `tests/studies/support_cases.py` in both trees, then again
   with the engine, the weighting, the dependence and the options changed one at a time. The 2,826 lines of label, row, nearest
   row, conditions and width must be equal.
4. **Kept in the suite.** `tests/unit/test_support_registry_layout.py` checks that every builder of a family is listed once, that
   each table entry names a row its own family builds, that every module is joined, and each import-time refusal, with a control.
   A limit or target altered later fails the existing study tests, not this one.
   A committed snapshot of the registry is not kept. Every row that changes a label would have to edit it, which is the
   conflict this row removes. [The scope](scope.md) allows an equivalent test; the pull request records the digests of the two
   dumps.

## 5. Part B: one source for what a study measured

Scope item 2 offers a generated table or a two-way test. The choice is the **two-way test**. A generated table would make
`src/` depend on a generator that imports the studies, and its diff would be as large as the entry it replaces. The tests
already check most tables both ways. The gaps, corrected by the review:

| table | a wider entry without a study fails | a study result without an entry fails | part B |
| --- | --- | --- | --- |
| `BAND_CELLS` | only that the cell exists and passed | yes | require that the cell's own fit has the row's key |
| `POLICY_CELLS` | `passed` is read for 12 of 14 cells | no | derive both directions from the passed option rows |
| `STUDIED_POLICY_MAPS` | form only | yes | compare with the maps that the row's own cases fit |
| `RESTRICTED_CALIBRATIONS` | `passed` is read for the in-sample rows only | no | read `passed` for all, and list every passing restricted-mean cell |
| `POINT_RATIOS` | against the artifacts | no | list every scored log-ratio cell of the cited studies |
| measured bands | yes | no | list every passing band cell with a member no check scored alone |
| `STUDIED_TUNERS` | `G41.sdr` is compared with a literal | the same | read its pair from the study |
| point `STUDIED_DESIGNS` | one pair by equality, the rest by membership | no | equality for every pair |
| `kind_families` of a row | no | no | compare with the families of the estimands in the cells that license the kind |
| the `T21_*` grid constants | tests repeat 20 and 320 as literals | the same | read them from the study's declaration |

The other tables that license a label (targets, `T_BAND_CELLS`, `PROJECTION_BAND_CELLS`, `STUDIED_SHIFT_PAIRS`,
`CLUSTER_LIMITS`, `CLUSTER_COUNTS`, `STUDIED_G_BOUNDS`, `BAND_OPTION_DRAWS`, longitudinal `STUDIED_DESIGNS`,
`LEARNED_RULE_DESIGN`, `EXEMPT_STUDIES`) are checked both ways already.

**A lost entry can widen a label.** This holds for `SHORTFALLS`, a longitudinal `TARGETS` entry, `STUDIED_POLICY_MAPS`,
`STUDIED_TUNERS` and `STUDIED_SHIFT_PAIRS`. Existing tests fail on each loss: `test_support_dispositions.py`,
`test_measured_target_inventory.py`, `test_policy_map_label.py` and `test_measured_targets.py`. Part B adds a mutation to each
of these that has none. For every other table a missing entry reads `experimental`.

**What part B leaves out, with the reason.** A check that places every passing cell of every study on a row would need a
new hand list. No `properties.csv` states the target or row of its cells: 485 of the 1,207 passing calibration cells are
named by no citing row, and 224 of those are point cells that no declaration resolves. The studies whose declaration does
give the target are in the inventory already. The 242 point rows that declare no targets keep their family axis as their scope. Giving point
studies a declared target per cell is new work, and opens its own row when part B closes.

The checks live in `tests/unit/test_support_scope_sources.py`, in the `once` tier with an entry in `tests/tiers.py`. Each reads
the study's declaration or its committed artifact, never a new hand list of results, and has one mutation in each direction. The
notes and `MEASURED_LIMITS` explain a label and never widen one, so part B leaves them.

## 6. How an open branch carries its edits over

[carry-over.md](carry-over.md) has the commands. The branch first merges the last main commit before the split, then the
split commit itself, and compares the two dumps there. Only then does it merge the current main, whose later registry
changes would make the dumps differ.

## 7. Order

Plan review and challenge; script and dump; part A review; run the script again on main after PRs 1318 and 1321, and X54 S-l3
if it is open by then; CI; merge; tell the open branches and set batches C, K and L to `free`; part B. X316's branch
also edits `R`, is on hold, and carries over by section 6. Part A must be on main by 2026-12-27 16:35 UTC.
