# X11 PR G study design: `learned-rule-contrast`

Declared on cleverly-tmle worktree branch `x11-pr-g` in the commit "Declare the
learned-rule-contrast study", on top of ebd08f7 "Fix the X11 PR G implementation review findings
(X11 (c))". No registered run comes before it. Modules:
- `tests/studies/learned_rule_contrast.py`: the record, the primary runner and `SUPPORT_ROWS`;
- `tests/studies/learned_rule_contrast_properties.py`: the property families, verdicts and
  rules;
- `tests/studies/_learned_rule_contrast_law.py`: G's truth helpers, now with the harness, the
  report weights, the curve variances and the controls' SEs. It reads RM30's
  `_learned_rule_law.py` and does not edit it.

The run form is `tests/canonical/learned_rule_run.py`, which now lists this study's seeds in
`declared_sample_seeds()`. Nothing a declared run reads changes, and the ledger row is updated
in `tests/canonical/provenance-revisions.md` (new hash `f7638192...`). The driver is
`tests/canonical/learned_rule_contrast/regenerate.py`, with a README beside it. Unit tests:
- `tests/unit/test_learned_rule_contrast_design.py` covers the bounds, the true contrasts, the
  necessity learner's limit, the declaration, the seeds, and the sizing rules from pinned pilot
  readings;
- `tests/unit/test_learned_rule_contrast_harness.py` covers the fits, the truth (against the
  RM30 harness, stacked `n_v/n` weights, a fold-weight mutation, a rule flip, and Monte Carlo
  curve variances), the controls, the primary rows, and the property path with lost-fit
  accounting.

The seed-union tests of E1, E2, F1 and F2 and `test_learned_rule_study_harness` now include
this study.

Pilot: `reviews/x11/scripts/X11-G-calibration-pilot.py`, throwaway label 20267701. No declared
stream reads it.

Inputs:
- `X11-wave2-plan.md` rev 2.1, sections 4 and 11;
- the wave-2 plan review;
- `X11-G-impl-notes.md` and `X11-G-impl-review.md` (open questions 1, 2, 4, 5, 6);
- `X11-G-corollary3-reading.md`.

## Subject

`TMLE(learned_rule=LearnedRule(), interventions=[Static(1), Static(0)], n_folds=10,
targeting_scheme="pooled", g_bounds="auto")`, with every other setting at the default. The
outcome learner is RM30's interaction logistic regression on `(A, W1, W2)`. The treatment
learner is RM30's logistic regression on `(W1, W2)`, a correct model fitted by maximum
likelihood. Each draw is fitted under both reports on one fold seed:
- fold-evaluated: `cv_evaluation=True`, the primary report;
- stacked: `cv_evaluation=False`, X11 (e).

One fit reports five parameters, tagged as in `_learned_rule_contrast_law.TAGS`:

| tag | estimand | target |
| --- | --- | --- |
| `value` | `ey_learned_rule[learned rule]` | `sum_v omega_v Psi_{d_v}(P0)` |
| `known_1`, `known_0` | `ey_known_regime[always a]` | `E_0 Qbar0(a, W)` |
| `contrast_1`, `contrast_0` | `ate_learned_rule[learned rule vs always a]` | the difference; curve `D_L - D_K` on the same rows |

The fold weight `omega_v` is `1/V` for the fold-evaluated report and `n_v/n` for the stacked
one. The harness checks each against the record's `fold_weights`.

## Cells

| law | n | role | report(s) | why |
| --- | --- | --- | --- | --- |
| `non_exceptional` (RM30, blip `0.1 + W1`) | 2,000 | primary and `interval_calibration` | fold-evaluated (primary), both (calibration) | C4's first branch: both nuisances consistent, so SE calibration is claimed |
| `misspecified_limit` (RM30, blip `0.8 W1 + W1^2 - 0.3`) | 2,000 | `conservative_coverage` | both | Q misspecified, g a correct MLE: coverage at or above the floor, no SE claim (Corollary 3 reading, item 2) |
| `non_exceptional` with `drop_w1_learner` | 2,000 | `targeting_necessity` | fold-evaluated | the plan's bias control, read on `contrast_0` |

