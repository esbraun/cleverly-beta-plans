# X11 PR C study design: `learned-rule-learners`

Declared on cleverly-tmle worktree branch `x11-pr-c` in commit 3ee6b2e (on 5cb0c82), before any
registered run; revised before the run by the commit "Fix design review findings on
learned-rule-learners" after the design review (see "Design review"). Modules: `tests/studies/learned_rule_learners.py`,
`tests/studies/learned_rule_learners_properties.py`, `tests/studies/_learned_rule_learners_law.py`
(plus the RM30 `_learned_rule_law.py`), run form `tests/canonical/learned_rule_run.py` (RM30),
driver `tests/canonical/learned_rule_learners/regenerate.py`. Design constants are checked in
`tests/unit/test_learned_rule_learners_design.py`; the harness, the paired plug-in fit and the
controls in `tests/unit/test_learned_rule_learners_harness.py`. The study is not registered:
registration needs results. Inputs: plan sections 2.3 and 3 and decision 4, and the ten study
design inputs of `X11-C-impl-review.md` (eight numbered items there; all followed below).

## Subject and cells

`TMLE(learned_rule=LearnedRule(loss=<scenario>, learner=<rule learner>), n_folds=10,
cv_evaluation=True, targeting_scheme="pooled", g_bounds="auto")`, `repeats=1`, rows only (no
weights, no clusters), on RM30 `misspecified_limit` with the RM30 learners: main-terms-plus-
interactions logistic outcome learner on (A, W1, W2) (`outcome_learner()`, whose limit misses
W1^2) and the correct logistic treatment learner on (W1, W2). `random_state` is the fold seed;
each fold's inner seed is `SeedSequence([split_seed, v])`, recorded, and needs no stream.

| scenario | rule learner | primary n, replicates | calibration n, replicates |
| --- | --- | --- | --- |
| `blip` | `Pipeline(PolynomialFeatures(2), LinearRegression())` | 2,000, 2,000 | 4,000, 7,200 (diagnostic: 1,000, 2,000) |
| `weighted_classification` | `Pipeline(PolynomialFeatures(2), LogisticRegression(C=1e6, max_iter=5000))`, sample weights abs(D) | 2,000, 2,000 | 4,000, 7,200 (diagnostic: 1,000, 2,000) |

`C = 1e6` (`CLASSIFIER_C`): the objective is sum_i abs(D_i) logloss_i + norm(beta)^2/(2C), so a
fixed C vanishes against the sum and the limit is the unpenalized weighted projection; at 1e6 the
penalty is negligible at these sizes too, as in the unit witnesses. The basis has six columns and
five distinct ones (W2^2 = W2); both learners handle the collinearity (minimum-norm least squares,
and the tiny ridge), and the rule L4 refit is exact.

Seeds: record seed 20263031, resampling seed 20263032 (no other study reads either). Fold seed
`stream_seed(record, "fold_partition", <family or "primary">, <label>, replicate)`; property
sample seed `stream_seed(record, "property_sample", family, label, replicate)`; rule L3 leaves both
labels unmoved (pinned). Pilot label 20263299, read by no declared stream.

## Declared limits (population quadrature, before any run)

`_learned_rule_learners_law.limit_scores` integrates on the RM30 grid (4,001 points of W1 per
W2). Inner limits: Qbar* is the logistic projection of Qbar0 on the outcome learner's design
(ridge removed), g = g0. Blip limit: least-squares projection of E[D | W] on the basis, computed
from the law of D over (W, A, Y); it equals W-g1's projection of the true blip bit for bit on the
rule (E[D | W] = b0(W) when g = g0). Weighted-classification limit: logistic projection of
1{D > 0} with weights abs(D) over (W, A, Y) under (Qbar*, g0) (impl review item 2: integrated, not
read off the blip). Witnesses in the design test: replacing Qbar* by Qbar0 leaves the blip limit
unchanged (1e-12) and moves the classification threshold at W2 = 0 by -0.0018; dropping the
weights (majority sign) moves the classification rule on 5.4% of W.

