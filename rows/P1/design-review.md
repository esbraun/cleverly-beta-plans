# Design review: `projection-compositions` and `learned-rule-ep-declared` (P1, rev 2.1)

Reviewed at cleverly-tmle `347267b` (studies declared in `e16a437`), plan rev 2.1 section 5.
Read-only on both repos. Every timing below was measured on this 4-vCPU container, single
thread (`OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1`), at most two processes at a
time, through the studies' own fit functions (`projection_compositions_properties._replicate`,
`learned_rule_ep_declared.calibration_row`, `_learned_rule_law.fit` and `harness`). Scripts and
logs: this directory (`time_proj.py`, `time_ep.py`, `time_ep2.py`, `prof_ep.py`,
`mc_check.py`, `passprob.py`, `smoke_summary.py`, `rep3sl.py`, `*.log`).

## Verdict: queue after fixes

The laws, truths and controls are sound: two families of truths and the `mtreat` efficiency
bound agree with an independent 4,000,000-draw Monte Carlo, every control fails in its
direction with power 1.000, and positivity and cell sizes are adequate. The run cannot be
queued as committed, for four reasons: the projection study's summary step raises on its
first calibration cell, the EP study has no summary step at all, the EP `S` cells do not
compute the paired limit-rule fit that their declared reading needs, and the `L` cells cost
3.5 times the plan's estimate. The `L` cost is feasible at about 565 CPU-h (35 h on 16
cores) as designed, or about 313 CPU-h (20 h) once the harness stops refitting each fold's rule.
No law, margin or learner class needs to change.

Counts: **4 blockers, 7 should-fix, 4 nits.**

## Measured cost and budgets (16 cores)

| cell type | n | measured s per replicate | plan s |
| --- | --- | --- | --- |
| `insample_2k` (Wald + B = 200 bootstrap, in sample) | 2,000 | 8.9 | 12 |
| `insample_crr_2k` | 2,000 | 12.3 | 20 |
| `boot_stacked_2k` | 2,000 | 35.8 | 44 |
| `mtreat_4k` (incl. `complete_case` refit) | 4,000 | 0.86 | 0.7 |
| `mtreat_both_4k`, `mtreat_crr_4k`, `mtreat_dr_4k` | 4,000 | 0.48, 0.46, 0.42 | 0.7 |
| `strata_4k`, `strata_crr_4k` | 4,000 | 0.65, 0.73 | 0.65, 0.7 |
| `rep3_obs_4k`, `rep3_crr_4k` | 4,000 | 1.83, 1.90 | 1.4 |
| `rep3_sl_2k` (ensemble, 5 folds, repeats 3) | 2,000 | 80 to 88 (10 fits) | 111 |
| `rep3_null_2k`, `rep3_power_4k` | 2,000 / 4,000 | 0.70, 1.5 | 0.6, 1.0 |
| EP `S` (`nonexc`, fit + harness) | 16,000 | 3.4 | 5 (with pair) |
| EP `S` (`optimal`) | 16,000 | 2.7 | 5 |
| EP `L` (`nonexc`), fit + harness | 1,000 / 2,000 / 4,000 / 8,000 | 55 / 62 / 63 / 75 | |
| EP `L` (`nonexc`), fit + harness | 16,000 | **104 (fit 52.0 + harness 51.8)** | 30 |
| EP `L` (`optimal`) | 2,000 | 50 (0.81 of `nonexc`; 16,000 extrapolated at 85) | 30 |

`L` scales as about 50 s + 3.3 s per 1,000 rows. A cProfile of one `L` fit at n = 4,000
(55 s) puts 44 s in 310 `HistGradientBoostingRegressor.fit` calls (10 outer folds x (5 inner
folds x 6 sizes + 1 refit)), and 31 s of those in `_bin_data` -> `_weighted_percentile`
(78,740 calls): scikit-learn 1.9.1 bins with weighted percentiles whenever `sample_weight` is
passed, and `fit_learner` passes the unit weights. The harness then refits every fold's rule
(`_learned_rule_law.fold_rule` -> `fit_fold_rule`), which doubles the cost.