The study uses one n. The true contrasts are nonzero and differ from each other on both laws.
On `non_exceptional`, the optimal value is 0.57711 against `Static(1)` 0.53162 and `Static(0)`
0.51218. On `misspecified_limit` the same values are 0.56025, 0.51083 and 0.51218. The design
test checks Q6's nonzero witness at every limit-rule contrast, all above 0.04. The
`non_exceptional` limit rule treats between 50% and 60% of the population, so neither contrast's
curve is degenerate.

Each parameter's SD bound at the limit rule of the declared learner's population projection, in
`sqrt(n)` units, by quadrature, is listed below. `value`'s bound equals RM30's. The quadrature
variances match a 2M-draw Monte Carlo, and the bounds size the noise controls only.

| value | known_1 | known_0 | contrast_1 | contrast_0 |
| --- | --- | --- | --- | --- |
| 0.664438 | 0.698330 | 0.688568 | 0.650857 | 0.708845 |

## Truth

For each replication the harness does the following:
- refit each fold's outcome learner on the fit's training rows with `fit_on_rows`;
- require the fit's rule on every validation row (rule L4), with `rule_rows_checked = n`;
- integrate each fold rule's value by the trapezoid rule on 4,001 points of `W1` for each `W2`,
  with the known `Qbar0`;
- weight fold `v` by the report's `omega_v`.

A known regime's truth is `E Qbar0(a, W)` by the same rule, and a contrast's truth is the
difference. The record declares `truth_varies_by_replicate`, so every statistic reads
`estimate - truth`. `oracle_se = sqrt(sum_v omega_v^2 Var D_v / n_v)` of each curve at the fold
rules is descriptive.

## Families, controls and diagnostics

