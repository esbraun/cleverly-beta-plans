# RM39b2 plan review (plan rev 1)

Read-only review of `RM39b2-plan.md` rev 1 against the code on `claude/rm39b-2cuzj7`. The plan
names `9c2fb07` as the b1 head. During this review the branch moved to `8b41dfd`, because
`origin/main` (RM40b, X29) was merged into it at 01:22, after the plan was written at 01:13. Line
references below are at `8b41dfd` unless stated. Parents read: `RM39-plan.md` sections 4.4, 4.5
and 5, `RM39b-plan.md` in full, and `RM39b1-impl-review.md`.

## Verdict

**Sound in shape, not ready to implement.** The design is right: one helper, one writer of
`failed_replicates`, a driver collector, per-cell bounds, and an accounting that only turns cells
red. The no-failure byte identity holds by construction for most modules. I found no path where
the accounting rescues a complete-case red cell.

Three HIGH findings break the "one failure costs one replicate" goal or the failure-path witness.
Each one ends a run or moves published values on a single lost replicate:

- F1: `_at_verdict_budget` crashes the summary when a contraction rung loses a replicate above
  its verdict budget.
- F2: the derived `noise_control` cells re-draw their noise when a base replicate is lost.
- F3: two module-local pairing refusals sit outside the four helpers that section 5.3 fixes.

Eight MEDIUM findings need a plan change or an explicit decision. The largest are the ones on
`cells_of`, the draw stage, the E3 grain and the mutation controls (F4 to F7), and the stale
inventory (F8).

### What I verified and found sound

| claim | evidence |
| --- | --- |
| section 2 line references (`fit_replicates`, `invalid_rows`, `_record`, `run_cells`, `require_complete`, `_property_artifacts`, `red_cells`) | `replication.py:123-167, 271-283, 427-511`; `properties.py:224-285, 471-527`; `regenerate.py:1032-1069`; `red_cells.py:767-779` all match |
| the property phase already runs inside the ambient checkpoint root | `regenerate.py:1106` wraps `_regenerate`, which calls `_property_artifacts` at `:1241` |
| no property row reaches R | no property module calls `subprocess`, `Rscript` or a reference runner (grep) |
| a lost replicate does not change the seeds of other replicates in `run_cells` | `sample_seed_streams(budgets)` depends on cell budgets only (`properties.py:258-261`) |
| S1 vertex enumeration is exact | `student_interval` upper endpoint is convex and the lower endpoint is concave in the errors, so each extreme sits at a vertex. The held scale matches a2's `_bias_slack` (`failures.py:278`) |
| S2 needs every split | the `root_n_and_efficiency` control rule is `upper < 1 - alpha OR lower >= floor` (`property_verdicts.py:309-311`). It can fail only at an intermediate `j` |
| S4 is the a2 extreme set | `se_ratio` is mean SE over the SD of the estimates (`simulation.py:349-367`). The two extremes are SE max with estimates at the mean, and SE min with the largest-SD vertex |
| no cell or property name contains `/` or `;` | scanned every committed `properties.csv`, so `scenarios = ";".join("property/cell")` parses unambiguously |
| committed cells are large | the smallest `requested_replicates` of any committed cell is 400, so the 20-replicate prefix and the two-survivor rule bind on no committed cell |

## Findings

### F1. HIGH: `_at_verdict_budget` refuses a rung that lost a replicate above its verdict budget

- Plan: section 3.2 (last row), section 12 p14.
- Evidence: `property_verdicts.py:612-652`. The function checks the full ladder, then keeps the
  first `verdict_replicates` rows and rewrites `requested_replicates` to that budget (`:648-649`).
  It does not rewrite `failed_replicates`. The ladders that use it are
  `drtmle_properties.py:101,127` (rungs 2,400 / 800 / 2,400, verdict at 800) and
  `multi_arm_drtmle_properties.py:79,84` (rungs 73,000 / 600 / 73,000, verdict at 600).
- Scenario: under the plan, the driver stamps the full rung's count (`failed = k`). Section 3.2
  then selects ids `< V`. Suppose the lost id is `>= V` (72,400 of 73,000 ids qualify). The
  truncated rung has `V` rows, `failed = k` and `requested = V`. `summarize_cells` then calls
  `require_accounted` (`properties.py:582`), which requires `len + failed == requested` and
  raises on `V + k != V`. The summary fails, and the run is lost after every fit has finished.
  This is the outcome that RM39 exists to prevent. p14 tests only a lost id below the budget.