| limit rule | value | thresholds in W1 (W2 = 0, 1) | share differing from plug-in | near-threshold share, eps 0.01 / 0.001 |
| --- | --- | --- | --- | --- |
| plug-in | 0.5547491 | 0.005025, 0.001387 | | |
| blip | 0.5601869 | 0.317040, 0.278985 | 0.14737 | 0.03525 / 0.00362 |
| weighted classification | 0.5602490 | 0.284236, 0.277309 | 0.13875 | 0.06175 / 0.00600 |
| optimal | 0.5602505 | 0.278233, 0.278233 | 0.13750 | |

Blip numbers reproduce W-g1 (share 0.1474; values 0.55475 / 0.56019 / 0.56025). Blip and
classification limits differ on 0.86% of W. **C3:** each limit score crosses its threshold once
per W2 on [-1, 1] with slope about 0.28 (blip, difference scale) and 0.16 (classification,
probability scale) per unit W1, and the near-threshold share is linear in eps, so neither limit is
exceptional. **Truncation (item 4):** `g_bounds="auto"` resolves to 5/(sqrt(n) log n), 0.014709 at
n = 2,000 and 0.009532 at 4,000; g0(a | W) lies in [0.3775, 0.5744], so the bound does not bind
in the limit (design test). In the pilot the smallest fitted outer g over 12,000 fits was 0.285.

Efficiency bounds (noise-control scale only), SD of the row curve at the limit rule:
`blip` 0.663184, `weighted_classification` 0.662914. `calibration_efficiency_ratio=False`.

## Truth (rule L4)

Per replication, `base.harness` refits each fold's rule through the package's `fit_fold_rule`
with the fold's recorded inner seed and `result.config.g_bounds`, requires the fit's rule on
every validation row (`HarnessMismatch` stops the run), and integrates each rule's value
E Qbar0(d(W), W) on the grid; the truth is the fold average. For a rule learner this refit is a
reproduction of the record through the package's code (impl review finding 13), not an
independent check of the construction: the target is the value of the realized rule whatever its
construction, and the construction's correctness rests on the unit witnesses W-g2 and W-g4.

## Families and replicates

| family | cell | replicates | role and rule |
| --- | --- | --- | --- |
| primary | `blip`, `weighted_classification` at n = 2,000 | 2,000 each | framework defaults (coverage floor 0.90, SE sanity 0.80-1.20, bias equivalence 0.25 SD), on the error |
| `interval_calibration` (n = 4,000) | `<loss>__declared` | 7,200 each | positive: 99% SE-ratio interval in [0.93, 1.07], exact coverage interval in [0.92, 0.98] |
| | `<loss>__shrunken_se_control` (SE x 0.70) | derived | must fall below the SE-ratio band |
| | `<loss>__noise_control` (one bound unit) | derived | must fall below the SE-ratio band |
| | `<loss>__validation_rule_control` | same draws | fold locality: coverage interval must lie wholly below 0.92 |
| `small_sample_diagnostic` (n = 1,000) | `<loss>__n1000` | 2,000 each | role `diagnostic`, no verdict: publishes the SE ratio with its bootstrap interval, coverage and bias with their intervals. Declared fit and paired plug-in fit, no control |

`summarize_properties` passes `rate_labels=()` (one size per phase). `_cells_of` names the
positive, its validation-rule control and both derived controls, so a lost fit costs all four
(unit-witnessed end to end with an injected `LinAlgError`: stamp, reconcile, summary and
`property_accounting`). The shared `interval_calibration` rule reproduces the module's verdicts.