| family | cells | verdict |
| --- | --- | --- |
| `interval_calibration` | 10 positives (`non_exceptional_<report>_<tag>__declared`), each with `shrunken_se_control` (x 0.80) and `noise_control` (one bound unit) | framework defaults: SE ratio in [0.93, 1.07] and coverage in [0.92, 0.98] (no bias leg; the bias of `non_exceptional` is the primary gate's); the controls must fail. No efficiency-ratio verdict (`calibration_efficiency_ratio=False`) |
| `conservative_coverage` | 10 positives on `misspecified_limit`, each with `shrunken_coverage_control` (SE x 0.60) | positive: bias leg, and the exact 99% coverage interval's lower bound at or above 0.92; its SE ratio is published and read by no verdict. Control: the coverage interval wholly below 0.92 |
| `contrast_covariance` | each contrast of both laws and reports, SE `abs(se_L - se_K)` (correlation one): 8 cells | control: the coverage interval wholly below 0.80 |
| `independent_se_diagnostic` | each contrast, SE `sqrt(se_L^2 + se_K^2)` (independence): 8 cells | role `diagnostic`, no verdict. It is expected to over-cover; the SE ratio and coverage are published |
| `targeting_necessity` | `drop_w1_contrast_0__targeted` / `__untargeted` | `Necessity` with `truth_varies=True`: the positive's bias leg, the control's bias outside 0.25 own SDs, and a displacement of at least 0.5 positive-arm SDs |

`PROPERTY_RULES` lists one rule for each verdict family: `calibration_rule(None)`,
`COVERAGE_RULE`, `COVARIANCE_RULE` and the necessity rules. The design test checks that every
family except the diagnostic has a rule. It also checks that the thresholds the rules read are
the ones the verdict functions read.

## Pilot (label 20267701, n = 2,000, 4,000 draws per cell)

The pilot had no fit errors, and rule L4 held on every row. The law cells raised no solver
warnings; the necessity cell raised 4. The review's second pilot (label 99127741) raised 3 on
`non_exceptional` in 4,000 draws and none on `misspecified_limit`. They are counted in
`solver_warnings`, and no rule reads them. The table reads the fold-evaluated report. The stacked
report differs from it by at most 0.0003 in SE ratio and 0.0005 in coverage, and its point
differs by about 3e-16.

| cell | value | known_1 | known_0 | contrast_1 | contrast_0 |
| --- | --- | --- | --- | --- | --- |
| `non_exceptional` SE ratio | 0.9942 | 1.0052 | 1.0101 | 1.0014 | 1.0078 |
| `non_exceptional` std. bias | -0.009 | -0.023 | -0.029 | +0.015 | +0.019 |
| `non_exceptional` coverage | 0.9457 | 0.9533 | 0.9543 | 0.9435 | 0.9497 |
| shrunken x 0.80 (ratio / coverage) | 0.795 / 0.880 | 0.804 / 0.886 | 0.808 / 0.893 | 0.801 / 0.880 | 0.806 / 0.885 |
| noise (ratio / coverage) | 0.713 / 0.834 | 0.708 / 0.840 | 0.716 / 0.842 | 0.706 / 0.835 | 0.713 / 0.830 |
| `misspecified_limit` SE ratio | 0.9947 | 1.0115 | 0.9773 | 0.9770 | 1.0106 |
| `misspecified_limit` std. bias | +0.026 | +0.026 | +0.001 | -0.001 | +0.025 |
| `misspecified_limit` coverage | 0.9495 | 0.9547 | 0.9423 | 0.9477 | 0.9533 |
| `misspecified_limit` x 0.60 coverage | 0.763 | 0.767 | 0.751 | 0.745 | 0.763 |
| correlation-one coverage (ne / ml) | | | | 0.084 / 0.085 | 0.053 / 0.052 |
| independent SE (ratio / coverage, ne) | | | | 1.49 / 0.996 | 1.36 / 0.992 |

Necessity (`drop_w1`, `contrast_0`): the targeted arm read SE ratio 0.959, coverage 0.930 and
standardized bias +0.011. The untargeted arm read +1.45 in its own SDs, and the displacement was
1.21 positive-arm SDs. `contrast_1` with this learner is exactly 0 in 62% of draws, because the
fold rules settle on `Static(1)`. That confirms the reason for reading `contrast_0`.

Per draw, 4 jobs: a law draw takes 0.38 to 0.39 core-s (both reports and the refit harness) and
a necessity draw 0.29.

## Sizing

All counts are multiples of 400, with a floor of 1,000 draws for a gated cell (plan section
11). The pilot reads 4,000 draws per cell.

- **Primary: 1,200.** The five fold-evaluated bias legs have a product predictive pass
  probability of 0.856 at 400, 0.999 at 800 and 0.99999 at 1,200, by F2's bias-leg rule. The
  floor binds. The primary coverage floor (0.90) and SE sanity band ([0.8, 1.2]) are far from
  every pilot reading.
- **Calibration: 5,600.** This is the arm-pooled rule (`replicates_from_pilot`) on the five
  fold-evaluated SE ratios: mean 1.0037, family-wise 0.951. 5,200 misses. The per-arm rule on
  the same five also gives 5,600 (0.954). Each positive's coverage band passes at 5,600 with
  predictive probability above 0.99. The stacked positives are not separate arms (D4).
- **Coverage: 3,200.** The predictive probability that all 10 cells of the five
  fold-evaluated labels pass is 0.964 at 3,200 and 0.943 at 2,800. Each cell's terms are the
  positive's bias leg, the positive's floor (exact lower bound at or above 0.92), and the
  control's ceiling (exact upper bound below 0.92). `known_0`'s coverage of 0.942 binds.
- **Necessity: 1,200.** The positive's bias leg passes with probability 0.977 at 400, so the
  floor binds. The control's bias and the displacement sit more than 20 combined SEs past their
  thresholds.
- **Correlation-one: no count of its own.** The ceiling was set after the pilot (D6). Each cell
  fails it with predictive probability above 0.9999 at its law's count.

The design test computes all of these from the pinned readings
(`test_learned_rule_contrast_design`). The totals are 1,200 primary, 5,600 calibration, 3,200
coverage and 1,200 necessity: 11,200 sample seeds.

Both rules are single-pilot predictive rules, as in F1 and F2. The robustness reading below
replaces the declaration's, which counted the pilot error twice: it moved each arm one pilot SE
and then averaged the predictive pass probability over the pilot error again. The design
review's probe prompted the change (`X11-G-study-design-review.md`, finding 1).

A stress test, not a probability: each count's pass probability conditional on true values one
pilot SE adverse at every arm at once.

| family, count | at the pilot | all arms one pilot SE adverse (conditional) |
| --- | --- | --- |
| calibration, 5,600 | 0.999 | 0.967 |
| coverage, 3,200 | 0.991 | 0.926 |

The review ran a second pilot: the pilot script unchanged but for the throwaway label 99127741,
4,000 draws each of `non_exceptional` and `misspecified_limit`, no fit errors, rule L4 on every
row. Fold-evaluated report, `law.TAGS` order:

| reading | pilot | probe | pooled 8,000 |
| --- | --- | --- | --- |
| `non_exceptional` SE ratio | 0.9942, 1.0052, 1.0101, 1.0014, 1.0078 | 0.9980, 1.0101, 1.0050, 1.0082, 0.9951 | 0.9961, 1.0077, 1.0072, 1.0049, 1.0013 |
| `misspecified_limit` coverage | 0.9495, 0.9547, 0.9423, 0.9477, 0.9533 | 0.9490, 0.9500, 0.9475, 0.9475, 0.9428 | 0.9492, 0.9524, 0.9449, 0.9476, 0.9480 |
| `misspecified_limit` std. bias | +0.026, +0.026, +0.001, -0.001, +0.025 | +0.008, +0.003, -0.019, +0.005, +0.027 | +0.017, +0.014, -0.009, +0.002, +0.026 |
| `misspecified_limit` SE ratio | 0.9947, 1.0115, 0.9773, 0.9770, 1.0106 | 0.9991, 1.0030, 0.9987, 0.9995, 0.9844 | 0.9969, 1.0072, 0.9878, 0.9882, 0.9973 |

The declared rules, unchanged:

| input | primary at 1,200 | calibration rule (R, family-wise) | P(calibration) at 5,600 | coverage rule R | P(coverage) at 3,200 |
| --- | --- | --- | --- | --- | --- |
| pilot alone | 0.99999 | 5,600, 0.951 | 0.951 | 3,200 | 0.964 (0.960 on unrounded readings) |
| probe alone | 0.99999 | 5,600, 0.953 | 0.953 | 3,200 | 0.965 |
| pooled 8,000 | 1.00000 | 4,400, 0.964 | 0.990 | 2,400 | 0.995 |

The probe reproduces both declared counts on its own. Pooled, the declared counts pass with
0.990 (calibration) and 0.995 (coverage). The binding coverage cell moved from `known_0` (0.942)
to `contrast_0` (0.943), and `known_0` read 0.9475, so the low cell is Monte Carlo noise. No
count moved. The design test pins the probe and pooled readings (`REVIEW_PROBE`) and checks that
the declared rules on them give at most the declared counts.

## Seeds

The record seeds are 20263091 and 20263092, which no other study uses. Every rule-L3 suffix is
`()`. The named streams are distinct from those of every registered study.
`learned_rule_run.declared_sample_seeds()` equals this study's seeds plus every other X11
study's, and the smoke record draws none of them.

The 11,200 own sample seeds are distinct. One equals another X11 study's seed, against an
expected 0.93 by chance (11,200 x 356,553 / 2^32). Coverage `misspecified_limit` replicate
1,088 equals E1's `interval_calibration/weighted` replicate 6,514 at n = 1,000. Both laws draw
`W1` first, so the two draws share the first 1,000 values of `W1` and nothing else. The design
test pins this with that check, and E1's design test records it. It is one replicate of 3,200
or 8,800, and no verdict reads the two studies jointly.

## Runtime and run

The expected cost, in core-s:

| draws | core-s |
| --- | --- |
| primary, 1,200 x 0.24 (fold-evaluated only) | 290 |
| calibration, 5,600 x 0.38 | 2,130 |
| coverage, 3,200 x 0.39 | 1,250 |
| necessity, 1,200 x 0.29 | 350 |
| total | about 4,000 |

That is under 20 minutes on 4 cores, plus the summaries and bootstraps. Allow an hour.

```bash
python -u -m tests.canonical.learned_rule_contrast.regenerate --jobs 4 --output <empty scratch directory>
```

The run must use rule L7's runtime (Python 3.13.7, numpy 2.4.6, scipy 1.18.0, pandas 3.0.5,
scikit-learn 1.9.0, joblib 1.5.3), with every thread variable set to 1. The pilot ran outside
L7, on Python 3.13.17, numpy 2.5.4, scipy 1.18.1, pandas 3.1.0, scikit-learn 1.9.1 and joblib
1.6.0, with the thread variables at 1. That affects only the timing, since the pilot only set
counts.

