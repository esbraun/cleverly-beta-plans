# P1 part (a): re-review of the PR-a fixes and the declared study

Reviewed: branch `claude/project-thread-r45xys` at `dd697cdb` (fix commits d7e144f1, 92af62af,
0bc91969, dd697cdb), against P1-impl-review-a.md, P1-design-review-a.md, the response in
P1-progress.md and P1-plan.md rev 2.2. Reviewer: re-review subagent, 2026-11-05.

Probes, logs and saved replicate records are in
`/tmp/claude-0/-home-user/b1a57f55-acf2-574c-a239-db51ada81161/scratchpad/p1a-rereview/`
(`pilot.py`, `one_each.py`, `wsl.py`, `smoke.py`, `smoke_fail.py`, `inject/sitecustomize.py`, `m1.py`).
Every pilot drew from `stream_seed(STUDY, "rereview_pilot_disjoint", label, r)`, which is disjoint
from the declared `property_sample` streams and from `SEED`. All runs used `OMP_NUM_THREADS=1`.
Two source files were mutated and then restored, and their sha256 was checked
(`targeting.py` 97ed2f5e…, `effect_curves.py`). The tree is clean at `dd697cdb`.

## Verdict: fix first

Most of the work is done and done well. The driver runs end to end. The failure accounting
covers every family. The ladder learner is correctly specified. The ensemble cell runs the
ensemble with the weights, and every bias control detects by a wide margin. Two things still
need fixing before 50 CPU-hours are spent. One declared control row cannot fail as declared. The
ladder's 1k calibration rows are close to certain to read red under the declared red-cell
reading. Both come from the same gap: design review B6 asked for a pilot of SE ratios, and none
was run. Every pass probability is computed at SE ratio 1. The fixes are cheap: about 3 CPU-hours
of pilot plus a small edit to the declaration.

## Blockers

### RB1. `clustered_4k_W3__row_variance_control` cannot fail as declared

`tests/studies/conditional_projection.py:478` (`controls={"iid_se": ALL_TERMS}`) and `:1298`
(`IID_SE_RATIO = 0.78`, which `design_numbers` applies to all three terms).

`W3` is a row-level covariate in the clustered law, so ignoring the clusters barely changes its SE.
Pilot of 1,800 replicates, as the ratio of the mean iid SE to the empirical SD:

| term | iid-SE ratio | declared |
| --- | --- | --- |
| intercept | 0.782 | 0.78 |
| W1 | 0.784 | 0.78 |
| W3 | **0.971 to 0.982** | 0.78 |

