# RM39b2 plan: the property phase records a fitting failure (rev 2)

Row: `docs/roadmap.md#rm39-keep-a-study-run-alive-through-a-failed-replicate`, part b2. Parent
plans: `RM39b-plan.md` rev 2 (section 1's b2 row, section 9, sections 12-14, decisions OQ1-OQ5,
Q-b1-Q-b3) and `RM39-plan.md` rev 3.2 (sections 4.4, 4.5 and 5). This file makes the b2 row an
implementation plan against the b1 head, `claude/rm39b-2cuzj7` at `8b41dfd` (PR #285, not yet
merged). That head merged `origin/main` at `63c09c7`, which brought RM40b's `drtmle_one_wrong`
study and its two property families. Where this file and a parent disagree, this file holds, and
section 15 lists each difference with its reason. Binding decisions are not re-opened: Q1-Q9, B2,
B3, M1-M3, Q-d, OQ1-OQ5, Q-b1-Q-b3. Rev 2 folds in every finding of `RM39b2-plan-review.md`
(F1-F18, D3). Section 16 maps each finding to the place that handles it.

## 0. What b2 delivers, in one paragraph

A recordable error in a property fit costs one replicate of the cells that fit feeds, not the
run. Every property loop goes through `fit_replicates`, so it gets b1's classifier, row check,
systematic prefix, checkpoints and kill retry. The driver collects the records, and one helper
stamps `failed_replicates` on the final rows. `require_complete` becomes `require_accounted`:
it accepts a cell that is short by exactly its recorded failures and refuses any other gap. Each
property module declares `FAILURE_BOUND` (0.0 everywhere). The accounting turns a cell red when
its failures exceed the bound, or when a declared clause of a shared family fails under its
worst-case candidates (RM39-plan 4.5). Study-local families read `failures not accountable` until
a study declares a non-zero bound (D3). The driver publishes `property-failures.csv` and
`property-failure-accounting.csv` only when a failure exists. The red-cell ledger names the
accounting. With no failure, every artifact is byte-identical to today. The RM39 row then leaves
the roadmap.

## 1. Base and scope

- Base: `origin/main` after #285 merges (OQ-7). Until then, nothing in this plan starts. The
  implementation recounts the inventory on that merged main (OQ-7).
- Branch: a fresh `claude/rm39b2-*` from that main.
- In scope: every `generate_property_rows` in `tests/studies/*properties*.py` and its shared
  generators, `run_cells`, `require_complete`, `calibration_controls`,
  `property_verdicts._at_verdict_budget`, `fitted_rate_row`, the property branch of the driver,
  `red_cells.py`, docs, and the roadmap.
- Out of scope, and all-fatal by design:

  | item | why it stays as is |
  | --- | --- |
  | the eight `failure_probe` functions | they count failures for a design probe and catch for that purpose only (b1) |
  | `tests/canonical/repair_property_seeds.py:184-207` | it refits through `run_replication` and refuses any failure. A seed repair must reproduce every replicate |
  | `learned_rule_run._property_harness_check` (`:91`, called at `:170`) | it runs outside the driver's collector, so a failure there raises (section 4.1) |
  | `src/` | no change is needed (section 4.3) |
  | every R file | no property row reaches R (section 3.3) |

  No study is regenerated. No gated reference file changes, so no provenance ledger row is needed.

## 2. What ships at the b1 head (verified at `8b41dfd`)

`properties.py`, `replication.py`, `regenerate.py` and `red_cells.py` are unchanged from
`9c2fb07`, so the line references below still hold. `property_verdicts.py` gained the RM40b rules.

| where | behavior |
| --- | --- |
| `tests/studies/evidence/replication.py:427-511` `fit_replicates` | classifier in the worker, `validate` hook (`invalid_result`), systematic prefix per `cell_of`, checkpoints under the ambient root, kill retry, "every replicate failed" stop. Returns `Outcomes` (`values`, `failures`) |
| `replication.py:123-167` `invalid_rows(rows, coverage=)` | the OQ5 row rules. Reads only the columns present |
| `replication.py:271-283` `_record` | `group_id = <label>/<cell>/r%09d`, `scenarios = cell` |
| `replication.py:468-474` | a reused label is refused only when a checkpoint directory exists |
| `replication.py:385` `_pool` | `Parallel(n_jobs=max(2, jobs))`: no fit runs in the driver process |
| `replication.py:576-582` `_RowCheck(rows_at)` | the b1 row check reads `value[rows_at]` when the worker returns a tuple |
| `src/cleverly/validation/simulation.py:839-932` `run_replication` | the draw outside the handler; a recordable fit error returns `ReplicationFailure(..., call)`; any other error raises |
| `simulation.py:1000-1002` `CoverageStudy.run` | refuses replicates that report different `alpha` |
| `tests/studies/evidence/properties.py:224-285` `run_cells` | one `CoverageStudy` per cell; drops failures; stamps `failed_replicates = result.n_failed` |
| `properties.py:320-409` `replicate_row`, `control_row` | stamp `failed_replicates = 0` |
| `properties.py:471-527` `require_complete` | refuses any `failed_replicates > 0` or short cell. Callers: `summarize_cells` (:582), `property_verdicts._at_verdict_budget` (:640), `repeated_crossfit_properties.py:201`, and five unit tests in `test_evidence_framework.py:648-692` |
| `property_verdicts.py:612-652` `_at_verdict_budget` | `require_complete` on the ladder (`:640`), then refuses a rung with fewer rows than the verdict budget (`:643-647`), keeps `head(V)` by replicate and rewrites `requested_replicates`, not `failed_replicates` |
| `property_verdicts.py:809-868` `calibration_controls` | the `noise_control` draw is `rng.normal(size=len(noisy))` after the loop, on the surviving rows |
| `property_verdicts.py:490` `fitted_rate_row` | hard-codes `failed_replicates = 0` |
| `property_verdicts.py:1613-1720` `one_wrong_inference_verdicts` | rules C, V, F per cell, and rule G growth rows built from NaN (`failed_replicates` NaN in the committed file) |
| `tests/canonical/regenerate.py:1032-1069` `_property_artifacts` | `generate_property_rows(n_jobs)`, then `summarize_properties(rows)`. No cache, no checkpoint, no record |
| `regenerate.py:1186-1189` | the optional failure names are fixed from the primary records before the property phase runs |
| `tests/studies/evidence/red_cells.py:767-779` | a property row is red by "its own rule" or "the family's joint clause". No accounting |
| committed artifacts (66 studies) | every `property-replicates.csv.gz` has `failed_replicates = 0`, no short cell, and finite, positive `estimate` and `std_error`. The smallest cell requests 400 replicates |
| committed `noise_control` rows | 140 cells in 38 studies. In every one, the noise equals the label's stream drawn in ascending `replicate` order (checked by script). Indexing the noise by replicate id (section 5.4) moves no byte |