The smoke run (`--replicates 4 --jobs 2 --allow-failures --property-harness-check 3`) wrote 7
artefacts and a manifest in 23 s wall. Its harness check produced 204 property rows, with rule
agreement on every row and no solver warnings.

## Support rows (declared before the run)

These are `SUPPORT_ROWS` in `learned_rule_contrast.py`. Impl review open question 2 asks for two
P11 rows, `fold_evaluated` and `stacked`, each with the qualifier `known_regimes`. A row labels
every estimate of a fit, so each covers `ey_learned_rule`, `ey_known_regime` and
`ate_learned_rule`.

- **fold_evaluated.** The row is added if and only if all of these pass: the primary performance
  tests of the five parameters; every `interval_calibration`, `conservative_coverage` and
  `contrast_covariance` verdict of the `fold_evaluated` labels, positives and controls; and the
  `targeting_necessity` verdicts.
- **stacked.** The row is added if and only if the same verdicts pass with the `stacked` labels,
  and the primary and necessity verdicts pass too. At ten equal folds without weights the
  stacked point is the fold-evaluated point, so those verdicts read the stacked point. Only the
  variance rules differ.

The red route: a red primary bias leg, a red positive cell, or a control that does not fail is
diagnosed first. With no defect found, the cell is published red under `reporting` with an
owner row, and that report's row is not added.