- Determinism (task item 3): selecting by id, not `head(V)`, is correct. A loss cannot change
  which replicates the rung verdict reads.
- Fix: in `_at_verdict_budget`, after the full-ladder `require_accounted`, set each truncated
  rung's `failed_replicates` to `V - len(rung)`. That is the count of lost ids below `V`. Add a
  p14b case with a lost id `>= V` that asserts the summary completes and the rung's count is 0.
  Keep the family not accountable, as section 7.3 says.

### F2. HIGH: a lost base replicate re-draws the noise of every later `noise_control` row

- Plan: section 3.3 ("a positive cell and its derived control ... pairs stay aligned"), section
  10 `--fail R`, section 7.1.
- Evidence: `calibration_controls` (`property_verdicts.py:809-868`) draws
  `rng.normal(scale=..., size=len(noisy))` from one seed per label (`:861-865`). The draw runs
  after the loop, on the rows that survived. 36 study files call `calibration_controls` or
  `add_calibration_controls`, for example `cde_tmle_properties.py:242`,
  `known_mechanism_properties.py:295` and `stratified_tmle_properties.py:362`.
- Scenario: when base replicate `i` is lost, the vector is one shorter. Each later replicate
  then gets its predecessor's noise. The consequences are:
  - The `--fail R` witness (section 10) expects "the no-failure rows minus each record's cells at
    `R`". That expectation is false for every `*__noise_control` row after `R`. The witness then
    fails, or someone relaxes it for these cells, which is the gaming CLAUDE.md forbids.
  - One failure changes published values of replicates it did not touch. The complete-case
    `noise_control` verdict is computed on a new noise realization. At a non-zero bound, that
    verdict can turn from red to green through the re-draw, not through the lost replicate
    (task item 2). This is inferred, not run.
- Fix: index the noise by replicate:
  `rng.normal(scale=..., size=int(base["requested_replicates"].iloc[0]))[base["replicate"]]`.
  `Generator.normal` consumes the stream in order, so the no-failure bytes do not move. Assert
  that the base rows of each label hold unique ids inside `0..requested-1`. Add a unit test: drop
  base replicate `i`, and every other `noise_control` row is unchanged. Run the `--fail R` mode
  over every `calibration_controls` module as the witness. Grep for other post-loop draws whose
  size is a surviving row count. I found none besides this one.

### F3. HIGH: two module-local pairing refusals crash the summary on one lost replicate

- Plan: section 5.3 lists four helpers. Section 3.3 says "the paired helpers read the
  intersection".
- Evidence: `ctmle_selector_properties.py:180-183` and
  `multi_arm_ctmle_selector_properties.py:162-168` raise `ValueError("... not paired on
  replication")` when the `selector_necessity` arms differ. These arms are separate `run_cells`
  cells that share a seed, which makes them cross-key pairs (checked in the batches):
  `selector_necessity/collaborative` and `/empty_control`, and in the multi-arm study `greedy`,
  `ordered`, `discrete` and `empty_control`.
- Scenario: one recorded failure in one arm stops `summarize_properties`. The family is "not
  accountable" (section 7.3), so it should publish a red cell, not end the run.
- Fix: route both sites through `paired(left, right)`. Add a grep step to the inventory for
  `array_equal(... "replicate" ...)`, `"not paired"`, and `np.column_stack` over two cells'
  estimates. Extend p13 to one `run_cells` study with a cross-key necessity pair. The new
  `drtmle_one_wrong_properties.py:327-333` (F8) also calls `paired_spread_ratio_interval` on twin
  cells. That call is covered when the helper itself does the pairing step.

### F4. MEDIUM: `cells_of` has a failure-path witness in about half the modules only

- Plan: sections 5.2 (`reconcile` "is what checks `cells_of`") and 10 (`--fail R` covers the 21
  budget and the batch studies).