## 3. Inventory

### 3.1 Loop shapes

The registry holds 66 studies and 66 property modules, plus two shared generators
(`categorical_longitudinal_properties`, `weighted_longitudinal_properties_common`). Shape counts
are `RM39b-plan.md` section 13 plus `drtmle_one_wrong` (E1). The implementation recounts them
with an AST scan on the merged main and commits `RM39b2-inventory.md`. It has one row per module:
shape, key, `cells_of`, `DERIVED_CELLS`, draw split or declared deviation (F5), every loop label,
cross-key pairs, module-local pairing sites, identity mode, and each family's accountability.

| shape | count | key | cells a key feeds | examples |
| --- | ---: | --- | --- | --- |
| A `run_cells` only | 9 | `(cell, replicate)` | one | `canonical_properties`, `multi_arm_drtmle_properties`, `stacked_cvtmle_properties` |
| B batch plus a side loop | 3 | as A, plus the side loop's own key | one (A); several (side) | `multi_arm_tmle`, `ctmle_oat_per_arm`, `repeated_crossfit` (fixed-sample `repeat_stability`) |
| C thin adapter over a shared generator | 4 | the generator's | several | `categorical_ltmle*`, `weighted_ltmle*` |
| E1 hand-rolled | 36 | `(Cell, replicate)` or a fit-set tuple | one, or a fit set's cells | `drtmle_properties`, `cde_tmle_properties`, `drtmle_one_wrong_properties` (block keys; the `paired` block fits several settings on one draw) |
| E2 hand-rolled plus a probe | 7 | a fit-set tuple | several, plus derived controls | `point_survival_properties` |
| E3 own failure counting | 2 | `few_cluster_crossfit`: `(sizes, J, replicate)`. `clustered_few_cluster`: `(sizes, J, replicate, fit)` after b2 (F6) | three arms per fit; `clustered_few_cluster` fits up to five estimators per draw, 3 or 4 cells each | both |
| E4 stratified | 4 | a batch tuple | several, plus derived controls | `stratified_tmle_properties` |
| empty | 1 | none | none | `learned_rule_cvtmle_boundary_properties` |

Second loops, each with a declared label (F16):

| loop | where | b2 |
| --- | --- | --- |
| `failure_probe` (8) | design probes | out of scope |
| `generate_smoke_property_rows` (9) | `ctmle_oat_per_arm`, `default_band`, `mar_arm_indexed_cvtmle`, `mar_natural_course_cvtmle`, `multi_arm_tmle`, three `stratified_*`, `stratified_tmle` | no test calls any of them. Delete seven. Keep the two that READMEs call (`tmle_mar_natural_course_cvtmle/README.md:54`, `tmle_mar_arm_indexed_cvtmle/README.md:59`) and route them through the helper with `checkpoint=None` |
| per-size pools | `longitudinal_mtp_properties.py:865-870` | `properties/n<size>`, one call per size (F17) |
| main, recursion and curve loops | `ltmle_competing_properties.py:512, 529, 396`; `ltmle_survival_properties.py:468, 481, 389` | `properties`, `properties/recursion`, `properties/curve` |
| side loops after a batch | `repeated_crossfit_properties.py:194` (`properties/repeat_stability`); `stacked_cvtmle` (a second `PropertyBatch`, `properties/fold_policy`) | `properties/<name>` |
| C-shape loops | inside `categorical_longitudinal_properties` and `weighted_longitudinal_properties_common` | the generator's labels, recorded per adapter |

### 3.2 Special cases

| module | today | b2 |
| --- | --- | --- |
| `few_cluster_crossfit` (E3) | `except Exception` and a non-finite check count a failure; the summary then refuses the study | the `try` goes. `draw=` takes the sample (`fit_cell` splits into draw and fit). A recordable error is a `fitting_failure`. A non-finite `estimate` or `std_error` is an `invalid_result` through the row check (OQ5 on property rows; review m9). Any other error stops the run. The `reference_df` assertion stays fatal |
| `clustered_few_cluster` (E3, F6) | one key `(sizes, J, replicate)` draws once and loops over `fits_at(J)` (up to five fits, `clustered_few_cluster_tmle.py:78-84,131-135`), each with its own `try` (`clustered_few_cluster_properties.py:215-284`) | key `(fit, sizes, J, replicate)`, ordered `(sizes, J, replicate, fit)` so row order does not move. The draw goes to `draw=` (the same seed, so the same frame per fit). One failure costs one fit's 3 or 4 cells, as today, not the draw's 16. `cells_of` includes `t_j_minus_2_reference` only for `tmle_cv_evaluation` |
| `known_mechanism_properties.py:186` (OQ-4, F13) | writes `bootstrap.n_failed` into `failed_replicates`. A non-zero value makes the summary refuse | `_bootstrap` writes `n_failed` to a side column `bootstrap_failed_draws`. The `extra=` rule of the row check records a row with a non-zero value as `invalid_result` ("the bootstrap lost N draws"). The generator drops the column before `REPLICATE_COLUMNS`, and the row writes 0. The helper owns `failed_replicates` |
| `calibration_slope_warning`, `omitted_variable_bound`, `full_refit_bootstrap`, `mar_arm_indexed_cvtmle` | build rows by hand with `failed_replicates = 0` | unchanged; the driver stamps the column |
| `full_refit_bootstrap`, `learned_rule_cvtmle`, `drtmle_composite` artifacts | extra row columns (`bootstrap_failed`, `solver_warnings`, `rounds`, ...) | a clause on an extra column is study-local. It is not accountable until the study declares it with S10 (section 7.3) |
| `repeated_crossfit_properties.py:201` | `require_complete` on the `repeat_stability` rows | `require_accounted` |
| `_at_verdict_budget` (F1) | `require_complete` on the ladder; refuses a rung with fewer than `V` rows; `head(V)` | `require_accounted` on the full ladder. The length refusal becomes "`requested_replicates >= V`" (a middle rung with `requested == V` that lost one id has `V - 1` rows and must not refuse). The rung keeps ids `< V`, never refills from a later id, and sets `failed_replicates = V - len(rung)` (the lost ids below `V`). A loss at an id `>= V` leaves the rung's verdict at 0 failures and shows on the slope row. Ladders: `drtmle_properties.py:101,127` (2,400 / 800 / 2,400, `V = 800`), `multi_arm_drtmle_properties.py:79,84` (73,000 / 600 / 73,000, `V = 600`) |
| rate and growth rows (F15) | `fitted_rate_row` writes 0. `one_wrong_inference` growth rows write NaN | `fitted_rate_row` writes the sum of its rungs' stamps (0 with no failure). `correct_properties` sets a growth row's `failed_replicates` to the sum over its two rungs only when that sum is non-zero, so NaN stays NaN with no failure |
| `ctmle_selector_properties.py:180-183`, `multi_arm_ctmle_selector_properties.py:162-168` (F3) | raise "not paired" when the `selector_necessity` arms differ | both go through `paired(left, right)` (section 5.3) |

