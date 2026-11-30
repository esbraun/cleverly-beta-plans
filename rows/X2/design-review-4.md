# X2 S1 `replicate-weight-tmle`: design review 4 (revision f38af531a)

**Verdict: queue after one small fix (S1).** f38af531a fixes every round-3 finding, and the
arithmetic reproduces. The targeted tests pass (60 passed, `/tmp/claude-0/x2-s1-dr4/tests.log`):

- `test_replicate_weight_shards.py`, 6 tests;
- `test_replicate_weight_design.py`, 54 tests.

One problem remains. The new `power_fallback` reading drops the SE-ratio interval test. A red row in
a fallback cell is therefore "not a defect suspect" whatever its interval says, and if A15 falls
back, the df-floor clause can no longer fire on it.

Counts: 0 blockers, 1 should-fix, 4 nits. S1 changes the declaration's reading text; the nits do
not change the declaration.

## Checks

| item | result |
| --- | --- |
| Sizing at the plan | `size_cells(PLANNED_CENTRES, centre_ses=planned_centre_ses())` equals `SIZED_REPLICATES` (A15 40,400; A31m 41,600; …). Family false red **0.0987** (≤ 0.10); no cell is unsized. Cell passes are 0.966 (A31m) to 0.998. The resolution table in design-review-3.md says 0.0957; s1-declaration.md and progress.md say 0.0987, which is correct (N1). |
| `R_CAP` 60,000 | Round 3's simulation at 60k put 4 of 40 correct-estimator pilots outside the rule, against 20 of 40 at 40k. A15 and A31m now have headroom of 19,600 and 18,400 draws. |
| Budget | `run_cpu_hours` 88.38, × 1.25 = 110.5, declared 111. Pilot 17.30 with margin, declared 17.4. |
| Shards | Shard 1 is A15, B31, A31m and U: 45.37 CPU-h. Shard 2 is the rest, including R0 and UW: 42.83 CPU-h. The primary is fitted in the merge. Each shard is about 12 h on 4 vCPU. `size_cells`'s family step will not take a step that carries a shard past 90 CPU-h. The post-pilot test asserts every shard is at most 90 (`test_replicate_weight_design.py:1004`). |
| Seeds and merge | Keys and draw seeds are `stream_seed(STUDY, stream, cell, replicate)` and do not depend on the shard. The test checks that the shards partition the keys in unsharded order and that the (cell, replicate) labels are disjoint. The merge refuses a gap, an overlap, an incomplete shard, a smoke shard in a declared merge, a different commit, or another resume key. A declared shard refuses before `PILOT_READ` (it goes through `generate_property_rows`). The smoke merge fits nothing (`_refuse`), and its rows are byte-identical to an unsharded run's, including a failure record. |
| Refit-path witness | `test_a_refit_that_freezes_the_nuisances_turns_the_refit_path_control_red` records the 3 full-sample learner fits and replays them in every replicate refit, checking that the call count is a multiple of 3 and greater than 3. On 12 A31m draws the ratio is above 1.2 unmutated (about 1.39) and below 1.2 mutated (about 0.94), and `control_passes` turns red. This is a genuine deliberate mutation. |
| Nits of round 3 | N1: the allowance sources and SEs are stated, A31m (R) Fay is marked assumed, and the JKn mechanism is called a hypothesis. N2: `extend` now triggers on the SE alone (> 1.25 × planned), sized or not. N3: `_joint_relative` resamples the shared-point draws jointly. N4: `pilot_file_hashes` is in `CONFIGURATION`, and the post-pilot test checks it. All fine. |
| The used-up extension | A cell whose SE is still above 1.25 × planned with every part at its 4× cap falls through to `sized` or `power_fallback` rather than `diagnose`. That is acceptable: the predictive pass already folds in the larger SE, so the stated designed pass is honest. See N2 for a floor on that pass. |
| Learner names | I scanned `json.dumps(CONFIGURATION)`, `repr(STUDY)` and every cell or arm name for LinearRegression, LogisticRegression, SuperLearner, HistGradient, ColumnSubset, GradientBoost, RandomForest, Lasso and Ridge. There were no hits. Classes appear only in `estimator()` code and in a docstring. Config B is described as "a fixed ensemble that the arm does not certify". |

## Findings

### S1 (should-fix): a power-shortfall red ignores the SE-ratio interval, and fallback cells are exempt from the df floor; changes the declaration