**Fold-locality control (item 5).** `ValidationRowRule` with `validation_rule`: on the same sample
and fold seed, fold v's rule learner is fitted on fold v's validation rows to the pseudo-outcome
of the fit's outer cross-fitted nuisances (truncated at the fit's `g_bounds`); its truth is the
value of those rules (rule L4 on the validation rows). The plan's instrument is under-coverage, so
the control is judged on coverage, not on the SE ratio (its SE is honest: pilot SE ratio 1.05 and
1.04 at n = 2,000 and 4,000): shared code gains `COVERAGE_CONTROLS`, which maps
`validation_rule_control` beside X82's `wrong_gamma_control` to the rule
`coverage.high < 0.92` and its own S2 accounting clause. The learner is the declared one; the
optimism is large (pilot bias 3.2 SE at n = 2,000, 2.6 SE at 4,000, coverage 0.11 and 0.26-0.27),
so no change of learner for the control is needed. **What the control shows (review finding 4):**
it can fail as declared (a rule learned on training rows would lose its bias, cover near 0.95 and
turn the control red), and with a bias of 2.6 to 3.2 SE it passes by a factor of three, so it shows
that the instrument resolves a *gross* fold-locality violation. It is no evidence about the subtle
hazard of plan 2.3, pseudo-outcome nuisances read from the outer cross-fitted predictions at the
rows of T_v, whose leak is of order 1/n and invisible to any calibration cell. That hazard rests on
the unit witnesses W-g3 and W-g4, and the evidence that the declared fit is fold-local is the
positive passing its band. **One-class validation fold:** a validation
fold whose weighted rows carry one sign now gives the constant rule of that sign, the package's
own `fit_fold_rule` convention (edited in `base.validation_rule`, unit-tested with a mutation that
shows the scikit-learn error it replaces). It never occurred in the pilot (a 200- or 400-row fold
of one sign has probability below 1e-30); if it did, the replication would be kept, not lost.

**Value gain (item 6).** Each declared draw also fits the plug-in rule (`LearnedRule()`) on the
same sample with the same fold seed; `measured` refuses the replication if its outer folds differ
from the declared fit's (unit-witnessed mutation). Each primary row and each property row carries
`plug_in_estimate`, `plug_in_std_error` and `plug_in_truth` (the standard error was added after the
design review, finding 3, so a page can quote the plug-in's SE ratio on the same draws); the primary
values are published in `harness.csv.gz` (`replicates.parquet` keeps the shared schema), and the
summary publishes on each positive cell `value_gain_mean`, `value_gain_sd` and
`value_gain_positive_share` of `truth - plug_in_truth`. The primary n = 2,000 gain is quotable
through `claims.py`: `value_gain_mean_<scenario>`, `value_gain_sd_<scenario>` and
`value_gain_positive_share_<scenario>`, read from `harness.csv.gz` (a harness that carries
`plug_in_truth`). No verdict reads them. Expected sign positive, size below the population gap (0.0054 blip, 0.0055
classification). Pilot: mean gain 0.0037 and 0.0039 (positive in 85% and 87% of draws) at n =
2,000; 0.0046 and 0.0048 (94% and 96%) at n = 4,000.

## Pilot

Throwaway label 20263299, script `reviews/x11/scripts/X11-C-calibration-pilot.py`, 4 workers,
one thread per library; each draw fits the declared fit, the control and the plug-in fit with
their harnesses. Rows in the session scratchpad (`pilot/<loss>.parquet`, `<loss>_n4000.parquet`).
No failure, no rule-L4 mismatch in 36,000 harness runs (12,000 draws x 3 fits, every validation
row checked), 2 solver warnings in 12,000 declared fits (blip, n = 2,000), none in the controls.

| n | cell | draws | SE ratio | oracle-SE ratio | coverage | bias | std. bias | control coverage | control bias (SE) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2,000 | blip | 4,000 | 0.9544 | 0.9509 | 0.9418 | 0.00032 | 0.020 | 0.1123 | 3.18 |
| 2,000 | weighted_classification | 4,000 | 0.9708 | 0.9668 | 0.9438 | 0.00001 | 0.001 | 0.1150 | 3.14 |
| 4,000 | blip | 2,000 | 1.0094 | 1.0069 | 0.9530 | -0.00039 | -0.037 | 0.2620 | 2.60 |
| 4,000 | weighted_classification | 2,000 | 0.9925 | 0.9900 | 0.9505 | -0.00009 | -0.009 | 0.2735 | 2.58 |

Bootstrap 99% intervals of the n = 2,000 ratios: blip [0.928, 0.982], classification
[0.943, 1.001]. RM30's registered plug-in at the same law and n reads 0.981 (6,000 draws).

## Sizing and deviation D1 (calibration at n = 4,000)

At n = 2,000 the per-arm rule (`mtp_study_tools.per_arm_replicates((0.9544, 0.9708), 4000)`)
accepts no R up to 40,000: the blip cell's pass probability plateaus at 0.879 (family-wise 0.873;
6,400 gives 0.50 and 0.86). Even an 8,000-draw pilot at 0.954 would plateau at 0.938. The deficit
is real, not pilot noise, and the oracle SE shows it too, so it is not a variance-estimator bug:
the error spreads more than the fixed-rule variance of the realized rules.