## What registration must state

The design review (`X11-G-study-design-review.md`, "Limits text registration must carry",
findings 5, 6, 9 and 10) settles the limits text and the chores.

**Limits text** (both rows unless named):

- **What was measured.** n = 2,000 on two RM30 laws, ten equal folds, pooled targeting, the
  interaction logistic outcome model and a correct logistic treatment model fitted by maximum
  likelihood, `Static(1)` and `Static(0)` beside the plug-in rule, binary outcome and
  treatment, iid rows, no weights.
- **`misspecified_limit` (`conservative_coverage`).** The cells claim coverage of each parameter
  at or above 0.92 when the outcome model cannot represent the treated arm, not SE calibration.
  Do not call these intervals conservative. The reported curves omit the treatment model's
  projection term. Corollary 2 (eq. 11) makes that variance conservative for an MLE of `g` in a
  correctly specified model, and the paper extends this to the cross-validated TMLE only "by
  analogy" (`X11-G-corollary3-reading.md`). The contrasts' version is the research session's
  own derivation, not a statement in the paper. On this law the omitted term is negligible
  (predicted SE ratio at most 1.0005, D8), so the study does not test conservativeness or the
  analogy.
- **Quote the realized SE ratios.** Quote each positive's realized SE ratio beside its coverage,
  from the run, not the pilot.