- Evidence: 19 modules take `budget=` and 2 take `replicates=` (grep). The 11 `run_cells`
  modules declare `cells_of` once, in `run_cells`. The remaining hand-rolled modules (about 33)
  run only the payload mode, which fits nothing. Their `cells_of` is checked only when a real
  failure reaches `reconcile` at the end of a declared run. `reconcile` then refuses the run
  (fail-closed), so an error in `cells_of` costs the whole run, which is the RM39 failure mode.
  Keys that write a cell conditionally make a static `cells_of` wrong. Examples are
  `clustered_few_cluster_properties.py:268-279` (`t_j_minus_2_reference` for one fit only) and
  that module's per-fit loop (F6).
- Fix: in `fit_properties`, check `cells_of` on every successful key. The `property/cell` pairs
  in the returned rows must equal `cells_of(key)` minus the module's declared derived cells. The
  check is cheap. It runs in every fast test that calls `generate_property_rows(budget=2)`, and
  it stops a declared run in its prefix phase, not after hours. Give derived cells their own
  declaration (`DERIVED_CELLS`, base to controls) so that the check and `reconcile` share one
  source.

### F5. MEDIUM: a hand-rolled property worker draws inside the classified stage

- Plan: section 4.1 ("the worker bodies move unchanged. Only the call changes").
- Evidence: the b1 acceptance row in `docs/roadmap.md` says "An error in the draw also stops
  it", and RM39b-plan section 12 says "the draw is outside classification". `run_cells` keeps the
  draw outside (`simulation.py:873`). Most hand-rolled workers draw inside the worker, for example
  `few_cluster_crossfit_properties.py:119-121` (`fit_cell` draws and fits in one call, inside the
  `try` today) and `known_mechanism_properties.py:196-197`. Under b2 the whole worker is
  `fit_one`. A law defect that raises a `RECORDED` class (`DataError`, `LinAlgError` from a
  Cholesky in a sampler, `ZeroDivisionError`, `FloatingPointError`) is then counted as a fitting
  failure (`_failures.py:46-53`). This breaks Q6 ("a bug must never become a counted failure") for
  an intermittent cause. A constant cause is still caught by the 20-replicate prefix.
- Fix: choose one of the following and record it in section 15.
  - Split the draw into `draw=` where the body allows it. The E3 modules, the shared generators,
    `replication_payloads` users and the fit-set modules have a separable draw.
  - Declare the deviation for the remaining modules, with the prefix and bound as the limit, and
    document it in `method-benchmarking.md`.

  Either way, add a test in which a sampler raises `LinAlgError` and the run stops.

### F6. MEDIUM: E3 is misdescribed. `clustered_few_cluster` fits up to five estimators per draw

- Plan: section 3.1 (E3: "three arms") and section 3.2 ("the `try` goes").
- Evidence: `clustered_few_cluster_properties.py:215-284`. One key `(sizes, J, replicate)` draws
  once. It then loops over `fits_at(clusters)` (up to five fits:
  `clustered_few_cluster_tmle.py:78-84,131-135`), and each fit has its own `try`. Today one fit
  failure loses that fit's three or four cells. Under the plan, the first recorded error loses
  every fit of the draw, up to 16 cells, so b2 widens the loss relative to today. The module's
  own note records 0.25% to 9% impossible fits at J = 4 (`:85-88`).
- Fix: key this module by `(fit, sizes, J, replicate)`, with the draw in `draw=`. Order the keys
  `(sizes, J, replicate, fit)` so the row order does not move. Each fit then costs only its own
  cells, and the draw is outside classification. Correct the E3 row of section 3.1.

### F7. MEDIUM: at bound 0 the mutation controls p1 to p11 cannot witness the legs

- Plan: section 12 (p1 to p11), section 6 (`FAILURE_BOUND = 0.0` everywhere), section 7.1.
- Evidence: a2's gate returns `bound exceeded` before any leg is read when
  `failed > allowance` (`failures.py:733-746`). At bound 0, one failure makes every cell red
  whatever its legs say. A control run at bound 0 stays red with its leg deleted, so it witnesses
  nothing. That is the vanishing-term case in CLAUDE.md.
- Fix: run each of p1 to p11 at a synthetic bound with `failed <= allowed`. Assert the reason
  `worst case fails`, not `bound exceeded`. Pair each control with a deliberate mutation:
  monkeypatch the leg to its complete-case value, and the cell must turn green. State in the plan
  that no committed study can reach the legs until one declares a bound (see D3).

