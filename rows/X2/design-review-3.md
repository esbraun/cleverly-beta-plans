# X2 S1 `replicate-weight-tmle`: design review 3 (revision e24432a2b)

**Verdict: queue after fixes.** e24432a2b fixes every finding of round 2 as written:

- the predictive pass;
- the 0.10 ceiling;
- the reference built from the oracle ratio with declared allowances;
- the stop rule on the interval;
- the two new controls;
- the extend and diagnose route;
- the oracle moments.

The arithmetic reproduces exactly, and the design test passes (51 passed,
`/tmp/claude-0/x2-s1-dr3/design-test.log`).

One design problem remains. The planned sizing puts A15 and A31m at `R_CAP` with no headroom. I
simulated pilots of a *correct* estimator around the planned centres and their SEs. About half of
them leave A15 or A31m unsizable. Because their centre SEs are already at target, the route then
sends those cells to `diagnose`, which stops the declaration and makes the cell a defect suspect.
The study driver also has no `--shard`, and the work of 88.3 CPU-h leaves about 1 hour of slack on
one runner.

Counts: 0 blockers, 3 should-fix, 4 nits. S1 and S2 change the declaration; S3 does not.

Probe scripts are in `/tmp/claude-0/x2-s1-dr3/`:

- `a.py`: the sizing and the budget;
- `sim30.py` and `sim2.py`: pilot outcomes at the declared cap;
- `sim3.py`: pilot outcomes at the 40k, 60k and 80k caps, with results in `cap40.txt`, `cap60.txt`
  and `cap80.txt`.

## Per-cell table (planned centres, `PLANNED_CENTRE_SES`, declared R)

| cell | R | stage-1 R (cell ≥ 0.90) | predictive cell pass | pass at cap | control power | smallest cell |
| --- | --- | --- | --- | --- | --- | --- |
| A15 | 40,000 (= cap) | 25,600 | 0.976 | 0.976 | none | n = 600, 30 PSUs; (R) BRR half-sample about 130 controls |
| A31 | 10,800 | 6,800 | 0.994 | 1.0 | IID, cluster, Fay-BRR, **Fay (1−ρ) 0.707 < 0.8 (exact)**, JKn: 1.0 | 1,240 rows |
| A63 | 7,200 | 5,600 | 0.994 | 1.0 | none | 2,520 rows |
| B15 | 8,400 | 5,600 | 0.999 | 1.0 | none | 300 training rows per fold |
| B31 | 9,200 | 5,600 | 0.994 | 1.0 | as A31, Fay (1−ρ) exact: 1.0 | 620 per fold |
| B63 | 7,200 | 5,600 | 0.994 | 1.0 | none | 1,260 per fold |
| A31m | 40,000 (= cap) | 30,000 | 0.962 | 0.962 | **refit-path (L)/(R) BRR 1.356 ± 0.019 > 1.2: about 1.0** | 1,240 rows |
| S3 | 17,200 | 8,800 | 0.995 | 1.0 | none | 400 training rows |
| U | 12,000 | 6,400 | 0.994 | 1.0 | none | 496 training rows |
| P | 10,400 | 5,600 | 0.994 | 1.0 | not-recalibrated > 1.2: 1.0 | 1,240 rows |
| **family false red** | | | **0.0997** (product within cells: conservative) | | | |

G1 is above 0.9999 everywhere. G2 is not binding.

## The coordinator's checks

### (a) Is the predictive pass computed right? Yes.

- `g0_pass_at(c, sd, se_c)` is Φ((1.07−h−c)/τ) − Φ((0.93+h−c)/τ), with h = 2.576·sd and
  τ = √(sd²+se_c²). The test `test_the_predictive_pass_folds_the_centre_se_into_the_sd` checks the
  formula.
- `size_cells(PLANNED_CENTRES, centre_ses=planned_centre_ses())` reproduces `SIZED_REPLICATES`
  exactly. The family false red is 0.0997 against the 0.10 ceiling, and `unsized_cells` is empty.
- The family step picks the cell with the most log pass per CPU second. That rule is declared and
  does not depend on the data, so it is fine.
- The planned SEs are reachable. I recomputed them from the round-1 paired probe factors scaled to
  `PILOT_PLAN`:

  | cell | variance factor | SE factor | oracle | centre SE |
  | --- | --- | --- | --- | --- |
  | A15 (R) | 0.0024 at 4,000 draws | 0.0021 at 400 draws | 0.0018 at 160k draws | about 0.0037 |
  | A31m (R) | 0.0019 at 40,000 draws | 0.0019 at 2,000 draws | 0.0018 | about 0.0032 |
  | B15 | | | | about 0.006 at 1,600 draws |

  These match the declared 0.004 and 0.006.