- **`known_0` is not misspecified-outcome evidence.** The `known_0` cells read an outcome arm
  the model represents correctly (D8).
- **Unmeasured `g` routes.** A known `g` (`treatment_probabilities=`, which keys
  `known_mechanism` and so is not covered by either row) and a super-learner `g` are not
  measured. The misspecified-outcome coverage was measured only with a correct parametric `g`
  fitted by maximum likelihood.
- **Compositions the key covers but the study did not measure.** Fold counts other than 10;
  `reference=` set to the learned rule (sign-flipped contrasts); known dynamic `Rule` regimes;
  more than two known regimes. Each rests on the unit witnesses (W-c1, W-c2) and the linearity
  argument, as `T38.split_mean` does for its repeat count. Strata, weights, clusters, rule
  learners, other n and other learners are not measured either.
- **The stacked report's scope.** Its point equals the fold-evaluated point at equal folds
  without weights. For a covered fit the fold sizes differ by a few rows, and only the variance
  rule differs.
- **The necessity pair's scope.** It reads `contrast_0` only. Against `Static(1)` the `drop_w1`
  learner's limit rule is `Static(1)`, so that contrast is degenerate (D3; quote the share of
  exact zeros).
- **Pointwise intervals.** The simultaneous band of a contrast fit refuses. No comparator
  exists: no maintained package fits a CV-TMLE of a learned rule beside known regimes.
- **Solver warnings.** Quote the run's realized `solver_warnings` count, not "none" (the probe
  saw 3 in 4,000 `non_exceptional` draws).

**Registration chores** (review finding 9). `TestDeclaredRules::
test_every_verdict_writer_is_read_by_a_property_module` fails until registration, with exactly
one extra writer, `tests.studies.learned_rule_contrast_properties`. The declared run reads no
registry, so nothing is needed before the run. Registration must:

- add `STUDY` to `registered()`;
- add the study to `property_differential`'s parametrization;
- add `clause-bindings.csv` rows for the `COVERAGE_RULE` and `COVARIANCE_RULE` clauses (bias,
  floor, below-floor, correlation-one ceiling), the calibration clauses and the three necessity
  clauses;
- add `descriptions.py` entries for the families `conservative_coverage`,
  `contrast_covariance` and `independent_se_diagnostic`, and for their cells;
- add the two `point_row`s with `qualifiers=["known_regimes"]`, and update the
  `_support_rows.py` comment that says no P11 row declares `known_regimes`.

## Deviations and choices

- **D1 (primary law).** The plan lists both laws for the study. The primary gate's SE sanity
  band is an SE gate, which the Corollary 3 reading does not license for `misspecified_limit`.
  That law is therefore read in the property phase only (`conservative_coverage`), and the
  primary reads `non_exceptional`. This was decided from the reading, before the pilot.
- **D2 (the `conservative_coverage` family).** This new family carries item 2 of the Corollary
  3 reading: the bias leg and the floor at 0.92, with no upper coverage bound and no SE gate.
  The floor is the calibration band's lower end, not nominal 0.95. A lower bound at or above
  0.95 would fail a correctly calibrated interval almost always, since the bound sits below
  the point, and the
  framework reads "at nominal" as the band. This was decided before the pilot (open question 1).
- **D3 (necessity on `contrast_0`).** The design test checks by quadrature that the `drop_w1`
  learner's limit rule is `Static(1)`, with limit blips 0.0371 and 0.0485. So `contrast_1`'s
  target and curve vanish on every settled fold, and its necessity cell would be degenerate (the
  pilot found 62% exact zeros). The untargeted `contrast_0` converges to the confounded
  difference of cell means, 0.0234 above the truth (1.6 SEs). Its nonzero witness is pinned.
  This follows from the exact law; the pilot confirmed it.
