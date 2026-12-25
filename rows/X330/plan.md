# X330 plan: split the support registry, and check each scope against its study both ways

Rev 5, 2026-12-25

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
already check most tables both ways. Part B closes the gaps below.

**The rule for every check.** An expectation may read the registry only for the studies and cells that a row cites. It never
reads the scope it checks, the row's limits, or a label the row produced. It comes from one of three sources:

- **artifact**: a committed `summary.csv` or `properties.csv` of the study;
- **declaration**: a constant or a cell map of the study module;
- **study fit**: one fit of the cell, run by the study's own property loop. The test replaces
  `replication.fit_replicates`, runs one key of each group that fills a wanted cell, and records the key that the package gives
  the classifier. Nothing in an artifact states the key. A trial read all default-band cells this way, in under 10 seconds for
  most studies. A `band-t-reference` cell is fitted through `band_t_reference_properties.fit_cell`.

| scope | source | the check, both ways |
| --- | --- | --- |
| `BAND_CELLS`, `T_BAND_CELLS` | study fit | the fit of each cell reads its row. (Checked today for the studies that a band row cites. The new check covers every study that a row cites) |
| `kind_families`, and a band, derived or bootstrap kind with no pair | study fit; for a ratio with a primary cell, the estimands in `summary.csv` | a point band compares with `band_requirement` too. `T01.continuous`, `T02.continuous` and `T05.continuous` are skipped for ratios, because no ratio of a continuous outcome is licensed; the families a kind covers equal the union of the families of the fits that license it. A kind with no pair covers every family of the row, so rows with no pair are checked too. `bootstrap_bca` is checked today |
| `POLICY_CELLS` | artifact | the entries equal the passing positive cells whose name ends in `__option`, and each cell is on the row its name gives through `tests/end_of_study_targets.py` |
| `STUDIED_POLICY_MAPS` | study's own fit through `support_cases.py` | the kinds of map in the plans or policies of the row's cases equal the entry. A case that only copies the study's configuration (`T15`, `T21`, `T23`, `T31.incremental`, `C10.*`) is read by study fit instead |
| `tilt_ratio`, `rr_delta` in a row key | the same cases | the range over the row's cases equals the entry |
| `RESTRICTED_CALIBRATIONS` | artifact and declaration | every cell passes, and every passing restricted-mean cell of a study that a row cites has an entry |
| `POINT_RATIOS` | artifact | a primary scenario that scores a ratio and is a cell of a row with the `derived` kind has an entry with those ratios, and the reverse. Property cells are compared by name with the study's cells. That a row states the limit of a red cell is checked today (`test_support_dispositions.py`) |
| measured bands | study fit and `test_measured_target_inventory._scored` | a band with a member that no cell scored alone is listed. Rows with no declared targets are named as skipped |
| `STUDIED_TUNERS` | declaration | `G41.sdr` reads its pair from the scenario it cites, not from a literal |
| point `STUDIED_DESIGNS` | declaration and artifact | the pairs equal the largest passing clustered designs past the limit. Only coverage cells count, a design that another one covers is dropped, and the number of clusters is the declared one. `T12` gives 3 columns on 80 clusters |
| `T21_*` constants | declaration | equal to the grid and target of the shift study |
| `derivative_target`, `stacked_score_learners` | cases | equal to what the study's fit holds, on every row that the option reaches |

`wald_estimands` and `band_requirement` are compared with their study today
(`test_case_control_known_prevalence_design.py`, `test_band_cell_mapping.py`). So are targets, `PROJECTION_BAND_CELLS`,
`STUDIED_SHIFT_PAIRS`, `CLUSTER_LIMITS`, `CLUSTER_COUNTS`, `STUDIED_G_BOUNDS`, `BAND_OPTION_DRAWS`, longitudinal
`STUDIED_DESIGNS`, `LEARNED_RULE_DESIGN` and `EXEMPT_STUDIES`.

**A lost entry can widen a label.** This holds for `SHORTFALLS`, a longitudinal `TARGETS` entry, `STUDIED_POLICY_MAPS`,
`STUDIED_TUNERS`, `STUDIED_SHIFT_PAIRS`, `kind_families`, `derivative_target` and `stacked_score_learners`, and for a lost
`band_requirement` or point `targets`, which `test_band_cell_mapping.py` and `test_point_measured_targets.py` check. For the first five,
existing tests fail on each loss: `test_support_dispositions.py`, `test_measured_target_inventory.py`,
`test_policy_map_label.py` and `test_measured_targets.py`. For the last three the new checks fail. For every other table a
missing entry reads `experimental`.

**Mismatches.** A check that finds one does not get looser and the label stays. The test names the exact pair of values in a
`KNOWN` table with its reason, and fails when the pair changes or no longer differs. Row X342 owns the
ones that are wider than their study. Known before the code:

- `T31` covers the bootstrap for P1 to P3, and its study scored the ATE alone. `inference/results.py` restricts the printed
  interval, so no fitted result is wrong.
- `C11.binary` covers derived ratios for a fit that holds P4, and its ratio cell scored P1 and P2.
- `T12` cites 3 columns on 40 clusters, and its own cell ran 80. The registry comment argues for the pair.
- `G08.in_sample` and `G08.cross_fitted` hold a `t` band for stochastic plans, and their `t` cells fitted static plans alone.
  The new tests found this one.
- `G33.cross_fitted` is licensed by a band over a wider grid than its tilt range. X157-F3 decided this, so it needs no row.

**What part B leaves out, with the reason.** A check that places every passing cell of every study on a row would need a
new hand list. No `properties.csv` states the target or row of its cells: 485 of the 1,207 passing calibration cells are
named by no citing row, and 224 of those are point cells that no declaration resolves. The studies whose declaration does
give the target are in the inventory already. The 242 point rows that declare no targets keep their family axis as their scope. Giving point
studies a declared target per cell is new work, and opens its own row when part B closes.

The other direction is pinned in `KNOWN` too: passing cells that no row licenses. They are the band cells of `T08`,
`D10.outcome`, `D10.outcome_treatment`, `D10.three_arm` and `T15`, and the percentile level of `G05.in_sample`, whose
difference is red. A label narrower than its study is no error.

The checks live in `tests/unit/test_support_scope_sources.py`, in the `once` tier with an entry in `tests/tiers.py`. Each check is a
function of the table it reads, and has one mutation in each direction. The
notes and `MEASURED_LIMITS` explain a label and never widen one, so part B leaves them.

## 6. How an open branch carries its edits over

[carry-over.md](carry-over.md) has the commands. The branch first merges the last main commit before the split, then the
split commit itself, and compares the two dumps there. Only then does it merge the current main, whose later registry
changes would make the dumps differ.

## 7. Order

Plan review and challenge; script and dump; part A review; run the script again on main after PRs 1318 and 1321, and X54 S-l3
if it is open by then; CI; merge; tell the open branches and set batches C, K and L to `free`; part B. X316's branch
also edits `R`, is on hold, and carries over by section 6. Part A must be on main by 2026-12-27 16:35 UTC.