**Evidence (design review, label 20263297, rows in the review scratchpad `review_c/`).** The paired
plug-in fit on the same draws separates the rule-learner excess from draw noise and from the shared
nuisance remainder. The fixed-rule variance ratio of the two limit rules is 0.991.

| n | cell | draws | SE ratio (99% boot.) | oracle ratio | error-variance ratio, rule learner / plug-in | coverage |
| --- | --- | --- | --- | --- | --- | --- |
| 1,000 | blip | 3,000 | 0.946 [0.912, 0.979] | 0.940 | 1.051 [0.990, 1.112] | 0.942 |
| 1,000 | weighted_classification | 3,000 | 0.959 [0.927, 0.990] | 0.951 | 1.051 [0.996, 1.117] | 0.937 |
| 2,000 | blip | 4,000 | 0.955 [0.928, 0.984] | 0.951 | 1.059 [1.010, 1.111] | 0.942 |
| 2,000 | weighted_classification | 4,000 | 0.971 [0.944, 1.001] | 0.967 | 1.031 [0.984, 1.074] | 0.944 |
| 4,000 | blip | 2,000 + 2,000 | 1.001 [0.972, 1.029] | 0.998 | 0.993 [0.948, 1.039] | 0.951 |
| 4,000 | weighted_classification | 2,000 | 0.993 [0.952, 1.036] | 0.990 | 0.973 [0.915, 1.038] | 0.951 |

**Mechanism.** Within a fold, the variance of the fold's term given its training rows is exactly the
fixed-rule variance the oracle uses, so the excess is covariance between folds: fold u's rule is
fitted on fold v's validation rows, and fold v's rule on fold u's. The first-order projection of a
fold's term on another fold is zero, so the excess is a second-order (degenerate U-statistic)
remainder of relative order about 1/n, with a constant set by how strongly the rule's parameter
noise correlates with the curve near the threshold. Both carry the IPW residual
(2A - 1)(Y - Qbar)/g, so a rule learner fitted to the pseudo-outcome has a larger constant than the
plug-in rule, whose parameter noise is the logistic score. This is the o_P(n^-1/2) cross-fold
remainder of Theorem 6, not the fixed-rule influence curve.

**What the data support.** At n = 1,000 and 2,000 the error variance of a rule-learner fit exceeds
the fixed-rule variance by about 7% to 13% (SE ratio 0.95 to 0.97), and the paired ratio of the rule
learner to the plug-in is about 1.05, 1.03 to 1.06, and 0.97 to 0.99 at 1,000, 2,000, 4,000. The
excess declines with n and is within about 3% of zero at n = 4,000 (blip pooled 1.001 on 4,000
draws). A 1/n fit is acceptable (chi-square about 3 on 2 df) and a 1/sqrt(n) fit is worse, but the
data do not pin a rate. They do not support "the rule has settled" or "the excess disappears", and
this record no longer says either.