### (b) Is the reference still circular? No.

`reference_of` and `committed_oracle` read only `pilot-oracle.csv` (the layout and type's oracle
ratio) and the declared `FIT_ALLOWANCES`, so no fit of the arm enters the reference.
`finite_sample_red` and `calibration_failure` take (oracle, allowance, oracle_se) as inputs.

The df-floor clause now reads only red rows against oracle(1−a) − 2.576·se_oracle. For an arm
centred inside its allowance, it practically never fires at these R.

**Do the sources justify the allowances?** Adequately, but thinly (N1):

- **`in_sample` 0.025** covers A15 (L) bootstrap 0.979 by 0.004, which is less than one probe SE
  (about 0.007).
- **`misspecified_refit` 0.04** covers A31m (R) JKn 0.966 ± 0.012 by 0.006. A31m (R) Fay is
  assumed equal to JKn. The JKn diagnosis ("delete-one refits recover less of the misspecified
  variance") is a narrative, not a derivation.
- **`cross_fit` 0.025** is asserted for S3, U and P, which were never probed.

This does not make the reading circular. The allowances are fixed before the pilot, and the pilot
is independent data that can stop the declaration.

One consequence follows at R = 40,000. A low-side red needs est < 0.93 + h, about 0.939, and to
meet oracle(1−a) ≈ 0.947 it needs est ≥ 0.938. So a red A15 or A31m row reads as finite-sample
only in a window about 0.001 wide. That is consistent with the design rather than a defect: an arm
inside its allowance essentially never goes red at that R. A red there therefore means a factor
beyond the allowance, which is a defect suspect by declaration.

### (c) The pilot stop on the interval. Acceptable.

A stop on the point estimate at the 1,600-draw B cells (SD 0.006) would wrongly stop a true 1.015
factor about 5% of the time per arm. The interval rule stops only when the factor lies beyond about
a + 2.6·SE:

| cells | stop threshold |
| --- | --- |
| A cells | about 0.032 |
| B, S3, U, P | about 0.04 |
| A31m | about 0.048 |

An arm between a and that threshold still proceeds, and the non-circular reading then routes its
red to defect suspect. No gate passes for the wrong reason, because G0 is the band test and the
allowance governs only how a red is read.

The fit-factor SE combines the SE and variance parts as independent, although they share the first
400 draws (N3). The effect is minor.

### (d) The two new mutation controls

- **`fay_with_one_minus_rho`** uses scale 1/(R(1−ρ)) with rscales of 1, giving √(1−ρ) = 0.707 of a
  correct Fay. The test checks this exactly (rel 1e-12), so the control is deterministic with power
  1. A package Fay that used (1−ρ) would read 1.0 against the < 0.8 threshold, which is red. The
  direction is right.
- **The A31m refit-path control** reads (L)/(R) BRR > 1.2 against the probe's 1.356 ± 0.019; at
  R = 40,000 its power is about 1. Its direction claim is that "a refit with frozen nuisances reads
  about 1". That holds to first order: with fixed Q and g, the replicate TMLE is linear in the
  weights, so its BRR variance equals the (L) variance. But it is shown only on synthetic intervals
  (`test_the_control_rules_read_their_side`), not with a deliberate mutation. See S3.

### (e) Can the extend and diagnose route or the merge peek? No.

- Plans refuse the `property` stream.
- The declared run refuses until `PILOT_READ` is set.
- An extension continues each part's draw indices from n (`fitted_counts` refuses gaps), keeps the
  source's oracle moments, and is capped at 4× the plan.
- `PILOT_ROUTE["merge"]` fixes the sizing before the property phase.

What is left is minor:

- The extension trigger depends on the centre's value ("unsized"), not on its SE alone, which is a
  small optional-stopping bias (N2).
- Nothing records the committed pilot files' hashes in the declared run's manifest (N4).

### (f) Budget: verified, plus the shard question

| item | value |
| --- | --- |
| `run_cpu_hours()` | 88.31 CPU-h |
| × 1.25 margin | 110.4, declared 111 |
| `pilot_cpu_hours()` | 13.84 CPU-h of work, 17.30 with margin, declared 17.4 |

The largest cells are A31m at 19.1 CPU-h and A15 at 13.2.

On one 4-vCPU runner that is 88.3/4 + 1 ≈ 23.1 h, with 0.9 h of slack. That slack rests on timings
from a 2-draw smoke run single-threaded, before any contention between 4 workers.

The pilot then re-sizes. In my simulations the sized work exceeded 90 CPU-h:

- in about 10 to 15% of sized outcomes at cap 40k (90th percentile 92 CPU-h);
- in about half at cap 60k (median 91, 90th percentile 106).

**Recommendation: declare a 2-shard plan now** (S2).

## Findings

### S1 (should-fix): A15 and A31m sit at the cap with no headroom, so a correct estimator's pilot ends in `diagnose` about half the time; changes the declaration

**Evidence.**

- Stage 1 sizes A15 at 25,600 and A31m at 30,000. The family step then buys both up to
  `R_CAP` = 40,000, where they pass 0.976 and 0.962.
- I drew pilot centres around `PLANNED_CENTRES` at `PLANNED_CENTRE_SES`, with one shift per cell:

  | runs | unsized |
  | --- | --- |
  | 30 | 13 |
  | 60 | 26 |
  | 40 | 20 |

  In the 60-run sample, 22 cells fell below 0.90 and 4 missed only the family ceiling. The cells
  named were mostly A31m, then A15.
- Their centre SEs are already at `CENTRE_SE_TARGET`. `statuses` therefore returns `diagnose`, which
  stops the declaration and makes the cell a defect suspect for what is only a power shortfall. The
  same happens when the only miss is the family ceiling: `unsized_cells` names every cell below
  0.9^(1/10) = 0.9895, which includes A15 and A31m at their planned values.

**Smallest fix.**

1. Declare `R_CAP` = 60,000 now, for A15 and A31m at least. The unsized rate falls to 4 of 40, and
   at 80k it is 2 of 40. The planned R does not change (88.4 CPU-h), but the post-pilot work then
   runs at a median of about 91 and a 90th percentile of about 106 CPU-h.
2. Route a shortfall that is power alone to a declared fallback, not to `diagnose`. A power
   shortfall here means a cell below target, or the family above its ceiling, with every centre SE
   at target and no fit factor outside its allowance. As the fallback, either state the designed
   pass and false red and proceed, or make that arm's G0 row reporting-only.
3. Keep `diagnose` for fit factors outside their allowance.
4. Have the design test check the route on a cell that misses only on power.

### S2 (should-fix): declare 2 shards now and give the driver `--shard`; changes the declaration

**Evidence.**

- At 23.1 h, one runner is within an hour of the 24 h exposure limit in guide/studies.md
  ("Where a study runs").
- After S1 the pilot-sized work exceeds `ONE_RUNNER_WORK_CEILING` most of the time.
- `tests/canonical/replicate_weight_tmle/regenerate.py` and `replicate_weight_tmle_properties.py`
  have no `--shard`; only `continuous_time_longitudinal` has one. Relying on the post-pilot test
  means writing and testing driver code after the pilot.

**Smallest fix.**

- Declare 2 shards that partition the property keys by cell. That is about 44 to 53 CPU-h, or 12 to
  14 h, per runner.
- Implement `--shard` and test it now (partition, join, and the failure accounting across shards),
  following `continuous_time_longitudinal`.
- Keep `ONE_RUNNER_WORK_CEILING` as a per-shard check.

### S3 (should-fix): the refit-path control has no deliberate-mutation witness; no change to the declaration

**Evidence.** The control's direction ("frozen nuisances read about 1") is argued in comments and
tested only with hand-made intervals. Under CLAUDE.md ("Scientific changes"), a component that can
vanish needs a deliberate-mutation control. On the correct-model A cells, a frozen-nuisance refit
would equal (L) and pass every (R) positive, so this control is the only check of the refit path.

**Smallest fix.** Add a design test that monkeypatches the refit to reuse the full-sample Q and g on
about 10 to 20 A31m draws. It should assert that the paired (L)/(R) BRR ratio reads below 1.2,
while the unmutated path reads above 1.2.

### N1 (nit): the allowances sit within one probe SE of their sources

`in_sample` 0.025 is against 0.979 ± 0.007, and `misspecified_refit` 0.04 against 0.966 ± 0.012,
with A31m (R) Fay assumed. The JKn diagnosis is a narrative. Say this on the evidence page, so that
an A31m (R) JKn row near 0.96 is not read as a theory-backed property.

### N2 (nit): the extension trigger depends on the centre's value

`extend` requires "unsized", which depends on where the centre was read, so cells read low get more
draws. That is a mild optional-stopping bias toward an optimistic final centre. Trigger the
extension on centre SE > `CENTRE_SE_TARGET` alone.

### N3 (nit): the fit-factor SE treats overlapping draws as independent

`centres` combines `rel_se` (the arm's 400 draws) and `rel_var` (4,000 shared-point draws, which
include those 400) with `hypot`. Either bootstrap the two jointly on the common draws, or note that
the effect is negligible at 400 of 4,000 draws.

### N4 (nit): no mechanical guard ties the declared run to the committed pilot

The post-pilot test recomputes the sizing from the committed files. But nothing in the declared
run's manifest records those files' hashes, so a later rewrite of the pilot would go unnoticed.
Record the hashes in the manifest.

## Resolution (2026-11-30)

Resolved in `f38af531a` on `claude/project-thread-xe2yph`, with the coordinator's decisions. 7 of 7 fixed, none rejected. The same commit applies the X129 learner policy to config B.

| finding | resolution | where |
| --- | --- | --- |
| S1 | `R_CAP` is 60,000. A new `power_fallback` status covers a cell that misses the sizing rule at the cap (or at its shard's work ceiling) with every fit factor inside its allowance. Such a cell runs at its count, keeps its G0 gate, and states its designed predictive pass (`POWER_FALLBACK_PASSES`) and the family false red (`STATED_FAMILY_FALSE_RED`). Its red G0 row is a power-shortfall red (`RED_READING["power_fallback"]`, `power_shortfall_red`): not a defect suspect, and it moves no `REPLICATE_DF_FLOOR` (`calibration_failure(..., status)`). `diagnose` is kept only for a fit factor outside its allowance. The family step takes no step that would carry a shard past 90 CPU-h. At the planned values no cell falls back: family false red 0.0987 (corrected by design review 4, N1; 0.0957 was the default-library sizing). | `tests/studies/replicate_weight_tmle.py`, `replicate_weight_tmle_pilot.statuses`, design test |
| S2 | `--shard i/k` and `--merge D1 ... Dk` are added to `regenerate.py`, following `continuous_time_longitudinal`. The property keys are partitioned by cell (`SHARD_PLAN`, `properties.keys(shard=)`). A draw's seed is `stream_seed` of its (stream, cell, replicate) label, so the shards' seed streams are disjoint and declared. The merge joins the checkpoints in the driver's resume-key scratch and the declared run reads them, fitting only the primary (0.2 CPU-h); the output is byte-identical to an unsharded run. The 90 CPU-h ceiling is checked per shard. The 2 shards hold 45.4 and 42.8 CPU-h of work (about 12 h each on 4 vCPU). A real 5-shard smoke under the default library also merged, reusing all 48 keys. | `regenerate.py`, `tests/unit/test_replicate_weight_shards.py` (6 tests) |
| S3 | A design test runs 12 A31m draws with the refit's learners frozen to the full-sample fits (record and replay; 99 replayed fits per draw = 3 × 33). The (L)/(R) BRR ratio reads 1.39 unmutated and 0.94 mutated, and the control turns red. | `test_a_refit_that_freezes_the_nuisances_turns_the_refit_path_control_red` |
| N1 | Each allowance's source is stated with its probe SE, as an empirical margin about one probe SE past its source. A31m (R) Fay is marked as assumed and the JKn mechanism as a hypothesis; S3, U and P are unprobed for `cross_fit`. There is no evidence page yet; it inherits this text at registration. | `FIT_ALLOWANCES` comment, s1-declaration.md |
| N2 | `extend` now triggers on the SE alone: an arm's centre SE above `EXTENSION_SE_TOLERANCE` (1.25) times its cell's planned SE, whether the cell is sized or not. `CENTRE_SE_TARGET` is removed. | `statuses`, design test |
| N3 | The fit factor is bootstrapped jointly over the shared-point draws (`_joint_relative`), with an exact check against the one-frame bootstrap. | pilot, design test |
| N4 | `CONFIGURATION["pilot_files"]` records the SHA-256 of every committed `pilot-*` file, and the manifest writes it. The post-pilot test checks it. | study, design test |
| X129 | Timed on the same cells (seconds per fit), the default library ran B15 10.12, B31 12.99, B63 17.63, S3 16.39, U 29.19, P 13.02, R0 37.92. The ensemble ran 0.70, 2.31, 3.90, 0.89, 1.74, 1.80, 7.30. Per guide/studies.md #1107 the default library is kept only at no more cost, so config B keeps the ensemble. The arm certifies no learner, and no registration string names a learner class. | study, s1-declaration.md |