- **D4 (stacked arms are not separate arms).** At ten equal folds the stacked report's point
  equals the fold-evaluated one, and its pilot SE ratios differ by at most 3e-4. Pooling the ten
  arms as exchangeable would count each pilot draw twice. Doing so gives 5,200, with an
  understated pilot error. The rules read the five distinct arms; the stacked cells still carry
  verdicts. This was a condition of the pilot data (perfectly correlated arms), not a pass or
  fail.
- **D5 (coverage control shrink 0.60, before the pilot).** The claim admits any over-coverage,
  so the control must fail at every SE ratio the claim admits. At a true ratio of 1.30, 0.6 x
  1.30 x 1.96 gives coverage about 0.87, below the floor by more than the 99% half-width at the
  count. The design test checks that condition. The framework's 0.80 would cover about 0.96 at
  a ratio of 1.30 and pass the floor, which is why it was not used.
- **D6 (correlation-one ceiling 0.80, after the pilot, before any declared draw).** The plan
  requires a must-fail threshold recorded from the pilot (impl review open question 4). A
  must-fail control passes when its coverage interval lies below the ceiling, so a lower
  ceiling is harder to pass. The natural pre-pilot ceiling is the claim's own floor 0.92, the
  rule the coverage family's control uses. 0.80 lies below that floor, so it demands more than
  the pre-pilot rule would, and choosing it after the pilot cannot have made a verdict easier.
  Its value is the framework's must-fail convention (`FEW_CLUSTER_IID_CONTROL_CEILING` and
  `CLUSTER_ROBUST_CONTROL_SE_CEILING`). The pilot range, 0.05 to 0.09 on the eight cells with
  every 99% upper bound below 0.10, is the check that the control has power at either
  ceiling.
- **D7 (floor binds two counts).** Primary and necessity would size at 800 and 400 without the
  plan's floor of 1,000.
- **D8 (a finding of the law: on `misspecified_limit` the analogy predicts no
  over-coverage).** This is not a choice. Two facts follow from the law before any draw.
  First, Corollary 2's omitted projection is negligible. At the declared learner's population
  limit (which treats about half the rows) and the true `g0`, the projection of each curve onto
  the treatment model's tangent space `T_g = span{(A - g0)(1, W1, W2)}` gives predicted
  asymptotic SE ratios `sqrt(Var D / Var(D - Pi(D | T_g)))` of 1.00015, 1.00009, 1.00000,
  1.00046 and 1.00015 (value, known_1, known_0, contrast_1, contrast_0; quadrature on the RM30 grid,
  pinned in `test_corollary_2s_projection_is_negligible_on_the_misspecified_law`, with a
  mutated outcome limit as the nonzero witness). The review's 1M/2M-draw Monte Carlo agrees
  within 1e-4. The pilot's ratios of 0.977 on `known_0` and `contrast_1` were noise: the probe
  reads 0.9987 and 0.9995 there, and its low cell is `contrast_0` at 0.9844, about 1.4 pilot
  SEs below 1. Second, `known_0` reads a correctly specified arm. RM30's two laws share
  `Qbar0(0, W)`, which the interaction logistic model represents except through its shared
  `W1 W2` coefficient (limit 0.021). The arm-0 limit is within 0.005 of `Qbar0(0, .)` on the
  whole grid, while the arm-1 limit misses `Qbar0(1, .)` by more than 0.1
  (`test_the_untreated_arms_limit_is_correctly_specified`). So the `misspecified_limit_*_known_0`
  cells are in effect both-consistent cells. Gating coverage on this law is sound: the gate is
  the empirical claim that the exact 99% lower bound of coverage is at or above 0.92 at
  n = 2,000, which does not depend on the interval being conservative. The cells measure
  coverage when the outcome model's treated arm is misspecified. They do not test
  conservativeness or the analogy, which this law cannot tell from exact calibration. No law,
  learner or size moved because of it.