**D1 and its conditions.** The `interval_calibration` cells fit n = 4,000 (`CALIBRATION_N`); the
primary phase stays at n = 2,000 as the plan and the impl review declare. Moving the calibration
size makes the band easier to meet, so it is legitimate only on four conditions, all met: it is
decided before any registered run, from a throwaway pilot, by a declared rule (the per-arm rule
returns no R at 2,000, and the `mtp_study_tools` per-arm screen flags the blip arm at 2,000, so D1
is that diagnosis and not a size search); what the band tests is the asymptotic claim, and the
deficit is a finite-sample term with a specific source, published rather than silenced; the
codebase already calibrates above the primary size where a finite-sample term needs it
(`ipsi_repeated_properties` and `ltmle_repeated_properties` at 8,000, `ltmle_competing_properties`
at 32,000) and RM30 publishes a plug-in deficit at n = 500 under the sanity band while gating at
2,000; and the claim narrows to match (the evidence page states both sizes, and the n = 1,000
diagnostic cell below gives the smaller one an artifact).

**Declared route after a red cell (review finding 1).** `CALIBRATION_N` stays 4,000 whatever the
result, and `CALIBRATION_REPLICATES` stays 7,200 (below). A red `<loss>__declared` cell is diagnosed
under the red-cell table; a finite-sample diagnosis goes to `publication_policy="reporting"` with an
owner row; the calibration size does not move again. A second move after a red verdict would be
gaming.

**R stays 7,200.** The pooled pilot (blip 1.001 on 4,000 draws, classification 0.9925) would allow
4,400 per arm; the declared 7,200 is conservative: per cell it passes with probability 0.998 and
0.979 against the pooled values. The declared pilot's blip 1.0094 sat 0.8 pilot SEs above the pooled
1.001, so sizing from it was not optimistic by much.