### 3.3 Does a property loop feed a reference?

No. No property row, sample or truth leaves Python, and no R runner reads one, so no property
failure induces a `paired_input_missing` record. Pairing inside the property phase takes three
forms:

| pairing | where | effect of a lost replicate |
| --- | --- | --- |
| same key | arms that one fit writes: necessity arms, `t_reference`/`iid_t_control`, the `drtmle_one_wrong` `paired` block's settings and their `q_wrong_g_known` twins | every arm loses the same replicate. Pairs stay aligned |
| derived | `shrunken_se_control` and `noise_control` from a calibration positive (38 studies) | the controls lose the base's replicate. The noise is indexed by replicate id, so no other row moves (section 5.4) |
| cross key | cells with equal `seed` in `run_cells` (shared sample stream), modules with a `seed_key`, and the `selector_necessity` arms of the two selector studies (`collaborative`/`empty_control`; `greedy`/`ordered`/`discrete`/`empty_control`) | one arm can lose a replicate the other kept. The paired helpers read the intersection (section 5.3). The accounting counts the union, through the aligned construction of b1 M2 (section 7.3) |

The inventory grep for module-local pairing covers `"not paired"`, `array_equal(... "replicate"
...)`, and `np.column_stack` over two cells' estimates. At `8b41dfd` the first finds only the two
selector sites and the helpers in `properties.py:459, 797, 851`.

## 4. Recording

### 4.1 `fit_properties` (`replication.py`, new)

```python
def fit_properties(
    keys: Sequence[Hashable],
    fit_one: Callable[[Any, Any], Any],
    *,
    cells_of: Callable[[Any], Sequence[str]],
    cell_of: Callable[[Any], str],
    replicate_of: Callable[[Any], int],
    n_jobs: int,
    label: str = "properties",
    draw: Callable[[Any], Any] | None = None,
    rows_at: int | None = None,
    derived: Mapping[str, Sequence[str]] = {},
    extra: Callable[[Any], str | None] | None = None,
    seed_of: Callable[[Any], int | None] | None = None,
    checkpoint: Path | Literal["ambient"] | None = "ambient",
) -> list[Any]
```