### F8. MEDIUM: the inventory is stale. The b1 head now carries 66 property modules

- Plan: sections 0, 3.1, 6 ("every property module (65)"), 7.3, 10 ("all 65").
- Evidence: merge `6ef1d45` brought `drtmle-one-wrong` (RM40b) into the branch, and the registry
  now holds 66 studies and 66 property modules. The new module (`drtmle_one_wrong_properties.py`)
  is E1 with `budget=`. It adds two families that section 7.3 does not classify:
  - `one_wrong_inference`, rules C, V, F and G (`property_verdicts.py:1613-1720`). Rule F is a
    one-sided S1 clause on a declared sign, not on the complete-case side as m14 has it. Rule G is
    a derived "growth" row: a bootstrap over two rungs of standardized bias, with no S type.
  - `one_wrong_reported`, which is diagnostic.
- Fix: rebase the counts on the new head before the AST recount. Classify G as not accountable,
  or add a type for it. Classify F as S1 with a declared side. The section 8.2 "declared rules"
  test catches a missing family, but the plan table and the "65" literals should be right.

### F9. MEDIUM: section 7 contradicts itself on cross-cell clauses, and section 7.5 has no rule for them

- Plan: section 7.3 ("A joint clause that reads a statistic across cells is not accountable")
  against S7, S8 and S9, which are cross-cell statistics declared accountable. Section 7.5 only
  sets `passed` on red cells, and `property_passed` when the joint clause "follows its cells".
- Evidence: `_paired_cell_verdicts` puts the coverage gain (S7) into `property_passed` only
  (`property_verdicts.py:1268-1276`). `repeat_stability` puts S9 into both `passed` and
  `property_passed` (`repeated_crossfit_properties.py:207-232`). `generated_design` puts S8 into
  each arm's `passed` (`ctmle_oat_properties.py:262-290`).
- Fix: each `FamilyRule` clause declares its target, meaning which rows' `passed` or
  `property_passed` it feeds. `correct_properties` then writes exactly those columns. Reword
  section 7.3 to say that a cross-cell clause is accountable only through a declared joint
  candidate rule (S7, S8, S9), and is otherwise not accountable. For a cross-key pair, state the
  aligned construction from b1 M2: the real value where an arm survived, the fill where it was
  lost. S7's ±1 fill is then conservative, not exact, because it can be infeasible.

### F10. MEDIUM: the reproduction test cannot detect a mis-declared clause tree

- Plan: section 7.3 ("The reproduction test is the check"), section 8.2 (reproduction), p15.
- Evidence: the test compares each tree with the complete-case `passed` on committed data. Most
  committed cells pass with wide slack. A missing conjunct or a wrong threshold that never binds
  on committed data therefore passes the test. An example is the extra S2 and S4 conjuncts on
  `corrected_mar_inference` positives in `composite_drtmle_properties.py:566-573`. Under a
  non-zero bound, the worst case of such a missing clause is never evaluated, so a failure
  escapes the accounting (task item 2). This finding is inferred, not run. p15 works only if some
  committed cell lies near `coverage_floor`.
- Fix: add a differential test. For a sample of studies per family, perturb the committed rows
  (scale `std_error`, shift `estimate`, flip `covered` on a share of rows) until verdicts flip.
  The tree evaluated on `summarize_properties(perturbed)` must agree with the module's own
  `passed` and `property_passed` on every perturbation. See also D3, which reduces the number of
  trees that need this test.

### F11. MEDIUM: the payload identity mode stops at the first loop