**The n = 1,000 diagnostic cell (review finding 2, option taken).** `small_sample_diagnostic`, cells
`blip__n1000` and `weighted_classification__n1000`: the declared fit and the paired plug-in fit at
n = 1,000, 2,000 replicates per loss, role `diagnostic`, no control and no derived cell. No margin is
read and no verdict forms; `passed` and `property_passed` are written `True` on each row to mean the
numbers were computed, and the published role says that none was gated. The summary publishes the
SE ratio with its bootstrap interval, the coverage with its exact interval and the bias with its
interval. Streams: `stream_seed(record, "property_sample" or "fold_partition",
"small_sample_diagnostic", "<loss>__n1000", replicate)`, a family label no other stream reads (an
earlier candidate label, `size_diagnostic`, was dropped because one of its fold seeds coincided with
another study's). **Precision, stated plainly:** the SE ratio of 2,000 normal-error draws has SD
about 1 / sqrt(2 R) = 0.016, so its 99% interval is about 0.04 on each side and its 80% interval
about 0.02; the cell reads the ratio to about +-0.02 as one SD-scale statement, not as a 99%
statement. The review's three-size pilot above (3,000 draws per loss at n = 1,000) is the
throwaway evidence; this cell is the registered artifact. It is not gated, so a smaller or larger
value than the pilot's 0.95 to 0.96 turns nothing red.

At n = 4,000: `per_arm_replicates((1.0094, 0.9925), 2000)` gives R = 7,200, per cell 0.974 and
0.979, family-wise 0.953; 6,800 gives 0.9475. The arm-pooled rule returns no R (tau 0.044,
suspect), so D1 of PR A and PR B (per-arm rule) applies. Coverage is not binding (99% half-width
about 0.0066). The controls: coverage 99% upper end about 0.28 at 7,200, far below 0.92; derived
controls near 0.70.

Primary 2,000 per loss at n = 2,000: 99% coverage lower end about 0.928 and 0.930 against 0.90,
SE ratios 0.95 and 0.97 inside 0.80-1.20, bias equivalence power above 0.999 (pinned).

Alternatives left to the design review: (a) gated calibration at n = 2,000 with R >= 12,000 and
an accepted 30% to 50% chance the blip cell reads red; (b) `publication_policy="reporting"` at
n = 2,000, which publishes the deficit as the claim but leaves the support row without a gated
calibration; (c) the declared D1. D1 keeps the gate and states the small-sample limit.

## Cost and run

Per draw, one core: primary (declared + plug-in, with harnesses) about 1.25 s at n = 2,000;
property (declared + control + plug-in) 1.71 s at n = 4,000 (pilot 1.67 and 1.75). 4,000 primary
plus 14,400 property draws: about 5,000 + 24,600 = 29,600 CPU-s, so about 2.1 hours of fits on 4
cores plus summaries and bootstraps: about 2.3 hours. The 4,000 n = 1,000 diagnostic draws (declared
and plug-in fits, no control) add about 4,900 CPU-s (1.2 CPU-s a draw, measured: the fit is
fixed-overhead dominated, 1.18 s blip and 1.27 s classification at n = 1,000 against 1.76 and
1.84 s with the control at n = 4,000), about 20 minutes on 4 cores; the review estimated 40. The
registered run takes about 34,500 CPU-s, 2.7 hours with summaries and bootstraps (allow 3.5 hours
on the rule-L7 runtime). The inner cross-fit makes each declared fit
about 5 times the plug-in fit (1.1 s against 0.2 s, fit plus refit), as plan decision 4 expected.
Pilot wall: 1,422 s and 1,478 s per 4,000 draws at n = 2,000, 836 s and 879 s per 2,000 draws at
n = 4,000.

Pinned runtime of rule L7 (Python 3.13.7, numpy 2.4.6, scipy 1.18.0, pandas 3.0.5, sklearn 1.9.0,
joblib 1.5.3), one thread per library:

```text
python -u -m tests.canonical.learned_rule_learners.regenerate --jobs 4 --output <empty scratch>
```

Smoke (run here into the scratchpad, 4 replicates, `--property-harness-check 3`): every cell
wrote, rule agreement 1 on every fitted row of all 8 cells, no solver warning, manifest lists the
11 modules (before the review).

```text
python -u -m tests.canonical.learned_rule_learners.regenerate --replicates 4 --jobs 4 --allow-failures --output <scratch> --property-harness-check 3
```

## Registration scope (item 7)

The support row keys to `rule_learner_blip` and `rule_learner_weighted_classification` with the
unweighted, row, pooled, `repeats=1` scope (`_support.point_key` already adds the qualifier), so
weights, clusters, fold targeting and `repeats > 1` with a rule learner stay experimental. The
learner class studied is the six-column quadratic basis (linear regression; logistic at C = 1e6);
other rule learners rest on the theory (any rule that is a function of T_v with a limit) and stay
outside the row's evidence.

## Other deviations and notes

- D2 (shared code): `property_verdicts.COVERAGE_CONTROLS` generalises the wrong-gamma branch of
  `calibration_verdicts` and its accounting clause to a map; `wrong_gamma_control` keeps its
  clause name, so no published accounting moves. `test_evidence_framework.py` pins the map and the
  new clause; `test_method_evidence.py` reads `validation_rule_control` as a coverage control.
- D3: `base.validation_rule` gains the one-class convention (above). Result-neutral for the
  registered RM30 studies (plug-in only); no hash rewritten.
- D4: modules list includes `src/cleverly/interventions/_rule_learners.py` and `learned.py`
  (item 8) and, after the design review (finding 5), `src/cleverly/estimators/tmle.py`, which holds
  `_inner_rule_nuisances` and `_rule_g_bounds`: the three source files the fit runs through. `learned_rule_run.declared_sample_seeds()` includes this study; the smoke-seed count
  test rises by 18,399.
- Seeds (no effect on the run): five 32-bit coincidences with other learned-rule studies, all
  pinned. One shares a sample seed: classification replicate 732 (n = 4,000) and
  learned-rule-compositions' clustered primary replicate 2,444 (n = 2,000) share their first
  2,000 values of W1 and nothing else (W2, A, Y are drawn after all n values of W1). Four are
  cross-role or fold-fold and share no dataset.
- Observation on PR B (not changed here): `learned-rule-split-mean` writes `FIRST_SPLIT_COLUMNS`
  on its primary rows, but `base.harness_artifact` keeps only the harness columns and
  `replicates.parquet` the shared schema, so those primary columns are not published (its
  committed `harness.csv.gz` header confirms). This study publishes its primary value-gain
  columns in `harness.csv.gz` for that reason.
- Pilot runtime: Python 3.13.17, numpy 2.5.4, scipy 1.18.1, pandas 3.1.0, sklearn 1.9.1, not rule L7, so the
  timings are indicative only.

## Design review

Opus review `X11-C-study-design-review.md` (2026-10-31): APPROVE WITH CHANGES. It reproduced the
pilot statistics, the limits, the sizing and the seeds, and judged D1 legitimate on four conditions.
The commit "Fix design review findings on learned-rule-learners" applies the changes below before the
registered run; no study was run.

| finding | severity | disposition |
| --- | --- | --- |
| 1. D1 rationale overstates the pilot; the red-cell route must be fixed now | major | Applied. D1 section, both module docstrings and the README rewritten around the three-size paired table (SE ratios, paired error-variance ratio about 1.05, 1.03 to 1.06, 0.97 to 0.99, cross-fold covariance mechanism of relative order about 1/n); "settled" and "disappears" removed. Declared: `CALIBRATION_N` stays 4,000 whatever the result; a red cell is diagnosed under the red-cell table, a finite-sample diagnosis goes to `reporting` with an owner row, the size never moves again. R stays 7,200 (the pooled pilot would allow 4,400 per arm; per-cell pass at 7,200 is 0.998 and 0.979). The pilot script's docstring is fixed (both losses ran, offsets 10 and 11) |
| 2. The support row and page must carry the size and the learner class | major | Option taken: a diagnostic `small_sample_diagnostic` cell per loss at n = 1,000, 2,000 replicates, no verdict reads it, with its own sample and fold streams. Summary publishes the SE ratio with its interval, the coverage and the bias with their intervals. Failure accounting (no accounting row, own-cell loss only), manifest, README and runtime updated. The `limits` sentences for `_support_rows.py` and the page are registration work, after results |
| 3. Record the plug-in fit's SE on every row | minor | Applied. `plug_in_std_error` is in `VALUE_GAIN_COLUMNS`: primary rows, `harness.csv.gz`, property positives and controls, the diagnostic cells. `claims.py` gains `value_gain_mean_`, `value_gain_sd_` and `value_gain_positive_share_<scenario>` for the primary n = 2,000 gain, read from a harness that carries `plug_in_truth` |
| 4. Say what the fold-locality control shows | minor | Applied in the law and properties docstrings, the README and this record: it resolves a gross locality violation; the subtle hazard rests on W-g3 and W-g4. The `clause-bindings.csv` row for "validation-rule coverage below band" (expected `pair_collapse`) is registration work |
| 5. Module list names two of three source files | nit | Applied: `src/cleverly/estimators/tmle.py` added to `StudyRecord.modules` (the provenance walk test passes) |
| 6. PR B's first-split columns on primary rows | nit | Not changed here, as recommended: the property rows carry them, and fixing it would change PR B's artifact schema. A separate result-neutral cleanup may drop them from PR B's primary rows |

Decisions recorded with the review:

- D1 stays, with its route fixed (finding 1): the calibration size is 4,000 for this study, once.
- The n = 1,000 cell is a diagnostic, not a gate. It is neither a size search nor a second gated
  cell, so no verdict can turn red on it. Replicates 2,000 per loss (about +-0.02 at one SD of the SE
  ratio, +-0.04 at 99%).
- The plug-in SE enters every row now because adding it after the run needs a rerun.

Smoke after the review fixes (same command, into the scratchpad): every cell of both families
wrote, rule agreement 1 on every fitted row of all 10 cells (the two `n1000` cells included), no
solver warning, `harness.csv.gz` carries `plug_in_std_error`, the manifest lists 12 modules with
`tmle.py`.