- It calls `fit_replicates` with `validate=_PropertyRowCheck(rows_at, extra)` and returns
  `Outcomes.values`: the successes, in key order. `rows_at` is b1's argument
  (`replication.py:576-582`), so a worker that returns `(rows, failures)`, `(rows, bool)` or
  `(rows, result)` needs no adapter (F13). The check applies `invalid_rows(coverage=False)`,
  which reads only `estimate` and `std_error`, plus `extra` (`known_mechanism`'s bootstrap rule).
- `cell_of(key)` is the systematic cell: the fit set or the property cell. `cells_of(key)` lists
  the `property/cell` names whose rows the key writes, derived controls included.
  `fit_replicates` gains `scenarios_of=` (default `cell_of`). The record then holds
  `scenarios = ";".join(cells_of(key))` and `group_id = <label>/<cell_of(key)>/r%09d`.
- `cells_of` check (F4): on every successful key, the `property/cell` pairs in the returned rows
  must equal `cells_of(key)` minus the derived cells. A module declares its derived cells once,
  as `DERIVED_CELLS` (base cell to its controls), and passes it as `derived=`. `reconcile`
  reads the same declaration. A mismatch raises at once, so it stops a fast test that calls
  `generate_property_rows(budget=2)` and a declared run in its prefix phase.
- Draw (F5): where a worker's body separates, the sample moves to `draw=`, so a law defect
  raises outside classification. This holds for the E3 modules, the shared generators, the
  `replication_payloads` users, the fit-set modules and `drtmle_one_wrong` (`_sample`, then
  `_rows`). Each remaining module is a declared deviation in the inventory and in
  `method-benchmarking.md`. Its limit is the 20-replicate systematic prefix and the bound.
- Records go to the ambient collector (`replication.recording()`, a context manager the driver
  opens around the property phase; OQ-2). With no open collector, a recorded property failure
  raises `RuntimeError("a property failure outside the regeneration driver has no record
  file")`. Tests, diagnostics and the out-of-scope drivers (section 1) keep all-fatal behavior.
- Labels: `properties` for the main loop and `properties/<name>` for every other loop
  (section 3.1). b1 refuses a reused label only under a checkpoint directory, so the fast tier
  checks uniqueness too (section 10).
- Workers: `longitudinal_mtp` passes its memory cap per size. `_pool` keeps `max(2, jobs)` so no
  fit runs in the driver, so a size whose cap is 1 can run two fits (F17). The kill retry absorbs
  an out-of-memory worker at a cost in time. `method-benchmarking.md` states this interaction.
- Otherwise the worker bodies move unchanged. `map_parallel(worker, payloads)` becomes
  `fit_properties(keys, adapter(worker), ...)`. `adapter` splats a tuple key as `map_parallel`
  does, so `keys == payloads`.

### 4.2 `run_cells`

- `run_cells(cells, estimator, *, n_jobs, label="properties")` calls `fit_properties` once over
  all `(cell, replicate, seed)` keys, where `cell` is the `PropertyCell`. `fit_one` builds the
  cell's `CoverageStudy` and calls `study.run_replication(replicate, seed)`. Keys therefore do not
  pickle a `CoverageStudy` into each task (F18).
- When `run_replication` returns a `ReplicationFailure`, `fit_one` raises the private
  `replication._Recorded(failure)`. `_fit` records it as a `fitting_failure` with the failure's own
  `call` and message, and does not re-classify it (the classifier already ran).
- `run_cells` keeps `CoverageStudy.run`'s check that every replicate of a cell reports one
  `alpha` (`simulation.py:1000-1002`), over the survivors (F18).
- The rows are byte-identical: same seeds, same draw, same order. `failed_replicates` is
  written 0, and the driver stamps it (section 5.1).
- `PropertyBatch.run` passes `label=f"properties/{self.name}"`.

### 4.3 Classification and limits

Unchanged from b1 (`cleverly.validation._failures`). The b1 limits carry over, and the docs
repeat them for the property phase. A `LongitudinalError` raised for a configuration is recorded,
and the systematic prefix or "every replicate failed" stops it. A library error re-raised by a
nested `joblib` call is fatal. Property fits run with inner `n_jobs=1`, so the second limit is not
reachable today. A draw inside `fit_one` (a declared F5 deviation) can turn an intermittent law
defect into a counted failure. No `src/` change.

## 5. Stamping, `require_accounted`, pairing and derived noise

### 5.1 Stamping (`tests/studies/evidence/property_failures.py`, new)

`stamp(rows, records) -> rows` sets `failed_replicates` of each `(property, cell)` to the number
of records whose `scenarios` name that cell. With no record, it returns `rows` unchanged, so the
bytes do not move. Only the driver and tests call it. No module writes the column.

### 5.2 `reconcile(rows, records)` and `require_accounted(rows)`

- `reconcile` (driver and fast tier): per cell, the surviving ids and the recorded ids are
  disjoint and together are `0 .. requested_replicates - 1`. A record naming an unknown cell, a
  short cell with no record, and a recorded id that also survived are refused. It reads
  `DERIVED_CELLS` for the derived controls. The per-key check of section 4.1 catches a wrong
  `cells_of` first.
- `require_accounted(rows)` replaces `require_complete` at all three callers and in the unit
  tests. Per cell: `requested_replicates` and `failed_replicates` are each one integer; ids are
  unique and in range; and `len(group) + failed == requested`. When `failed > 0`, at least two
  replicates survive (a spread needs two). With `failed == 0` it accepts exactly what
  `require_complete` accepted, a complete one-replicate cell included (F14).
- A summary of a short cell is a complete-case summary. Its `passed` is never published as is:
  the driver applies the accounting (section 7.5), and the fast tier checks that the committed
  `properties.csv` equals the corrected summary.

### 5.3 Paired helpers

`paired_displacement`, `se_ratio_deficit_interval`, `paired_spread_ratio_interval` and
`coverage_gain_interval` take a new `paired(left, right)` step. It calls `require_accounted` on
both arms and then reads the replicates both arms kept. A misalignment that the stamps do not
explain still refuses. `coverage_gain_interval` already merges on `replicate`, so it gains only
the check. The two selector sites (section 3.2) call `paired` in place of their own refusal. The
`drtmle_one_wrong_properties.py:327-333` twin call is covered through
`paired_spread_ratio_interval`.

### 5.4 Derived noise (F2)

`calibration_controls` draws the `noise_control` noise for the whole requested range and indexes
it by replicate:

```python
size = int(base["requested_replicates"].iloc[0])
noise = rng.normal(scale=..., size=size)[base["replicate"].to_numpy()]
```

It first asserts that the base rows of each label hold unique ids in `0 .. size - 1`, in
ascending order. `Generator.normal` consumes the stream in order, and every committed base is
in ascending order (section 2), so no committed byte moves. A lost base replicate then changes no
other `noise_control` row. The inventory grep for post-loop draws sized by a surviving row count
found no other site; the implementation repeats it.

## 6. `FAILURE_BOUND` per property module

| item | rule |
| --- | --- |
| declaration | every property module (66) defines `FAILURE_BOUND: float`. A shared generator's adapters each declare their own |
| default | `0.0` in every module (OQ-3) |
| range | `0 <= FAILURE_BOUND <= 0.05` (a2 Q3). A test checks it for every registered study |
| allowance | per cell: `floor(FAILURE_BOUND * requested_replicates + 1e-9)`. Cells carry their own budgets, so the record-level `allowed()` does not fit. A record that names several cells counts once in each |
| manifest | `configuration.property_failure_bound` only when the bound is non-zero. The fast tier checks "equal when declared, absent otherwise" |
| raising | a declaration for the next run only, made in that study's regeneration PR, which also adds the study's family rules (D3). A study whose run shows a property failure may not raise its bound (a2 Q3) |

Why 0.0: no committed property run lost a replicate (section 2), so any value is consistent with
the evidence. A non-zero value would change `manifest.json` and need a regeneration. A bound
declared after a run is the post-hoc choice that a2 Q3 forbids. At 0, one failure gives a red
cell, not a refused run (a2 Q1). At 0 the gate returns `bound exceeded` before it reads a leg
(`failures.py:733-746`), so no committed study reaches the worst-case legs until one declares a
bound (F7, D3).

## 7. Accounting

### 7.1 The gate

The rule is a2's (`failures._gate`). A cell is red when its failures exceed its allowance, or
when a clause that passed at the complete cases fails under one of its candidates. The reasons
are reused: `within bound`, `bound exceeded`, `worst case fails`, `complete case fails`,
`failures not accountable`. The accounting only turns cells red. It never rescues a cell. No
witness column: no implementation fits a lost property replicate, so nothing can be reported
about it.

### 7.2 Statistic types and their candidates

A family's verdict is a tree of clauses over summary columns. Each clause reads one statistic
type. Each type has one candidate set from RM39-plan 4.5. `k` is the cell's lost count, and the
survivors define the range. Every bootstrap in a candidate uses the verdict's own seed, so the
`k = 0` candidate reproduces the complete case (F18).

| type | summary columns | candidates for the `k` lost values | exact or enumerated |
| --- | --- | --- | --- |
| S1 bias interval | `bias_ci_*`, `bias_equivalent`, `bias_discriminated`, `alternative_bias_*` | errors at every vertex split `j = 0..k` between the survivor min and max, with the scale held at its complete-case value (`failures._bias_slack`). A two-sided control's `discriminated` must hold on the side of the complete-case bias (m14). A one-sided clause holds on its declared side | exact (convex in the errors) |
| S2 coverage rate | `coverage_ci_*` | `covered = 1` for `j` of the `k`, every `j = 0..k`. Needed in full: the root-n control's "resolve" rule is a disjunction, and it can fail at an intermediate `j` only | exact |
| S3 rejection rate | `rejection_ci_*` (`type_i_error`, `power`, `warning_rate`) | `rejected = 1` for `j` of the `k`, every `j` | exact |
| S4 SE ratio, point | `se_ratio` | the a2 set: SEs at the survivor max with estimates at the survivor mean; SEs at the survivor min with estimates at each vertex split | enumerated |
| S5 SE and efficiency ratio intervals | `se_ratio_ci_*`, `efficiency_*_ci_*` | the S4 set, each through `ratio_intervals` with the verdict's own seed | enumerated |
| S6 rate slope | `slope_ci_*` of `root_n_rate` | per lost rung, the spread at its attainable max (the vertex split with the largest SD) or its min (the survivor mean). For `reported`, the SEs at the survivor max or min. Each rung takes the side that pushes the slope up, then the side that pushes it down: two candidates | enumerated |
| S7 coverage gain | `coverage_gain_ci_*` | each lost paired difference at -1, then each at +1. Exact with complete arms. With a cross-key pair it is conservative: a fill can be infeasible for the arm that survived (section 7.3) | exact, or conservative across keys |
| S8 SE-ratio deficit | `se_ratio_deficit_*` | the product of the two arms' S4 sets (`(k+2)^2` bootstraps) | enumerated |
| S9 paired spread ratio | `spread_ratio_ci_*`, `projection_sd_ratio_ci_upper` | for an upper-bound clause: the numerator at each vertex split, the denominator at the survivor mean. The reverse for a lower-bound clause | enumerated |
| S10 extra column mean | e.g. `bootstrap_failed_fraction` | the lost rows' share at the survivor max (min for a floor) | exact (a mean) |
| not accountable | every `*_displacement`, `maximum_identity_difference`, `maximum_static_difference`, the `rmse_ratio` of `selector_necessity`, every slope or growth row built across cells without a declared joint rule | none. The cell is red when it lost a replicate | 4.5 "no rule" |

- A record that writes several cells imputes each cell by its own candidates (4.5). A
  disjunction inside one type is evaluated whole for each candidate. A disjunction across types
  makes the family not accountable.
- When `truth_varies_by_replicate`, the candidates fill errors, the lost row's truth is the
  cell's mean truth, and its estimate is truth plus error.
- Cost (4.5 m10): S5 at bound 0.05 and 2,400 replicates is `k = 120`, so 123 bootstraps of
  10,000 for each lost calibration cell. Candidates run in sequence inside a cell, and cells run
  in parallel. The PR body states each study's cost when a run has failures.

### 7.3 Family rules (D3)

b2 ships rules for the shared families only. A family is shared in a study when a function in
`property_verdicts.py` computes its whole verdict there. A study that adds a conjunct after the
shared call (for example `composite_drtmle_properties.py:566-573` on `corrected_mar_inference`)
makes that (study, family) study-local. The inventory decides each pair.

Each rule is a declared `FamilyRule` in `property_verdicts`. The thresholds are the code's own
names (`margins.coverage_floor`, `UNION_MODEL_SE_BAND`, ...), never copied numbers. Each clause
declares its target: the rows whose `passed` or `property_passed` it feeds (F9).

| family (committed studies) | shared function | clauses by role, and target | accountable in b2 |
| --- | --- | --- | --- |
| `double_robustness` (36); `cde_robustness`, `mar_robustness`, `robustness_contract`, `corrected_mar_inference` where no conjunct is added | `robustness_verdicts` | positive: S1 equivalent, S4 in the union band. control: S1 discriminated (m14), S4. Each to its own `passed` | yes |
| `root_n_and_efficiency` (45) | `apply_shared_verdicts` | positive: S2 floor, S4 sanity, S1. control: S2 resolve disjunction (`:309-311`) | yes |
| `root_n_rate` (45) | `apply_shared_verdicts` via `fitted_rate_row` | S6 in the slope band, to the rate row | yes |
| `type_i_error` (37), `power` (39), `warning_rate` (1) | `apply_shared_verdicts`, `warning_rate_verdicts` | S3 (and S2 floor for `type_i_error`); both roles of `warning_rate` | yes (OQ-5) |
| `interval_calibration` (55), its `shrunken_se_control` and `noise_control` | `calibration_verdicts` | S5 in the calibration band, S2 in its band, S5 efficiency where declared | yes |
| `simultaneous_coverage` (18) | `simultaneous_coverage_verdicts` | positive: S2 in band. control: S2 upper | yes |
| `crossfit_overfitting` (14), `clustered_inference` (4) | `_paired_cell_verdicts` | positive: S5, S2. control: S5 upper. S7 gain to `property_passed` only (`:1268-1276`) | yes |
| `few_cluster_reference` (2) | `few_cluster_reference_verdicts` | positive: S1, S2. control: S5 upper | yes |
| `double_robust_contraction` (2) | `contraction_verdicts` at the verdict budget | each rung: S2, with `failed = V - len(rung)` (section 3.2). The contraction slope rows: not accountable (F1) | rungs yes; slope no |
| every other verdict family: `generated_design`, `repeat_stability`, `randomizer_projection`, `known_mechanism_accuracy`, `bootstrap_coverage`, `treatment_score_necessity`, `estimand_weighting`, `mechanism_requirement`, `ordinary_targeting`, `treatment_complete_case`, `one_wrong_inference`, and each study-local (study, family) pair | module code | none in b2. S8, S9 and S10 ship as types with synthetic controls (p8-p10) for the study that later declares a bound | no, until a study declares a non-zero bound; its regeneration PR adds the rule and its differential test |
| the 16 families with a `*_displacement` column (`targeting_necessity` (27), `weight_necessity`, `rule_necessity`, `fold_locality`, ...), `correction_necessity`, `selector_necessity`, `natural_course_identity`, `static_reduction` | none | no (4.5; OQ-6) |
| `fold_policy`, `cluster_aggregation_rule`, `in_sample_agreement`, `variance_direction`, `one_wrong_reported` (role `diagnostic`) | no verdict | no accounting row. The stamp is the record |

Cross-cell clauses (F9). A cross-cell clause is accountable only through a declared joint
candidate rule (S7, S8, S9). Any other cross-cell clause is not accountable. In b2 only S7 has a
shared family. For a cross-key pair, the joint candidate uses b1 M2's aligned construction: the
real value where an arm survived, the fill where it was lost. A joint clause that is "every cell
of the family passes" follows its cells.

For the later `drtmle_one_wrong` rule (F8, recorded here, not built): C is S5 lower edge, S2
floor and S1; V is S2, S1 and S4; F is S1 one-sided on `predicted_signs[stem]` plus S4 in
`UNION_MODEL_SE_BAND`; G (growth) has no type and stays not accountable.

### 7.4 `property-failure-accounting.csv`

`PROPERTY_ACCOUNTING_COLUMNS`: `property`, `cell`, `role`, `requested`, `failed`, `rate`,
`bound`, `allowed`, `leg`, `complete_case`, `worst_case`, `imputation`, `leg_passed`,
`gate_passed`, `reason`. One row per (cell, clause), after one `failure bound` row. A rate row
(`root_n_rate`) is its own cell: `failed` is the sum over its rungs, and the bound applies per
rung. A not-accountable cell has one `failure bound` row and one `failures not accountable` row.
`complete_case` and `worst_case` hold the clause slack (the a2 convention). No new seed stream:
candidates use the verdict's own seed (section 7.2).

### 7.5 Correction

`correct_properties(summary, accounting)` sets `passed = False` or `property_passed = False` on
exactly the targets of each failing clause (section 7.3). A not-accountable or `bound exceeded`
cell sets its own `passed` and, when the family's joint clause follows its cells,
`property_passed`. It also writes growth-row stamps (section 3.2). It adds no column, so a
summary with no failure is unchanged.

## 8. Driver, artifacts and the fast tier

### 8.1 `_property_artifacts`

1. `with replication.recording() as recorded: rows = generate_property_rows(n_jobs)`.
2. `records = property_failures.frame(recorded)` (`FAILURE_COLUMNS`, `implementation` = the
   subject, sorted by group id), or `None`.
3. `rows = stamp(rows, records)`, then `reconcile(rows, records)`.
4. `summary = summarize_properties(rows)` (complete case), then
   `accounting = property_accounting(rows, records, summary, module=properties, record=...)`,
   then `summary = correct_properties(summary, accounting)`.
5. Write `property-replicates.csv.gz` and `properties.csv` as today. When `records` exist, also
   write `property-failures.csv` and `property-failure-accounting.csv`. Otherwise unlink stale
   copies, as the primary phase does. The unlink does not run on the `--skip-properties` path
   (F18).
6. The manifest's artifact list is built after this step. Today it is fixed at
   `regenerate.py:1186-1189`, before the property phase, so the code moves.
7. `--skip-properties` copies the two new files when they are committed.
8. The "statistical property" gate reads the corrected summary. No new gate is needed.

Checkpoints: the ambient root (b1) holds the property labels too, so a killed property phase
resumes. `--fresh` and `--refresh-python` already remove `checkpoints/`.

### 8.2 Fast-tier recompute (from committed artifacts only)

| test (in `test_method_evidence.py` unless named) | asserts |
| --- | --- |
| manifest hashes | the set gains the two property files when they exist |
| presence parity | `property-failures.csv` exists if and only if `property-failure-accounting.csv` exists |
| reconcile | `reconcile(rows, records)` passes for every study |
| stamps | each cell's committed `failed_replicates` equals its record count |
| accounting recompute | `property_accounting` from the committed rows and records equals the committed file (`rtol 1e-12`). It runs only for a study with records, so it costs nothing today |
| summary recompute | `_property_summary` becomes `correct_properties(summarize_properties(rows), accounting)` and must equal `properties.csv` |
| bound | `FAILURE_BOUND` in `[0, 0.05]`; manifest `property_failure_bound` iff non-zero |
| declared rules | every (study, family) in a committed `properties.csv` resolves to a shared `FamilyRule`, to not accountable, or to `diagnostic`. A study with a non-zero bound has a rule for each of its verdict families that is not in 4.5's "no rule" list (D3) |
| reproduction | each shared rule, evaluated on the committed complete-case summary, reproduces every target's `passed` and `property_passed` exactly |
| differential (F10) | for a sample of studies per shared family, perturb the committed rows (scale `std_error`, shift `estimate`, flip `covered` and `rejected` on a share of rows) until verdicts flip. The rule evaluated on `summarize_properties(perturbed)` must equal the module's own `passed` and `property_passed` on every perturbation. This is what catches a missing conjunct or an unbound threshold (OQ-1) |

## 9. Red-cell ledger and claims

- `red_cells.frames` also loads `property-failure-accounting.csv` (empty when absent).
- `red_rows`, property branch: a cell red by its own clauses at the complete cases keeps "its own
  rule" or "the family's joint clause". A cell red only by its accounting reads `failure
  accounting: <reason>`, and the measured text gains `, failures k of R (<reason>)`.
  `verdict_count` is unchanged.
- `claims.py`: `property_cells_passed` already reads the published `passed` and
  `property_passed`, so it counts the corrected verdicts. No new aggregate (none is cited).
- `docs/technical-reference/method-evidence/red-cells.md` is regenerated. It does not change
  today.

## 10. Byte identity (RM39b-plan section 9, b2 part)

`tests/canonical/python_phase_identity.py` gains `--phase properties`. The base is a worktree of
the merge base (main after #285). The head runs with prefix 1, so the two-call split runs.

| mode | studies | compares |
| --- | --- | --- |
| budget | the 20 modules with `budget=` and the 2 with `replicates=` (`calibration_slope_warning`, `omitted_variable_bound`), at 2. `learned_rule_cvtmle`'s `cap=` joins them if it caps replicates (checked at implementation) | the rows' CSV bytes, base and head |
| batches | the `run_cells` studies, through `sampling_batches()` with each cell at 2 replicates (A, B) | the rows' CSV bytes |
| payload (F11) | all 66 | `map_parallel` is patched in every module that binds it, the two shared generators included. The patch captures every call in order, with its payloads, `n_jobs` and worker source, and returns a sentinel list of the right length, so later loops still run and nothing is fitted. The head patches `fit_properties` the same way. Payloads, keys, `n_jobs` and the call sequence must be equal. Worker sources must be equal except in a listed set: the E3 modules, `known_mechanism`, and every module that F5 (draw split) or F6 touches |
| labels (F16) | all 66, inside the payload and budget modes | every `fit_properties` label per module is recorded and unique |
| `--fail R` (F2, F4, F12) | the budget and batches studies, plus every `calibration_controls` module that either mode reaches, head only | `LinAlgError` forced on replicate `R` of every `properties*` label. `requested_replicates` is clipped to the run budget before `reconcile` (`stratified_tmle`, `stratified_drtmle` and `mar_attributable` keep the declared value under `budget`). The rows must equal the no-failure rows minus each record's cells at `R`, with every `noise_control` row unchanged. The stamps and the records must match, and `reconcile` must pass |

Five studies of different shapes also run the budget mode at 21 replicates with the real prefix.
The log goes to the plans repo as `RM39b2-identity.log`. Any difference stops the row.

## 11. Docs

| file | change |
| --- | --- |
| `docs/development/method-benchmarking.md` | replace the `property phase` row with rows for: property records and the two files; `FAILURE_BOUND` (per module, default 0, range, per-cell allowance); `require_accounted`; multi-cell keys (a fit costs every cell it writes); `DERIVED_CELLS`; cross-key pairs read the intersection; the S1-S10 candidate table; shared versus study-local families (D3); no refill at a verdict budget; the draw-inside deviations (F5); the `known_mechanism` bootstrap rule as an extension of OQ5's row rules (OQ-4); the memory-cap interaction (F17); the b1 classifier limits for the property phase |
| `docs/technical-reference/method-evidence/how-to-read.md` | name `property-failures.csv` and `property-failure-accounting.csv` |
| `docs/development/testing-strategy.md` | "Resume a study run": the property phase checkpoints. The identity script's `--phase properties` |
| `docs/roadmap.md` (F18) | delete the RM39 row of the priority table (`:43`), the sentence "RM39 keeps 0.1 by user decision" and the RM39 section. RM41 moves from 0.2 to 0.1. The tier table's row b (`:170`) reads "no open row". No other page links the anchor (checked) |
| `tests/canonical/*/README.md` | the two READMEs that call a smoke generator keep working (section 3.1) |
| `docs/architecture-invariants.md` | no change. It states nothing about a lost property replicate (checked by grep); recheck at implementation |
| docstrings | `run_cells`, `require_accounted`, `fit_properties`, `calibration_controls`, `fitted_rate_row`, the two E3 modules, `known_mechanism_properties`, `_at_verdict_budget`, the paired helpers |
| ledger | `python -m tests.prose`, judge each finding, `python -m tests.prose --update`; `nox -s docs` |

## 12. Tests and mutation controls

New `tests/unit/test_property_failures.py` (synthetic records and rows, as
`test_failure_accounting.py` does).

Leg controls (F7). Each of p1-p10 runs at a synthetic bound with `failed <= allowed`, so the gate
reads the legs. Each must read `worst case fails`, not `bound exceeded`, and must be green under
the complete-case rule (shown by the same cell through `summarize_properties` alone). Each has a
paired deliberate mutation: the leg is monkeypatched to its complete-case value, and the cell must
turn green.

| id | control |
| --- | --- |
| p1 | an `interval_calibration` cell whose coverage band holds on the complete cases and breaks when the lost replicates miss (S2) |
| p2 | a bias cell that passes only because the SD-scaled margin grew under a vertex fill (S1, held scale) |
| p3 | a `double_robustness` control whose candidates discriminate on opposite sides (S1, m14) |
| p4 | a calibration SE-ratio interval broken through its upper edge (S5) |
| p5 | a `root_n_and_efficiency` control whose resolve rule holds at `j = 0` and `j = k` and fails at an intermediate `j` (S2, full enumeration) |
| p6 | a `root_n_rate` slope pushed out of its band by the signed rung extremes (S6) |
| p7 | a `crossfit_overfitting` coverage gain pushed below its threshold by -1 fills (S7), once with complete arms and once across keys (aligned construction) |
| p8 | a deficit that only the product of both arms' fills breaks (S8, synthetic family) |
| p9 | a spread ratio pushed above its boundary (S9, synthetic family) |
| p10 | an extra-column share pushed over its cap (S10, synthetic family) |

Other controls:

| id | control |
| --- | --- |
| p11 | a `targeting_necessity` cell and a study-local family cell, each passing on the complete cases, read `failures not accountable` at a synthetic bound |
| p12 | bound: `floor(b * R_cell)` failures pass, one more is `bound exceeded`, on two cells of different budgets |
| p13 | a cross-key pair where each arm lost a different replicate: the helpers read the intersection, and a misalignment with no stamp still refuses. One case runs a `run_cells` study's cross-key necessity pair, and one runs each selector site (F3) |
| p14 | `_at_verdict_budget` with a lost id below `V` does not take a later replicate; the rung's `failed` is 1 |
| p14b | `_at_verdict_budget` with a lost id `>= V`: the summary completes, and the rung's `failed` is 0 (F1) |
| p14c | `_at_verdict_budget` on a middle rung with `requested == V` that lost one id: no refusal, `failed` is 1 (F1, found in rev 2) |
| p15 | differential: removing one conjunct or moving one threshold of a shared rule makes the differential test fail (F10) |
| p16 | `calibration_controls`: dropping base replicate `i` leaves every other `noise_control` row unchanged, and unsorted or duplicate base ids refuse (F2) |
| p17 | a sampler that raises `LinAlgError` in `draw=` stops the run (F5) |

Recording and plumbing:

- `fit_properties`: no failure gives `map_parallel`'s output; a multi-cell key's record names
  every cell; a key whose rows differ from `cells_of` minus `DERIVED_CELLS` raises at once (F4);
  `rows_at` reads a tuple return (F13); a failure with no open collector raises; the systematic
  prefix runs per fit set.
- `run_cells`: rows equal today's on a toy estimator; a recordable error becomes a record with
  the `ReplicationFailure`'s `call`; a non-recordable error raises; mixed `alpha` refuses.
- E3: a non-finite SE is an `invalid_result`; a `TypeError` stops the run; the `reference_df`
  assertion stops the run. `clustered_few_cluster`: one failed fit costs only that fit's cells
  (F6). `known_mechanism`: a non-zero `bootstrap_failed_draws` is an `invalid_result`, and the
  published row carries 0.
- `fitted_rate_row` writes the rung stamp sum; a growth row is stamped only when non-zero (F15).
- `require_accounted` (F14): four of the five `test_evidence_framework.py:648-692` cases move to
  it unchanged. `test_a_lost_replication_stops_the_summary` inverts: a stamped short cell (2 of 3,
  `failed = 1`) is accepted, and a new case shows that the same cell without the stamp stops the
  summary. Further cases: a stamp that does not match the gap, fewer than two survivors with
  `failed > 0`, and an accepted complete one-replicate cell.
- Driver: a toy study end to end with one property failure. Both files exist and are hashed,
  the cell is red with `bound exceeded`, and the run completes. A `--skip-properties` run keeps
  committed failure files.
- Red-cell ledger: a synthetic accounting-red property cell routes through `red_rows` and
  `findings` and requires an owner row.

## 13. Order of work, commits and the PR

| commit | content | check after it |
| --- | --- | --- |
| 1 | `fit_properties`, `scenarios_of`, `rows_at`, the `cells_of` check, the collector, `_Recorded`, and their tests | `test_replication.py` |
| 2 | `property_failures.py`: `stamp`, `reconcile`, `require_accounted`, the paired step; callers moved, the two selector sites included; `_at_verdict_budget`; `fitted_rate_row`; `calibration_controls` noise index | `test_evidence_framework.py`, `test_property_failures.py` |
| 3 | the accounting: types S1-S10, shared `FamilyRule`s with targets, `correct_properties`, p1-p17 | same |
| 4 | driver, artifacts, manifest, `--skip-properties`, `red_cells`, fast-tier tests (differential included) | `test_method_evidence.py`, `test_red_cell_ledger.py` |
| 5 | `run_cells` and shapes A, B, C | each touched module's fast tests |
| 6 | shapes E1, E2, E4, side loops with labels, draw splits, `DERIVED_CELLS`; delete seven smoke generators and route two | same |
| 7 | E3 (`clustered_few_cluster` re-keyed), `known_mechanism`, `FAILURE_BOUND` in all 66 modules | same |
| 8 | identity script modes; runs in the background; log to the plans repo | every study `identical` |
| 9 | docs, roadmap, prose ledger | `nox -s docs` |

Then ruff over the whole tree, mypy, and the fast suite (`pytest -q -n auto --dist loadgroup`,
background). One PR, `RM39b2: the property phase records a fitting failure`, with the inventory,
the identity summary and the family table in its body. An implementation review follows, at
Opus medium unless a blocker that is not obvious needs Opus high. Merge after CI is green, under
the project's merge rule, and only after #285 has merged. About 85 files.

## 14. Decisions

Rev 2, taken by the row's cloud session under the progression rule:

| id | question | decision |
| --- | --- | --- |
| F1-F18 | the review's remediations | every one adopted. Section 16 maps each to its place. Where a remediation offered a choice: F5 takes both (split where separable, declare the rest); F17 states the interaction and keeps `max(2, jobs)`; F18 roadmap moves RM41 to 0.1; F18 S5 uses the verdict's own seed |
| D3 | rules for every family, or only the shared ones | ship the engine, S1-S10, the shared-family rules and the mutation controls. Study-local families read `failures not accountable` until a study declares a non-zero bound, and that study's regeneration adds its rule (section 7.3) |
| OQ-1 | worst case by declared clause trees, or by re-running `summarize_properties` on imputed rows | clause trees, conditional on the perturbation-based differential test (F10, section 8.2). A re-run breaks the held scale and imputes columns jointly |
| OQ-2 | an ambient collector, or a `PropertyResult` return from all 66 generators | the collector (as Q-b3 chose the ambient checkpoint root). Outside it, a property failure stays fatal |
| OQ-3 | `FAILURE_BOUND` value | `0.0` in every module. Raise it only with a regeneration, which adds the study's rules (D3) |
| OQ-4 | `known_mechanism_properties` puts the bootstrap's `n_failed` in `failed_replicates` | an `invalid_result` record through a side column and the `extra=` rule (section 3.2). It extends OQ5's row rules, and `method-benchmarking.md` says so. The cause is a `cleverly` bootstrap, not study code, so b1 review F3's objection does not apply |
| OQ-5 | RM39-plan 4.5 lists "warning rate" with no rule. In the property phase it is a Clopper-Pearson bound on the `rejected` indicator | accountable as S3 |
| OQ-6 | a displacement rule for the 16 necessity families | not in b2 (4.5 binding). No follow-up row unless a red cell needs one |
| OQ-7 | base: main after #285 merges, or stack now | after #285 merges. Recount the inventory on the merged main, because the head already moved once (F8) |
| OQ-8 | one PR, or b2a (helper and accounting) and b2b (the 66 modules) | one PR. The commit order isolates the engine from the module migrations |

## 15. Differences from the parent plans

| parent | here | why |
| --- | --- | --- |
| RM39-plan 5: `replicate_row`/`control_row` take `failed` | the rows write 0; the driver stamps the column from the records | one writer for the column. Derived controls are stamped as well |
| RM39-plan 5: `generate_property_rows(n_jobs=..., checkpoint=...)` | the ambient checkpoint root and the ambient collector | Q-b3; OQ-2 |
| RM39-plan 4.4: `allowed = floor(b * record.replicates)` | per cell: `floor(b * requested_replicates)` | property cells carry their own budgets |
| RM39-plan 4.5: warning rate has no rule | S3 | OQ-5 |
| RM39-plan 4.5: property worst-case legs for every family with a rule | rules for the shared families only; study-local families are not accountable until a bound is declared | D3. At bound 0 no leg is reachable (F7), so a study-local rule would be untested code |
| RM39b-plan 1: "each hand-rolled family declares `FAILURE_BOUND`" | every property module declares it, `run_cells` modules included | one rule per study, and the manifest records it |
| RM39b-plan 9: modules without `budget=` rely on the structural rule | the payload mode checks every loop's keys, `n_jobs` and worker source for all 66 | cheap, and it replaces an argument with a check |
| RM39b-plan 12: "the draw is outside classification" | true where the draw separates; the remaining hand-rolled modules are declared deviations | F5. The prefix and the bound limit a constant cause |
| RM39b-plan 13 note: E3 "nothing moves" | a non-finite value is an `invalid_result`; `clustered_few_cluster` is keyed per fit | review m9; F6. Committed bytes still do not move |

## 16. Rev-2 changelog

| finding | severity | handled in |
| --- | --- | --- |
| F1 `_at_verdict_budget` above the verdict budget | HIGH | 3.2 (row `_at_verdict_budget`), 7.3 (contraction row), 12 p14, p14b, p14c. Rev 2 also found that a middle rung with `requested == V` refuses at `:643-647` on any loss; the same row fixes it |
| F2 `noise_control` re-draw | HIGH | 2 (verified byte-neutral on 140 cells), 3.3, 5.4, 10 (`--fail R`), 12 p16 |
| F3 module-local pairing refusals | HIGH | 3.2, 3.3 (grep), 5.3, 12 p13 |
| F4 `cells_of` witness | MEDIUM | 4.1 (`cells_of` check, `DERIVED_CELLS`), 5.2, 12 |
| F5 draw inside the classified stage | MEDIUM | 4.1 (draw), 4.3, 11, 12 p17, 14, 15 |
| F6 `clustered_few_cluster` per-fit key | MEDIUM | 3.1 (E3 row), 3.2, 12 |
| F7 mutation controls at bound 0 | MEDIUM | 6, 12 (leg controls at a synthetic bound, paired mutations) |
| F8 stale inventory (66 modules, RM40b families) | MEDIUM | header, 2, 3.1 (E1 36), 6, 7.3 (`one_wrong_inference`, `one_wrong_reported`, later rule F and G), 10, 13 |
| F9 cross-cell clauses and targets | MEDIUM | 7.2 (S7), 7.3 (targets, cross-cell paragraph), 7.5 |
| F10 reproduction test is blind | MEDIUM | 8.2 (differential row), 12 p15, 14 OQ-1 |
| F11 payload mode stops at the first loop | MEDIUM | 3.1 (second loops), 10 (payload row) |
| F12 `reconcile` under a budget run | LOW | 10 (`--fail R` row) |
| F13 worker return shapes; `n_failed` mechanics | LOW | 4.1 (`rows_at`, `extra`), 3.2 (`known_mechanism`), 14 OQ-4 |
| F14 `require_accounted` statements | LOW | 5.2, 12 (`require_accounted` cases) |
| F15 rate rows publish 0 | LOW | 3.2 (rate and growth rows), 7.5, 12 |
| F16 loop labels | LOW | 3.1, 4.1, 10 (labels row) |
| F17 memory cap under the driver | LOW | 4.1 (workers), 11 |
| F18 factual and scope errors | LOW | 1 (out-of-scope drivers), 3.1 (nine smoke generators), 4.2 (alpha check, key carries the cell), 7.2 and 7.4 (seed), 7.3 (16 displacement families, `fold_locality`), 8.1 step 5, 11 (roadmap) |
| D3 narrow the family rules | decision | 0, 6, 7.3, 8.2, 14, 15 |
| OQ-1, OQ-4, OQ-7 conditions | decision | 14 |