- Plan: section 10, payload mode ("capture the payload list and the worker's source and then
  stop").
- Evidence: several modules run more than one pool.
  - `longitudinal_mtp_properties.py:865-870` runs one pool per size.
  - `ltmle_competing_properties.py:512, 529, 534` runs a main loop, a recursion loop and the
    curve loop. Section 3.1 names only `curve_rows`.
  - `repeated_crossfit` and `stacked_cvtmle` add a side loop after a batch.
  - The C-shape loops live in another module (`categorical_longitudinal_properties`,
    `weighted_longitudinal_properties_common`, `regime_property_helpers`).

  A patch that stops at the first `map_parallel` "in the module" misses every later loop and
  every loop in an imported helper. By design, the E3 and `known_mechanism` worker sources
  differ.
- Fix: patch `map_parallel` at every module that binds it, and have the patch return a sentinel
  list of the right length instead of stopping. Capture every call, in order, with its `n_jobs`.
  List the expected source differences (E3, `known_mechanism`, and every module that F5 or F6
  touches).

### F12. LOW: the `--fail R` mode asserts `reconcile`, which a budget run cannot pass

- Evidence: under `budget`, several modules keep the declared `requested_replicates` on the rows.
  Examples are `stratified_tmle_properties.py:351-353` (smoke path),
  `stratified_drtmle_properties.py:151-154` and `mar_attributable_properties.py:327-330`. Others clip
  it (`known_mechanism_properties.py:292-294`). `reconcile` then refuses a short cell that has no
  record on the no-failure path.
- Fix: in the identity script, clip `requested_replicates` to the run budget before `reconcile`,
  or assert only the record-to-stamp relation for budget runs.

### F13. LOW: `_PropertyRowCheck` does not cover every worker return shape

- Evidence: `few_cluster_crossfit_properties.py:125` returns `(rows, bool)`, and
  `clustered_few_cluster_properties.py:215` returns `(rows, failures)`. Composite `_fit_rows`
  returns `(rows, result)` (`composite_drtmle_properties.py:325`). Section 4.1 accepts a dict,
  a list or tuple of dicts, or a frame.
- Fix: take b1's `rows_at` argument (`replication.py:576-582`) in `fit_properties`, or normalize
  each adapter to return the rows. State how `known_mechanism` carries `bootstrap.n_failed` to the
  `extra=` rule after the row writes 0 (OQ-4). A side column that the generator drops before
  `REPLICATE_COLUMNS` would serve.

### F14. LOW: the `require_accounted` statements are inconsistent with the tests

- The rule "at least two replicates survive" also refuses a complete one-replicate cell, which
  `require_complete` accepts. Apply it only when `failed > 0`, or drop the sentence that says it
  "accepts exactly what `require_complete` accepted". No committed cell has fewer than 400.
- `test_a_lost_replication_stops_the_summary` (`test_evidence_framework.py:648-666`) is exactly a
  stamped short cell (2 of 3, `failed = 1`), which `require_accounted` accepts. It cannot "move
  unchanged" (section 12). It inverts.

### F15. LOW: rate rows publish `failed_replicates = 0`

- Evidence: `fitted_rate_row` hard-codes the 0 (`property_verdicts.py:490`). The `root_n_rate`
  rows and the contraction slope rows of a ladder that lost replicates then publish 0 in
  `properties.csv`, while section 7.4 counts the loss.
- Fix: write the sum of the rung stamps. The value is 0 when nothing failed, so the bytes do not
  move.

### F16. LOW: second loops need declared labels and a fast-tier uniqueness check

- Evidence: b1 refuses a reused label only when a checkpoint directory exists
  (`replication.py:470-474`), which is under the driver only. A label collision therefore surfaces
  hours into a declared run.
- Fix: the payload or budget mode records every `fit_properties` label per module and asserts
  that the labels are unique. Name the per-size pools (`properties/n<size>`) and the
  `ltmle_competing` recursion loop.

### F17. LOW: the memory cap of `longitudinal_mtp` is overridden under the driver

- Evidence: `memory_capped_workers` can return 1 (`tests/parallel.py:126-147`), and the module
  passes it per size (`longitudinal_mtp_properties.py:869`). b1's `_pool` forces
  `max(2, jobs)` workers (`replication.py:385`). The largest size can then run two fits where
  the cap allowed one, and the kill retry absorbs the result at a cost in time.
- Fix: state the interaction. Alternatively, let `fit_replicates` take a ceiling that the pool
  respects when it is 1, and keep the fit out of the driver another way.

### F18. LOW: small factual and scope errors

| where | correction |
| --- | --- |
| 3.1 "seven `generate_smoke_property_rows`" | there are nine (grep). No test calls any of them. Two READMEs call two of them (`tmle_mar_natural_course_cvtmle/README.md:54`, `tmle_mar_arm_indexed_cvtmle/README.md:59`). Delete the other seven instead of migrating them |
| 7.3 "17" displacement families | there are 16 in committed `properties.csv`, including `fold_locality`, which the plan never names |
| 11 roadmap | the second priority row is RM41, not RM40 (`docs/roadmap.md:43`). The tier table row "b ... RM39" (`:170`) must become "no open row". Decide whether RM41 moves to 0.1 |
| 7.2 S5 vs 7.4 | S5 uses "the cell's own seed", and section 7.4 gives `stream_seed(..., "property-failure-accounting", ...)`. Choose one. The verdict's own seed makes the `k = 0` candidate reproduce the complete case |
| 4.2 | `CoverageStudy.run` checks that every replicate reports one `alpha` (`simulation.py:1000-1002`). `run_cells` loses that check when it calls `run_replication` directly. Keep it in `run_cells` |
| 4.2 cost (inferred) | one `fit_properties` call over all cells pickles every `CoverageStudy` into each task. Carry `(PropertyCell, replicate, seed)` in the key and build the study in `fit_one` |
| 1 out of scope | name the two other property drivers. `tests/canonical/repair_property_seeds.py:184-207` refits through `run_replication` and refuses any failure. `learned_rule_run._property_harness_check` (`:114`) runs outside the collector. Both stay all-fatal, which is correct, but say so |
| 8.1 step 5 | the stale-file unlink must not run on the `--skip-properties` path. That path keeps the committed failure files |

## Decisions

| id | plan default | review |
| --- | --- | --- |
| OQ-1 | clause trees with the reproduction test | **agree**, provided the reproduction test is strengthened (F10). A re-run of `summarize_properties` on imputed rows breaks the held scale and imputes columns jointly |
| OQ-2 | ambient collector | **agree**. It mirrors Q-b3, and the all-fatal behavior outside the driver is the right default for tests |
| OQ-3 | `FAILURE_BOUND = 0.0` everywhere | **agree**. Note the consequence in D3 |
| OQ-4 | `known_mechanism` bootstrap `n_failed > 0` becomes `invalid_result` | **agree, with mechanics** (F13). It extends OQ5's row rules, so say so in `method-benchmarking.md`. The cause is a `cleverly` bootstrap, not study code, so b1 review F3's objection does not apply |
| OQ-5 | `warning_rate` as S3 | **agree**. A Clopper-Pearson bound on an indicator is the S3 case. The RM39-plan 4.5 entry described a different statistic |
| OQ-6 | no displacement rule in b2 | **agree** |
| OQ-7 | start after #285 merges | **agree**. Recount on the merged main, because the head has already moved (F8) |
| OQ-8 | one PR | **agree**. Commit order already isolates the engine from the module migrations |
| D3 (new) | rules for all 50+ families | **narrow it**. At bound 0 every property failure is `bound exceeded` before any leg is read (F7), and no study can declare a bound without a regeneration. Ship the engine, S1 to S10, the rules of the shared families (`apply_shared_verdicts`, `calibration_verdicts`, `_paired_cell_verdicts`, `simultaneous_coverage`, `few_cluster_reference`, contraction rungs) and the mutation controls. Mark every study-local family `failures not accountable` until a study declares a bound, and let that study's regeneration PR add its rule with the differential test. This avoids about 15 hand-declared trees that no run can exercise and that can drift unnoticed. It still meets the row's "property worst-case legs" |

## Scope against the RM39b2 row

| row item | plan | status |
| --- | --- | --- |
| every property loop through `fit_replicates` | section 4 | yes. F5, F6, F11 and F16 need changes |
| `failed_replicates` stamped by the helper | the driver stamps it (section 5.1) | yes, one writer. F15 for rate rows |
| `FAILURE_BOUND` per property module | section 6 | yes. The count is 66 (F8) |
| `require_complete` becomes `require_accounted` | section 5.2 | yes, after F1 and F14 |
| property worst-case legs | section 7 | yes, after F7, F9 and F10. D3 for scope |
| `property-failures.csv` and `property-failure-accounting.csv` | section 8 | yes |
| red-cell ledger | section 9 | yes |
| the RM39 row leaves the roadmap | section 11 | yes, after the corrections in F18 |
| missing | the derived-control noise (F2) and module-local pairings (F3) | add both |