No law, learner, size or threshold was chosen from the pass or fail of a declared cell.

## Open questions

1. **Robustness of the counts.** The counts follow F1 and F2's single-pilot predictive rules.
   Should the design review ask for a second pilot, or a larger count on the coverage family,
   whose binding cell (`known_0`, 0.942) sits closest to its floor? *Answered by the review:
   its second pilot reproduces both counts, and the declaration's robustness reading (0.74 and
   0.84) double-counted the pilot error (Review fixes, finding 1).*
2. **No known-`g` cell.** The Corollary 3 reading allows a known-`g` cell to gate fully
   (coverage and SE calibration) on `misspecified_limit`. None is declared, so the route the
   reading calls exact is not measured. Should the study add one? *Answered: no (review
   finding 5); the limits name it as unmeasured.*
3. **No super-learner `g` cell.** Such a cell could only report, and none is declared.
   *Answered: no cell (review finding 5).*
4. **Stacked report coverage.** The stacked report is measured only where its point equals the
   fold-evaluated one: equal folds, no weights. The row may need a narrower condition, or a
   further cell, before it covers unequal folds or weighted fits. *Answered: no cell; the key
   excludes weights, and fold sizes differ by a few rows (review finding 6).*
5. **Registration chores.** These are the family descriptions for the evidence page, the
   clause bindings of `COVERAGE_RULE` and `COVARIANCE_RULE` in the evidence table, and the
   `known_regimes` qualifier text. *Listed in full under "What registration must state".*

## Review fixes

Applied after the pre-run design review (`X11-G-study-design-review.md`, verdict RUN AFTER
FIXES), in cleverly-tmle commit c67bb0b on branch `x11-pr-g`. No count, threshold, law, learner, cell or seed changed.

| finding | fix |
| --- | --- |
| 1, robustness reading | The robustness paragraph under Sizing now carries the conditional one-pilot-SE stress test (0.967 calibration at 5,600, 0.926 coverage at 3,200) and the review's second pilot, which reproduces 5,600 and 3,200 alone; pooled, 4,400 and 2,400, with the declared counts passing at 0.990 and 0.995. Verified from the probe rows. Pinned as `REVIEW_PROBE` in `test_learned_rule_contrast_design.py`, with `test_the_review_probe_gives_at_most_the_declared_counts`. Open question 1 is closed: no further pilot and no resize |
| 2, D8 | D8 rewritten as a finding of the law. Two design tests pin it by quadrature: the predicted SE ratios (1.00000 to 1.00046) with a correct-model control and a mutated-outcome nonzero witness, and the arm-0 limit within 0.005 of `Qbar0(0, .)` with the arm-1 limit as the deliberate-mutation control. `_learned_rule_split_mean_law.population_model` is extracted from `population_rule` (result-neutral) so the tests reuse its fit. The study docstring, `CONFIGURATION["laws"]["misspecified_limit"]` and the README now say the cells measure coverage under a misspecified treated arm, not conservativeness |
| 3, D6 | D6 and the `CORRELATION_ONE_CEILING` comment state the condition: 0.80 lies below the claim's own floor 0.92 (the pre-pilot rule), so it is stricter; its value is the framework's must-fail convention; the pilot range checks the control's power |
| 5, 6 (open questions 2 to 4) | No cells. The limits text above names the unmeasured routes and compositions |
| 7, calibration bias leg | The family table no longer gives `interval_calibration` a bias leg; the bias of `non_exceptional` is the primary gate's |
| 9, registration chores | Listed under "What registration must state" |
| 10, solver warnings | The pilot section records the probe's 3 warnings; registration quotes the realized count |
| 11, runtime and runner | Unchanged: run on an L7 venv from the pushed commit, as the review describes |
