# X330 plan: split the support registry, and check each scope against its study both ways

Rev 1, 2026-12-25

Code is cited at cleverly-tmle `36e56a91`. `R` is `src/cleverly/_support_rows.py` (10,985 lines). No label, limit, note,
estimate, interval, refusal or study result changes. No study runs. There is no theory, estimand or new option, so the
template's sections 0, 2 and 5 do not apply, and every plot and assessment operation is unchanged because each reads the
registry through the same names and gets equal values.

## 1. Scope

Two pull requests, both named X330.

- **Part A, the split.** `R` becomes the package `src/cleverly/_support_rows/`, with one module per estimator family. It
  merges first, because batches C, K and L and eight open branches wait for it.
- **Part B, the two-way checks.** Tests only. It closes the gaps of section 5. It touches no file that the waiting branches
  edit, so they need not wait for it.

A hand-written scope that part B finds wrong gets its own row. X330 records it and leaves the label.

## 2. Why part A is safe to do by script

`R` has 224 top-level names and three kinds of content:

| content | what the split does |
| --- | --- |
| row builders (`_t_rows` ... `_deep_ltmle_stack_rows`) | move whole. `_long_rows` (R:5899, 972 lines) is a run of `rows += [...]` statements, so it is cut between statements into one builder per family, and each builder repeats the short local names it reads |
| tables keyed by row id (section 3) | each entry moves, with the comment above it, to the module of the family that builds the row |
| shared code and tables with no row id | one module each (section 3) |

The move is done by a script, so it can run again on a newer main in a minute. Nothing is retyped by hand.

Two facts decide the design:

1. **Row order is behaviour.** `_classify` (`_support.py:4205`) names the nearest row, and a tie goes to the first. So the
   package keeps one explicit, ordered list of builders, and the test compares the order of the rows.
2. **Tests and readers patch and read the package's own names.** `_registered_tables` (`_support.py:4137`) and the
   function-level imports in `_support.py`, `_design_width.py`, `longitudinal/estimator.py` and `_node_widths.py` read
   `cleverly._support_rows.<NAME>` at call time. The package keeps every public name, so `monkeypatch.setattr` still works.

## 3. The package

| module | holds |
| --- | --- |
| `__init__.py` | the re-exports, nothing else |
| `_build.py` | `point_row`, `long_row`, `rows_over`, `merge_rows`, `default_options`, the kind sets, the target helpers (`_levels`, `_differences`, `_curves`, `_band_over`), the band-cell names, `RatioCell` |
| `_assemble.py` | the ordered list of builders, the join of the family tables, `_with_shortfalls`, `_with_targets`, `POINT_ROWS`, `LONGITUDINAL_ROWS`, `point_ratio_study` |
| `_limits.py` | `DESIGN_WIDTH_LIMIT`, `CLUSTER_WIDTH_CAP`, `STUDIED_DESIGNS`, `LEARNED_RULE_DESIGN`, `OPTION_ALLOWLIST` |
| `_exempt.py` | `EXEMPT_STUDIES`, `UNMAPPED_BAND_CELLS` |
| `_theory.py` | `TheoryAnchor`, `FAMILY_THEORY` |
| `_tmle.py` | the `T` rows not named below |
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

**Family tables.** A family module may define any of these names, holding only its own rows: `SHORTFALLS`,
`MEASURED_LIMITS`, `BAND_OPTION_DRAWS`, `T_BAND_CELLS`, `BAND_CELLS`, `POLICY_CELLS`, `POLICY_NOTES`, `TAIL_NOTES`,
`ADAPTIVE_LEARNER_NOTES`, `STUDIED_POLICY_MAPS`, `STUDIED_TUNERS`, `STUDIED_SHIFT_PAIRS`, `CLUSTER_LIMITS`,
`CLUSTER_COUNTS`, `STUDIED_G_BOUNDS`, `STUDIED_PLANS`, `RESTRICTED_CALIBRATIONS`, `POINT_RATIOS`, `TARGETS` and
`MEASURED_BANDS`. `_assemble.py` joins them. Splitting can lose an entry silently in three ways, so the join raises at
import on each:

- a key that two families define;
- a public mapping in a family module whose name is not in the list (a misspelt table);
- an entry for a row that another family builds, or that no family builds, where today's tables hold none.

The targets that several rows share are local names today (`two_visits`, `held_five`). Each family repeats the ones it uses,
so an edit for one family cannot widen the label of another.

## 4. Tests of part A

1. **Identity, once.** `registry_dump.py` writes every public and private value of the registry as canonical text: each
   row in order with every field, each table, each function's output. It runs on the merge base and on the head. The two
   must be equal byte for byte, except the names that moved. The review reruns it. It also compares, for all cases of
   `tests/studies/support_cases.py`, the label, the reasons and the nearest row, computed from each tree.
2. **The dump can fail.** Change one entry of each table, one limit, and the order of two rows: each must show.
3. **Kept in the suite.** `tests/unit/test_support_registry_layout.py` checks the three import-time refusals of section 3,
   each with a mutation, and that each family module builds the rows of its own ids. A committed snapshot of the whole
   registry is not kept: every row that changes a label would have to edit it, which is the conflict this row removes.
4. The existing registry tests run unchanged apart from imports of private names.

Files that name the old path change with it: `tests/docs_map.py:322`, `tests/unit/test_refusal_codes.py:397`,
the module lists of `tests/studies/projection_evidence.py:873` and `projection_methods.py:724`, and the documentation pages
that link to it. Recorded manifests keep the old path, since they describe the run.

## 5. Part B: one source for what a study measured

Scope item 2 offers a generated table or a two-way test. The choice is the **two-way test**. A generated table would make
`src/` depend on a generator that imports the studies, and its diff would be as large as the entry it replaces. The two-way
test already exists for most tables. An audit of the current tests found these for the tables that widen a label:

| table | registry entry without a study fails | study result without an entry fails |
| --- | --- | --- |
| targets, `T_BAND_CELLS`, `PROJECTION_BAND_CELLS`, `STUDIED_TUNERS`, `STUDIED_SHIFT_PAIRS`, `CLUSTER_LIMITS`, `CLUSTER_COUNTS`, `STUDIED_G_BOUNDS`, `BAND_OPTION_DRAWS`, longitudinal `STUDIED_DESIGNS`, `EXEMPT_STUDIES` | yes | yes |
| `BAND_CELLS` | only that the cell exists and passed, not that its fit has the row's key | yes |
| `POLICY_CELLS` | names only; `passed` is never read | no |
| `STUDIED_POLICY_MAPS` | form only | yes |
| `RESTRICTED_CALIBRATIONS` | against a literal in the test; `passed` is never read | no |
| `POINT_RATIOS` | against a hand list | no |
| measured bands | yes | no |
| point `STUDIED_DESIGNS`, `LEARNED_RULE_DESIGN` | membership only | no |

Part B adds the missing checks in `tests/unit/test_support_scope_sources.py`. Each reads the study's own declaration or its
committed artifact, never a new hand list, and each has one mutation in each direction. The tables of text (`SHORTFALLS`,
`MEASURED_LIMITS`, the notes) narrow or explain a label and never widen one. Part B leaves them as they are.

`STUDIED_*` tables and the default stay closed as now: a scope no declaration states reads `experimental`. One test per table removes
the entry and expects that label.

## 6. How an open branch carries its edits over

1. Merge the last main commit before the split into the branch, and run `registry_dump.py` there.
2. Merge main. Git reports `_support_rows.py` as deleted by main and changed by the branch. Take the deletion.
3. Put each edited entry in the module of its row's family (section 3). Studies without a row go in `_exempt.py`.
4. Run `registry_dump.py` again. The two dumps must be equal.

The script goes in `tools/registry_dump.py` of this repo until the last branch has carried over.
On 2026-12-25 the open pull requests 1318 and 1321 change 10 and 15 lines of `R`, all in `EXEMPT_STUDIES`.

## 7. Order

Plan review and challenge; script and dump; part A review; rebuild on main after the study PRs of X54 S-l2 (1318) and X326
(1321); CI; merge; tell the open branches; part B. Part A must be on main by 2026-12-27 16:35 UTC.