| study | plan CPU-h | measured CPU-h | wall on 16 cores |
| --- | --- | --- | --- |
| `projection-compositions` at R = 6,000 (run 196, of which `rep3_sl_2k` 138; pilots 99) | 395 | **295** | 18.5 h |
| `projection-compositions` at R = 12,400 (top of the plan's range) | 660 | **493** | 30.8 h |
| `learned-rule-ep-declared` at R = 4,800 (`L` 391, pilots 118, primaries 35, leak control 8, `S` 13) | 187 | **565** | 35.3 h |
| the same with `L` at R = 7,200 (the shipped sibling's assured count) | | **760** | 47.5 h |
| EP at R = 4,800 with the harness reusing the fit's fold rules (finding B4) | | **313** | 19.6 h |
| EP with `L` at 7,200 and the harness fix | | **411** | 25.7 h |

The projection study comes in under budget; the EP study is 3.0 times over at the declared R.
The fold-leak control is costed at an upper bound of 60 s per replicate.

## Gated cells

Pass probabilities are under a correct estimator (true SE ratio 1, nominal coverage) at the
declared R, from `repeated_sizing.calibration_pass` (margins `[0.93, 1.07]`, CP `[0.92, 0.98]`
at 99%); the brackets give the pass at a true ratio of 0.98 / 1.02. Control power is for the
control that shares the cell's fits. "Smallest cell" is the smallest per-fit regression or
evaluation cell at the declared n. Seconds are measured.

| gated cell(s) | rows | pass prob. | control (power) | smallest cell | s / fit |
| --- | --- | --- | --- | --- | --- |
| `insample_2k_*__wald_diff` | 3 | 1.000 (0.999 / 0.997) | `boot_shrunk_2k_*` n/a here | ~1,000 rows per arm, 22 spline terms | 8.9 |
| `insample_2k_*__boot_diff` | 3 | 1.000 (0.999 / 0.997) | `boot_shrunk_2k_*` (1.000) | same, per resample | (shared) |
| `insample_crr_2k_*__wald_crr`, `__boot_crr` | 3 + 3 | 1.000 (0.999 / 0.997) | none on this scale | ~1,000 per arm | 12.3 |
| `mtreat_4k_*__mtreat` | 2 | 1.000 | `complete_case_4k_intercept` (1.000; 0.90 own SD) | ~1,150 recorded arm-1 rows; min `g_c,a` 0.043 | 0.86 |
| `mtreat_both_4k_*__mtreat_both` | 2 | 1.000 | none (Pi omission would read SE ratio ~0.9) | ~930 arm-1 rows with Y; min `g_c,a Pi` ~0.026 | 0.48 |
| `mtreat_crr_4k_*__mtreat_crr` | 2 | 1.000 | none | ~1,150 | 0.46 |
| `mtreat_dr_4k_{intercept,W1}` (bias) | 2 | 1.000 at -0.027 / -0.002 own SD, R = 1,000 | `no_treatment_observation_4k_intercept` (1.000; -4.18 own SD) | as `mtreat_4k` | 0.42 |
| `strata_4k_*__strata` | 9 | 1.000 | `marginal_as_stratum_4k_{intercept,W1}` (1.000; 4.43 and -2.15 marginal SD) | stratum-1 validation ~160 rows per fold; arm training ~1,800 rows, 23 terms | 0.65 |
| `strata_crr_4k_*__strata_crr` | 9 | 1.000 | none | same | 0.73 |
| `rep3_obs_4k_*__rep3` | 3 | 1.000 | `se_over_root_r_4k_*` (1.000) | 3,600 training rows | 1.83 |
| `rep3_crr_4k_*__rep3_crr` | 3 | 1.000 | none | same | 1.90 |
| `rep3_sl_2k_*__rep3_sl` | 3 | 1.000 at ratio 1; the median rule's displacement adds 0 to 0.6% to the SE here (S1) | none | 1,600 training rows | 85 |
| `heterogeneity__rep3_sharp_null` (type I, R = 2,400) | 1 | 1.000 at size 0.05 | | 2,000 | 0.70 |
| `heterogeneity__rep3_slope_0.10` (power, R = 1,000) | 1 | 1.000 at 0.933; 1.000 at 0.907 | | 4,000 | 1.5 |
| primary `mtreat_4k` (1,000 reps) | 2 | ~1.000 at coverage 0.95 | | as above | 0.86 |
| EP `{nonexc,misspec,optimal}__S` (R = 4,800) | 3 | 1.000 at 1; 0.998 at 0.985 | `S_shrunk` (1.000) | 2,880 rows per (W2, arm) in an inner fold | 3.4 / 2.7 |
| EP `{nonexc,misspec,optimal}__L` (R = 4,800) | 3 | 1.000 at 1; 0.928 at 0.97; 0.685 at 0.96 | `L_fold_leak` (1.000 at the shipped coverage 0.008) | same | 104 / 104 / ~85 |
| EP primaries `{S,L}_{nonexc,misspec}_2k` (1,000 reps) | 4 | coverage-floor leg: 0.755 at true coverage 0.930, 0.909 at 0.935, 0.978 at 0.940 (S6) | | ~290 rows per (W2, arm) in an inner-inner fold | ~1.5 / 62 |

Family-wise, `projection-compositions` at R = 6,000: probability of at least one false red is
below 0.001 when every true ratio is 1, 0.057 when all 45 calibration rows sit at 0.98 and 0.111
at 1.02 (every bias, type-I, power and control row adds less than 0.001). The EP calibration family
cannot be computed before its pilots. At the shipped T51 ratios (0.999, 1.008, 0.985) the `S`
arm passes with probability 0.998 at 4,800. The four EP primaries' floor leg, at the shipped
pilot's coverage 0.930, has a joint pass of 0.755^4 = 0.32, a 68% chance of a red primary.

## Laws and truths (check 1)

Independent check, 4,000,000 draws (`mc_check.py`), against the study's quadrature truths:

| quantity | Monte Carlo | study |
| --- | --- | --- |
| `mtreat` difference (intercept, W1) | 0.07149, 0.11010 | 0.07148, 0.11008 |
| `mtreat` log ratio | 0.12860, 0.18351 | 0.12862, 0.18345 |
| `strata` difference, S=1 | 0.18625, 0.01469, 0.08529 | 0.18625, 0.01464, 0.08544 |
| `strata` log ratio, S=1 | 0.36533, -0.07775, 0.13819 | 0.36532, -0.07778, 0.13842 |
| `strata` log ratio, marginal | 0.23022, 0.06505, 0.15769 | 0.23010, 0.06514, 0.15793 |
| `mtreat` efficient SD at n = 4,000 | 0.021278, 0.036110 | 0.021275, 0.036127 |
| smallest `g_c,a` | 0.0428 | 0.0425 |

All agree within Monte Carlo error (the W3 rows differ by about 1.5e-4, the MC SE of a slope
on 4M draws). The estimands are well defined (Gram matrices positive definite; the log-ratio
roots solve by Newton from zero). Positivity: `g_c,a >= 0.043`, `g_c,a Pi >= ~0.026`
(`Pi >= 0.60`), and the RM30 `g0` in `[0.38, 0.57]`.

Controls in their own SD (the bias rule divides by the control's own empirical SD,
`properties.py:1413-1427`): `complete_case` 0.90 SD (design test 0.825 in the composite SD,
conservative); `no_treatment_observation` -4.18 SD (design -2.54); `marginal_as_stratum` 4.43
and -2.15 marginal SD (design 2.80 and -1.35 stratum SD). `mtreat_dr`'s estimator SD under the
wrong `Qbar` is 1.028 times the efficient SD, so its standardized bias is -0.027 and -0.002.
A smoke over `mtreat_4k`, `mtreat_dr_4k`, `rep3_obs_4k` and `strata_4k` (3 replicates each)
wrote every declared row with finite values in the predicted direction (complete case about
+0.02, `pi_A` dropped about -0.05 on the intercept).

## Findings

### Blockers

**B1. The projection summary raises on its first calibration cell, and no driver path has
been exercised end to end.** Declaration change: no (cell kinds and arms keep their meaning).
`calibration_verdicts` (`tests/studies/evidence/property_verdicts.py:1270-1302`) reads each
cell's kind as `cell.rsplit("__", 1)[-1]` and accepts only the positive suffix (default
`"correctly_specified"`), `SE_CONTROL_SIDES`, `COVERAGE_CONTROLS` and `noise_control`.
`summarize_properties` (`tests/studies/projection_compositions_properties.py:317`) passes no
`positive_suffix`, so the kinds `wald_diff`, `boot_diff`, `mtreat`, `strata`, `rep3` and so on
are unknown, and `boot_shrunk_2k_*` and `se_over_root_r_4k_*` have no `__` at all. Measured:
`smoke_summary.py` stops with `ValueError: unknown calibration cell kind 'mtreat'`. The
diagnostic `boot_stacked` rows would hit the same branch. `regenerate.py:2153-2168` writes the
rows before summarizing, so the fits are recoverable from the checkpoints, but the run cannot
publish.
*Fix:* pass `positive_suffix=` with the 12 positive arm names plus a diagnostic exemption for
`boot_stacked`, and rename the two controls `<group>_<term>__shrunken_se_control` (the shared
kind, side below) or add their kinds to `SE_CONTROL_SIDES` with clause bindings. Then run the
declared smoke form (`--replicates 2 --output <scratch>`) through `regenerate` for every group,
so the accounting rules (`PROPERTY_RULES`, clause bindings) are exercised too.

**B2. `learned-rule-ep-declared` has no summary step, no accounting hooks and no entry point.**
Declaration change: no for the module, yes for the cell names. `properties_module` is the study
module itself (`learned_rule_ep_declared.py:155`), which defines neither
`summarize_properties` nor `PROPERTY_WITNESS`. `regenerate.py:2128-2129` reads
`properties.PROPERTY_WITNESS` when the property phase starts, after the primary phase. The cell
names would also fail `calibration_verdicts`: `nonexc__S` has kind `S`, and `S_shrunk` and
`L_fold_leak` have none. Neither study has `tests/canonical/<slug>/regenerate.py`, where the
red-cell reading is declared by convention (`tests/canonical/learned_rule_ep/regenerate.py`,
`conditional_projection/regenerate.py:12-38`).
*Fix:* add a properties module as `learned_rule_ep_properties.py`: `summarize_properties` with
`positive_suffix=("S", "L")`, cells `nonexc_S__shrunken_se_control` and
`nonexc_L__validation_rule_control` (the shared coverage-control kind that the shipped control
used), plus `PROPERTY_WITNESS` and `FAILURE_BOUND`. Add both `regenerate.py` files carrying the
red-cell readings of plan 5.0 and 5.2, and smoke both through `regenerate`.

**B3. The `S` cells do not run the paired limit-rule fit that their declared reading reads.**
Declaration change: yes (columns). Plan 5.2 declares that a cell red above the band reads as
the fixed-rule CV-TMLE's conservative variance only when its paired limit-rule fit's SE ratio
sits above 1 by about the same amount. Plan 5.2 also says "Paired limit-rule fits run for the
`S` cells only (publishing `limit_estimate`, `limit_std_error`, `limit_truth`)". But
`calibration_row` (`learned_rule_ep_declared.py:265-322`) fits only the declared rule. An `S`
cell red above the band would therefore be undiagnosable without a rerun. In the same way, the
`L` cells discard the harness's `oracle_se` (`_learned_rule_law.py:594-600`). That is the column
the shipped reading of a red below the band (rule-learner fold covariance) reads, so an `L` red
below the band would have to be rerun to be read.
*Fix:* add the shipped paired fit (`_learned_rule_ep_law.paired_fit` with a fixed rule at
`limit_scores` of the declared member) to the `S` rows. Publish `oracle_se`,
`rule_rows_checked` and `solver_warnings` on every calibration row, as the shipped study does.
Write the shipped below-band reading for `L` into the red-cell declaration.

**B4. The `L` cells cost 3.5 times the plan's estimate, so the EP study is 3.0 times over
budget.** Declaration change: yes for the harness rule, no for the learner. Measured 104 s per
replicate at n = 16,000 (fit 52 s, harness 52 s) against the plan's 30 s. The EP study's cost
goes from 187 to 565 CPU-h at R = 4,800 (35 h wall), and to 760 CPU-h at R = 7,200. Plan 5.0's
own rule (">1.5 times its estimate -> its own declared run") moves `L` to a separate declared
run, and no code reads that rule (S7). The run is feasible, but half of it is a recomputation.
*Fix, statistically best first:*
1. The harness reuses the fit's own fold rules. A study-side wrapper records each fold's fitted
   rule from `fit_fold_rule` during the fit, and the harness integrates those on the grid. The
   truth is the same object, bit for bit, because the learner is seeded. Refit and compare
   (`HarnessMismatch`) on a declared subsample, for example the pilot and every 25th replicate.
   This halves `L` (313 CPU-h at 4,800; 411 at 7,200) and changes no estimator, law or gate.
2. Optional, and outside the study: `fit_learner` could pass `sample_weight=None` when every
   weight is equal. scikit-learn 1.9.1 HGB took 0.110 s with unit weights and 0.057 s without,
   with identical predictions on an 11,520-row benchmark. That would cut a further ~35% of the
   fit. It is a library change that can move bins for other studies' HGB learners, so it needs
   its own provenance reasoning; I do not recommend it for this row.
3. If more is needed: `max_iter=50, learning_rate=0.2` keeps a greedy depth-2 booster (the same
   claim in T51's limit sentence) at about half the boosting cost.

Do not move `L` to a fixed sieve, fewer laws or a smaller n. Plan 8.4's reason (the learner
inside the CV size step) and the n = 16,000 comparability with `learned-rule-ep` are what make
the cell worth running.

### Should-fix

**S1. `rep3_sl_2k` does not see the split displacement it was added to see.** Declaration
change: yes (the claim and possibly the cell). On eight measured fits (`rep3sl.py`) the reported
SE exceeds `se_without_displacement` by 0 to 0.62% (mean 1.0010, 1.0022 and 1.0014 by
coefficient), the same as the GLM cell (`rep3_obs_4k`, under 0.1% in the smoke). A 0.2%
difference is a tenth of the SE ratio's 99% half-width at R = 6,000 (~0.025). The cell is a valid
calibration of repeats with an ensemble. But plan 5.1's "the cell where split displacement is
material" and 8.7's cost argument (138 to 286 CPU-h, half the study) do not hold, and the
declared "red above the band" reading for repeated rows cannot fire. No cell measures the median
rule's displacement term, which rests on RP2 and RP3 alone. *Fix:* restate the claim, as
calibration of the repeated median rule with ensemble nuisances. Then either accept the cost on
that ground or swap in a cheaper flexible learner (the coordinator's call). If a displacement
cell is wanted, it needs a law and learner with a split SD that is a material share of the SE
(an unstable learner at small n), designed and measured before declaration.

**S2. No pilot driver, and the pilots would reuse the declared streams.** Declaration change:
yes (stream names). The plan's pilots (3,200 per arm; 1,400 per EP cell) must run "on their own
named streams" (plan 5.0). Neither module has a pilot entry point. The obvious one,
`generate_property_rows(budget=3200)`, draws `stream_seed(STUDY, "property_sample", label, r)`
for `r < 3200`, so the pilot would be the first 3,200 declared replicates. The projection fits
also take `random_state=replicate` (`projection_compositions_properties.py:192`;
`primary_rows`, `projection_compositions.py:845`), the same fold seeds for every group,
pilot and run. *Fix:* add `pilot_rows()` on a `"pilot"` label and its own `fold_partition`
label, write the pilot CSVs, and compute R in the design tests from them
(`calibration_replicates` with `influence_correlations`). Use `stream_seed(STUDY,
"fold_partition", label, r)` for the projection fold seeds.

**S3. The `L` arm's budget (4,800) is copied low.** Declaration change: yes (budget). The
shipped `learned-rule-ep`, with a less variable curve, needed R = 7,200 for its misspecified
cell to reach 0.90 assurance (`tests/unit/test_learned_rule_ep_design.py:316-344`). At a true
ratio of 0.97, 4,800 passes with probability 0.928 and 7,200 with 0.991; at 0.96, 0.685 and
0.880. A greedy final learner adds rule-learning variance. *Fix:* budget `L` at 7,200
(411 CPU-h with B4's fix) and let the pilot rule raise it.

**S4. `optimal__L` gates a limit the plan says it does not claim.** Declaration change: yes
(reading). The cell's truth is the value of `d0` (`optimal_law.law_limit`,
`learned_rule_ep_declared.py:203`), so it passes only if the `L` fold rules have negligible
regret at 16,000. Plan 5.2 says "No limit is claimed" for `L`. A red here measures the greedy
learner's regret, not a variance defect. *Fix:* declare its reading as the shipped
`optimal_known_g` reading does (regret-driven red -> `reporting`). Publish the per-replicate
regret, which is free from the harness's fold values minus `Psi_{d0}`.

**S5. The `se_without_displacement` reading has no interval in code.** Declaration change: no.
The declared reading needs the 99% interval of that ratio in `[0.93, 1.07]` (plan 5.0).
`declared_readings` (`projection_compositions_properties.py:289-309`) publishes the point ratio
only. The rows keep the column, so this is computable after the run. *Fix:* bootstrap it with
the summary's own resampling seed, as `se_ratio` is.

**S6. The EP primaries have a 68% designed chance of a red at the shipped coverage.**
Declaration change: yes (reading or count). With 1,000 replicates the floor's 99% CP lower end
needs an observed coverage of about 0.921. At the shipped pilot's 0.930 a cell passes with
probability 0.755 (2,000 replicates: 0.986), and four primaries pass jointly with probability
0.32. *Fix:* carry over the shipped reading (a red floor with the n = 16,000 cells green is the
finite-sample rule-learner deficit, reported), compute the four cells' assurance from the
pilots, or both. Raising the `L` primaries to 2,000 costs 34 CPU-h.

**S7. The smoke's cost gate and the declaration's file list are not in code.** Declaration
change: no. Plan 5.0: "if any group's cost exceeds 1.5 times its estimate, that group runs as a
second declared run". `Group.seconds` exists, but nothing compares the smoke's seconds with it,
and the EP module has no seconds at all. Neither record lists `property_artifacts`, the run
directory or the pilot CSVs for commit. *Fix:* the design tests read the committed smoke
timings against `Group.seconds` (and EP's), and the declaration names every file a run writes.

### Nits

**N1.** `Group.seconds` and `design_numbers()["cpu_hours"]` carry the plan's estimates. Replace
them with the measured values above (projection 295 CPU-h at 6,000; `L` 104 s).
**N2.** `no_treatment_observation` on `W1` is -0.85 of its own SD (power 1.000 at R = 1,000).
The plan dropped it by reading the composite SD (-0.51). It could be a second control row.
Declaration change if added.
**N3.** `boot_shrunk` and `se_over_root_r` are pipeline controls (ratio 0.70 or 0.577 times
the cell's own). They detect a reading defect, not an instrument insensitivity. That is as for
`shrunken_se_control` elsewhere, and is fine as long as the page does not claim more.
**N4.** `StudyRecord.modules` for `projection-compositions` omits the median-rule and band code
(`src/cleverly/inference/influence.py`, `results.py`, `multiplier.py`), which
`test_study_provenance` will ask for at registration.

## What was not checked

The EP calibration family and the arms' R need the pilots. I timed 1 to 3 fits per cell type, not
a distribution. The 16-core machine's per-core speed relative to this container is unknown, so
the wall times assume equal speed. I did not recompute the EP `S` limit thresholds or regret
(the design test does, and the accepted plan reviews read them).

## Resolution (implementer, 2026-11-14)

Branch `claude/project-thread-p7j75p`. Commits: 2dd2249 (EP final learner without unit weights),
05698fa (projection-compositions), 01efafc (learned-rule-ep-declared). Declaration changes are
listed in plan rev 2.2. Smokes ran on the `smoke` streams only, one injected recordable failure
each, and their timings are committed.

| finding | resolution |
| --- | --- |
| B1 projection summary raises; no driver path | fixed, 05698fa: control cells carry the shared kinds (`__shrunken_se_control`, `__independent_splits_control`); `boot_stacked` diagnostic; `tests/canonical/projection_compositions/regenerate.py` (declared run, property smoke through `_property_artifacts`, red-cell readings); shared `tests/canonical/property_smoke.py`; `calibration_verdicts` passes a diagnostic row with no verdict (witness fails with the skip removed) |
| B2 EP study has no summary, accounting or entry point | fixed, 01efafc: `learned_rule_ep_declared_properties.py` (summary, `PROPERTY_RULES`, witness) and `tests/canonical/learned_rule_ep_declared/regenerate.py` with readings; smoke ran end to end |
| B3 `S` cells lack the paired limit-rule fit | fixed, 01efafc: `paired_fit` on the same folds; `limit_*` columns and `limit_se_ratio` |
| B4 `L` cost 3.5x | fixed, 01efafc + 2dd2249: the harness integrates the fit's recorded fold rules and refits every 25th and every pilot replicate exactly (perturbed-rule witness raises `HarnessMismatch`); unit weights dropped from the final learner (equal fits, about half the time). Learner, laws, n and gates unchanged. Measured `L` 38.5 s, `optimal__L` 34.0 s |
| S1 `rep3_sl_2k` sees no displacement | fixed, 05698fa: cell dropped (0 to 0.62% over 8 fits measures nothing); 11 arms, 42 rows |
| S2 no pilot driver; shared streams | fixed, 05698fa + 01efafc: `*_pilot.py` drivers on `pilot_sample`/`pilot_fold_partition`; smoke streams; fold seeds per group |
| S3 `L` budget low | fixed, 01efafc: R = 7,200 |
| S4 `optimal__L` gates an unclaimed limit | fixed, 01efafc: diagnostic, 2,400 replicates, `regret_mean` published |
| S5 `se_without_displacement` reading has no interval | fixed, 05698fa: `se_ratio_without_displacement_ci_lower`/`_upper` |
| S6 EP primaries 68% red | fixed, 01efafc: 2,000 per cell; each at least 0.98, all four at least 0.90 at coverage 0.930 |
| S7 cost gate and file list not in code | fixed, 05698fa + 01efafc: `COST_GATE`, `SMOKE_TIMINGS`, `RUN_FILES`, `CONDITIONAL_RUN_FILES`, design tests |
| N1 seconds and CPU-h are estimates | fixed, 05698fa + 01efafc: measured; projection 58 + 25 pilot CPU-h (295 included `rep3_sl_2k`), EP 206 + 49 pilot |
| N2 `no_treatment_observation` on `W1` | rejected: the control exists to show the study sees the `pi_A` factor, and its intercept row already fails at −2.54 SD with power > 0.9999; a `W1` row adds no detection and only a declaration change |
| N3 pipeline controls | no change: the pages claim no more than a reading-defect control |
| N4 modules omit median-rule and band code | fixed, 05698fa |