The plan's own `clus.py` output already read `[0.776 0.78 1.002]`. The rule
`se_ratio_leaves_band(..., "below")` needs the 99% upper end below 0.93, so the W3 control row
fails with probability about 1. Under the declared reading ("a control that does not detect is a
red of the study"), the clustered cell's claim would then be withheld, and the run would raise
under `publication_policy="gated"`.

**Fix.** Publish `iid_se` rows for `("(intercept)", "W1")` only. Compute the ratio per term in
`design_numbers` instead of copying 0.78: a quadrature of the cluster-summed IC variance against
the row-level one, or a committed pilot number. Then update the doc table line in
`docs/technical-reference/conditional-effects.md:233`.

### RB2. The `slow_1k` calibration rows are close to certain to read red, and the declaration calls that a defect

The `slow_*` groups have `calibration=True`, so 9 ladder rows sit in the gated
`interval_calibration` family. The ladder's nuisances are off by `5 n^{-1/3}` on purpose. The
plug-in IC variance then overstates the estimator's spread at 1k. This is the familiar
conservative-variance effect when the nuisances are wrong and the treatment model is estimated.
Pilot SE ratios:

| rung | reps | intercept | W1 | W3 |
| --- | --- | --- | --- | --- |
| `slow_1k` | 1,500 + 2,000 | 1.039, 1.035 | 1.060, 1.047 | 1.075, 1.044 |
| `slow_4k` | 800 | 1.007 | 1.022 | 1.002 |
| `slow_16k` | 240 + 400 | 0.986, 1.005 | 1.038, 1.029 | 1.066, 0.989 |

`calibration_row_pass(4800, r)` gives 0.76 at 1.035, 0.59 at 1.04, 0.23 at 1.05 and 0.07 at
1.058. The pooled `slow_1k` ratios are about 1.037, 1.053 and 1.057, so P(all three rows pass) is
about 0.7 × 0.2 × 0.1 ≈ 0.01 to 0.03. The 99% interval of such a red row excludes 1, so the
declared reading in `tests/canonical/conditional_projection/regenerate.py:12-15` files it as a
defect suspect and requires a fresh declaration and a re-run. The outcome is predictable now. The
coverage is fine (0.953 to 0.961), so this is conservatism and not a defect.

**Fix (owner decision; it changes the declaration, and it is legitimate before the run).**
Choose one of these:

- (a) take `interval_calibration` off the ladder (`calibration=False` on `slow_*`). The ladder then
  claims what 2.4 needs: bias inside ±0.25, with the slope reported. Amend plan 5.1, whose ladder
  row claims calibration at "0.953 at bias/SD 0.14", which was computed at ratio 1.
- (b) keep the rows and declare, before the run, that a ladder calibration row whose SE-ratio
  interval lies above 1 and whose coverage interval clears 0.92 is a conservative red, read as
  `reporting`. Compute its probability in the design test.

Option (a) is cleaner. Option (b) adds a reading that the shipped verdicts do not express.

### RB3. The family-wise pass probability is computed at ratio 1, not at the measured ratios (design review B6, not done)

`design_numbers` and `test_the_family_wise_rate_at_calibration` (0.996) assume that every SE is
exactly calibrated. The design review asked for a pilot of about 2,400 replicates per cell, on
disjoint seeds, to pin the ratios before declaring. It was not run. My pilots of the GLM cells
(SE of each ratio is about 0.018 at 1,500 reps and 0.022 at 1,000):

| cell | reps | intercept | W1 | W3 |
| --- | --- | --- | --- | --- |
| `trial_2k` | 1,500 + 2,000 | 0.966, 1.019 | 0.992, 0.995 | 1.058, 0.984 |
| `obs_1k` | 1,500 (+ review's 2,000 on W3: 1.035) | 1.002 | 0.988 | 1.029 |
| `obs_4k` | 1,500 + 1,500 | 0.965, 1.017 | 1.003, 0.996 | 1.040, 1.018 |
| `crr_1k` | 1,000 | 1.020 | 0.986 | 1.024 |
| `crr_4k` | 1,000 | 0.972 | 0.970 | 1.021 |
| `multi_4k` | 1,000 | 1.021 | 0.983 | 0.999 |
| `clustered_4k` | 300 + 1,500 | 0.996, 1.011 | 1.082, 1.010 | 0.982, 0.971 |
| `obs_missing_4k` | 1,000 | 0.999 | 1.022 | 0.996 |
| `obs_missing_crr_4k` | 1,000 | 1.020 | 1.010 | 0.990 |
| `assess_score_2k` | 1,000 | 0.990 (RD) | 0.963 | 0.969 |

Most cells are consistent with 1. The `W3` slope of the observational cells sits near 1.03, from
about 3,500 pooled replicates each on `obs_1k` and `obs_4k`, and per-row P(pass) there is about
0.88. Even after RB2, the realistic family-wise P(no false red) is well below the declared 0.996,
perhaps 0.6 to 0.8. The batch-to-batch spread is also wider than the nominal SE suggests
(`trial_2k` W3 read 1.058 and then 0.984), so the declared `se_cv=0.1` and kurtosis 3 should be
checked against the pilot.

**Fix.** Run the pilot the review asked for: about 2,400 replicates per GLM cell on a disjoint
stream. That is about 3 CPU-hours, or under an hour on 4 vCPU. Commit its ratios as constants,
as `SLOW_1K_PILOT_BIAS` already is. Compute each row's and the family's pass probability at the
measured ratios, and assert it in the design test. Do not change R or margins to buy a pass. If
the family number is low, the honest options are to declare the expected finite-sample reds
beforehand or to accept the risk explicitly.

## Should-fix (do not block the run once RB1 to RB3 are settled)

- **S1. Pilot `weighted_sl_2k` before spending 44 CPU-hours on it.** It is the most expensive
  group (3,600 × 43.8 s; one replicate took 38.7 s here) and has no SE-ratio pilot at all. P(pass)
  is 0.81 per row at 0.97 and 0.605 at 1.035. A pilot of 200 to 300 replicates (2.4 to 3.6
  CPU-hours) would pin it.
- **S2. `weights_ignored` fits the spline GLM, not the ensemble** (`_fit`,
  `conditional_projection.py` ~line 905). That is fine as a control, because its displacement
  (-0.47 SD) does not depend on the learner. But `CONTROL_CLAIMS["weights_ignored"]` says "the
  same draws fitted without the sampling weights". Say "with the spline GLM".
- **S3. Ladder learner wording.** `SlowOffset` is a pooled logistic GLM on
  `[A, W1, W2, W3, A·W1, A·sin(πW3)]`, which contains the true logit exactly, plus the offset. That
  is correctly specified and fixes impl-review B2 / design B3 in substance. Plan 5.1 says "per arm
  for mu"; amend the plan text, because no change is needed in the code.
- **S4. Mutation note on the missing-outcome cells.** Dropping `1/Pi` from the TMLE clever
  covariate only (`targeting.py:487`, mutated and restored) moves the `missing_dr_4k` TMLE bias
  rows only to +0.05, -0.01 and +0.145 SD. At R = 1,000 the W3 row could still pass. The SE
  ratios drop to 0.76 to 0.84 on `missing_dr_4k` and `obs_missing_4k`, though, so the
  `obs_missing_4k` calibration rows would catch it. The module docstring says these cells "test
  calibration under MAR only". They also see this defect; update the sentence.
- **S5. Seconds per fit.** Measured here: `obs_missing_4k` 0.54 s and `obs_missing_crr_4k`
  0.69 s, against 0.30 declared. The cost effect is negligible, but the comment says "measured".
- **S6.** `calibration_row_pass` ignores the coverage loss from the ladder's bias (0.15 to 0.18 SD).
  This is minor, and moot under RB2 (a).

## The priorities, item by item

1. **Controls can fail as declared.** Bias controls, from pilots on disjoint seeds, as bias over
   the control's own SD:

   | control | rows | pilot | declared (quadrature) |
   | --- | --- | --- | --- |
   | `ipw` | 1k, 4k, 16k | W1 -0.60, -0.72, -0.95; W3 -0.59, -0.71, -1.00 | -0.43, -0.53, -0.66 (upper-bound SD) |
   | `t_learner` | 4k | W1 +2.42 | +2.29 |
   | `no_weight` | 4k | intercept +4.94, W1 +5.96 | +4.88, +6.10 |
   | `missing_ignored` | 4k | intercept -0.69, W3 +3.46 | -0.71, +3.42 |
   | `weights_ignored` | 2k | not piloted (cost) | -0.47 |

   All of these clear the "wholly outside ±0.25" rule with room to spare at their R. `iid_se` W3
   fails to detect: see RB1. The rows each control does not publish (for example the T-learner's
   intercept at -0.26) are correctly left out. The estimator mutation (S4) is caught by the
   calibration cells.
2. **Ladder, weights and Pi.** The ladder uses the correctly specified GLM with the
   `5 n^{-1/3}` offset (pi: `h`; arm-1 mu: `h + W1`; arm 0: none). `n` is the replicate's n, as
   declared. `weighted_sl_2k` runs the ensemble (spline, HGB and lasso, nnloglik), with 5 outer
   folds and `outcome_by_arm`. A spy counted 15 SuperLearner fits per replicate (5 folds × 2 arms
   + 5 propensity fits), all with the varying row weights. The weight `0.25 + 1.75 expit(6 W3)`
   moves the intercept by 0.47 SD. Pi depends on W3 (range [0.60, 0.93]), and `missing_dr_4k`
   gives the Pi term weight.
3. **Gates read by code; declaration before data.** `conditional_projection_properties.py` reads
   the verdicts: the shared calibration kinds, `bias_verdicts` (equivalence for positives,
   discrimination for controls), and the shared type-I and power rules. `PROPERTY_RULES` and
   `FAILURE_BOUND = 0.01` are set. `STUDY` declares the margins, the `failure_bound`,
   `publication_policy="gated"` and `bias_row_families`. The red-cell reading is in the
   `regenerate.py` docstring. Every property stream is `stream_seed(STUDY, "property_sample",
   label, r)`; the labels are distinct (tested). The primary phase uses `replicate_seed` under
   `SEED`, and the property streams use `RESAMPLING_SEED`. Arithmetic spot checks:
   - per-row pass at ratio 1, R = 4,800: SE-ratio SD 0.0103, half-width 0.0266, P 0.99997;
     coverage CP half-width 0.0081, P about 1. Correct.
   - power `ncx2.sf(5.991, 2, 14.27)` = 0.9326 (pilot rejection 0.947, 600 reps).
   - type-I pass about 1 (pilot size 0.045, 1,500 reps).
   - `slow_1k` bias pass at 0.161: 0.9998. The pooled pilot gives 0.172, where P is about 0.997.
   - all correct as arithmetic. The flaw is the ratio-1 input (RB3).
4. **Driver smoke.** `smoke.py` imports the real modules and caps every group at 6 replicates
   through `generate_property_rows(budget=…)`. It sets `PRIMARY_REPLICATES = 6` and calls
   `tests.canonical.regenerate.main` into scratch `--output`/`--cache` with `--allow-failures`.
   It exited 0 in 93 s on 4 cores. It wrote all 7 artifacts and the manifest, 74 property rows,
   and every declared cell (the driver's own cell-set check passed). `smoke_fail.py` with
   `inject/sitecustomize.py` raises `FloatingPointError` in 6 groups' replicate 1, inside the
   workers. It wrote `property-failures.csv`, the accounting and the witnesses. The accounting
   carries legs for every family: bias equivalent and discriminated, the calibration bands,
   "row variance se ratio below band", the rejection floor and ceiling, and the coverage floor.
   No crash.

   The shared driver's own smoke form (`--replicates k`) skips the property phase entirely.
   A runner who smokes with it has not exercised the property code. Use `smoke.py`'s
   `budget=` route.
5. **Spot checks of the earlier findings.**
   - **B1.** `effect_curves.heterogeneity_test` refuses (`INVALID_DECLARATION`) when no intercept
     column exists, before reading the covariance, and the witness tests pass. Fixed.
   - **M1.** `curve.diagnostics` gives calibration (slope 0.935 on an `obs_4k` fit), the risk
     comparison, stability and modifier stability, all out of fold. The summary prints the status
     in words. Fixed.
   - **M2.** `_pseudo_outcomes` reads `propensity.bounded(g_bounds)` and `bounded_missingness`.
     Fixed. The `pi = 1.0` mutation of `effect_curves.py:657` fails both
     `test_missing_outcomes_enter_through_the_observation_mechanism` cases, and the file was
     restored and its hash checked.
   - **M3.** The witnesses are present (MAR Gateaux, clustered test and band, L-disc df-2
     noncentrality, ensemble weight spy). The 139 tests in `test_conditional_contrast.py`,
     `test_curve_assessment.py`, `test_conditional_projection_design.py` and
     `test_effect_modification_exact.py` pass.
   - **M5.** The user guide, the README and the tech reference say "experimental" and
     "accepted". Fixed. After RB1 to RB3, update the tech reference's "0.99 for the family" and
     the iid-SE sentence (`conditional-effects.md:233-240`).

## What the runner brief needs to change

- **Wall time.** About 50 CPU-hours. On the declared 4-vCPU VM, that is about 13 to 15 hours of
  wall time, not the "3.1 h on 16 cores" in the handback. `weighted_sl_2k` takes 44 of the 50.
- **Preconditions.** A clean tree, `HEAD` equal to its upstream, every thread variable
  (`OMP`/`OPENBLAS`/`MKL`/… per `THREAD_VARIABLES`) set to 1, and an empty `--output` outside
  the repository. Pass no `--replicates`.
- **Pre-run smoke.** Run the `budget=`-capped property route (as in `smoke.py`) on the runner
  host. The shared `--replicates` smoke skips properties.
- **Crash recovery.** A crashed run resumes with a new empty `--output` and the same key, from
  the kept checkpoints. Record both paths in the progress file.
- **Gated failure.** A gated failure still copies the record into
  `tests/canonical/conditional_projection/` and then raises. The runner reports it; it does not
  re-run.
- After the fixes, the brief should list the declared expected-red readings, if RB2 (b) or RB3
  leads to any, verbatim from `regenerate.py`.