**Evidence.** `power_shortfall_red(row, status)` requires only three things:

- the status is `power_fallback`;
- the row is red;
- the coverage upper end is at least 0.95.

It never reads `se_ratio_ci_*`. So in a fallback cell, an interval wholly above 1.07 or wholly below
oracle(1−a) still reads "not a defect suspect". guide/studies.md "Red cells" says an interval wholly
below 1 keeps the full band test.

`calibration_failure(..., status="power_fallback")` returns False even when the interval is wholly
below 0.93 or the coverage lower end is below 0.90.

The cells most likely to fall back are A15 and A31m. If A15 falls back, the df-15 floor clause can
fire only on B15.

The pilot's lenient interval stop does not cover this. It lets a factor pass even when it lies up to
about 2.6 SE beyond its allowance.

**Smallest fix.**

1. Make the power-shortfall reading `finite_sample_red(row, oracle, a)` plus the fallback status.
   The interval must still meet [oracle(1−a), oracle(1+a)]; the status only adds the statement of
   the designed pass.
2. Drop the `power_fallback` exemption from `calibration_failure`. Its three conditions (wholly
   below 0.93, wholly below the reference's lower bound, or coverage below 0.90) already lie beyond
   any power shortfall inside the allowance.
3. Update `RED_READING["power_fallback"]` and `["df_floor"]`, and the two tests.

## Nits

- **N1.** The resolution table in design-review-3.md gives the family false red as 0.0957; the
  code, the declaration and progress.md give 0.0987.
- **N2.** `power_fallback` has no floor on the designed pass. After a used-up extension the stated
  pass could be low (0.6 or below), leaving a gate whose red is predictable, with no bound on
  `STATED_FAMILY_FALSE_RED`. Declare a floor, for example 0.5. Below it, make the cell's G0 row
  reporting-only from the start.
- **N3.** No route is declared for stage 1 alone pushing a shard past 90 CPU-h after the pilot. The
  family step respects the ceiling; stage 1 does not. The post-pilot test would fail, but the
  declaration does not say that the fix is to rebalance `SHARD_PLAN` or add a third shard, rather
  than fall back. A one-line route would close this.
- **N4.** The declared merge path is not exercised by a test; only the smoke merge is. The declared
  path joins checkpoints into the driver's resume-key scratch and calls `run`. A stand-in test with
  the guards monkeypatched would confirm that the declared run reads every joined checkpoint and
  fits only the primary. The resolution reports a real 5-shard smoke, which is supporting evidence.

## Resolution (2026-11-30)

Resolved in `82446c9cc` on `claude/project-thread-xe2yph`. 5 of 5 fixed, none rejected.

| finding | resolution | where |
| --- | --- | --- |
| S1 | `power_shortfall_red(row, status, oracle, allowance)` now also requires `finite_sample_red`. A fallback red whose interval lies wholly above or below [oracle(1−a), oracle(1+a)] stays a defect suspect. `calibration_failure` lost its fallback exemption, so the df-floor clause can fire on a fallback A15 row. Both `RED_READING` clauses, the driver docstring and the tests are updated, including the above-band, below-band and below-0.93 witnesses. | `tests/studies/replicate_weight_tmle.py`, design test |
| N1 | design-review-3.md now reads 0.0987. | plans |
| N2 | `POWER_FALLBACK_FLOOR` = 0.5. A fallback cell below it is routed `reporting_only` (`G0_REPORTING_ONLY`): its positives gate on G1 and G2 alone and are marked `g0_gated = 0`, and the family false red is stated without the cell. A nonzero witness covers it: a synthetic A15 arm at SE ratio 1.3 is red when gated and green when reporting-only. | study, pilot `statuses`, properties verdict, design test |
| N3 | `PILOT_ROUTE["shards"]`: if the sized counts carry a shard past 90 CPU-h, rebalance `SHARD_PLAN` by cell, or add a shard when no rebalance fits. Neither moves a count or a seed, and no cell falls back for it. | study, s1-declaration.md |
| N4 | `test_the_declared_merge_joins_every_checkpoint_where_the_declared_run_reads_it` covers the declared path with the guards and `PILOT_READ` stood in. It runs declared shards, then a declared merge. The merge claims the driver's resume-key scratch and calls the declared run inside `merged_shards`, which reads every property key and the one failure record with fitting refused. | `tests/unit/test_replicate_weight_shards.py` |
