# X11 PR F2 study design: `learned-rule-in-sample`

Declared on cleverly-tmle worktree branch `x11-pr-f2` in the commit "Declare the
learned-rule-in-sample study", on top of d07a392 "Fix the F2 review findings on the in-sample
learned rule (X11 (a))". This is before any registered run. Modules:
- `tests/studies/learned_rule_in_sample.py` (record, primary runner, `SUPPORT_OPTIONS`);
- `tests/studies/learned_rule_in_sample_properties.py` (property families, verdicts, rules);
- `tests/studies/_learned_rule_in_sample_law.py`, which reads RM30's `_learned_rule_law.py`
  without editing it.

The run form is `tests/canonical/learned_rule_run.py`, which now lists this study's seeds in
`declared_sample_seeds()`; nothing a declared run reads changes (ledger row updated in
`tests/canonical/provenance-revisions.md`). The driver is
`tests/canonical/learned_rule_in_sample/regenerate.py`, with a README beside it. Unit tests:
- `tests/unit/test_learned_rule_in_sample_design.py`: bounds, limit rules and blips, the
  declaration, the seeds and the sizing rules, from pinned pilot readings;
- `tests/unit/test_learned_rule_in_sample_harness.py`: learners and their family marks, the fit
  and its support key, the stored variance, the untargeted estimate, the truth and rule L4,
  the fold-average target, and the property path with lost-fit accounting.

Pilot: `reviews/x11/scripts/X11-F2-calibration-pilot.py` (D1), throwaway label 20267601. No
declared stream reads it.

Inputs:
- `X11-wave2-plan.md` rev 2.1 section 3 ("Study");
- the wave-2 plan review (finding 4, Q4, R1, R2);
- `X11-F2-impl-review.md`, open question 2 (which learner-family options the row declares).

## Subject

`TMLE(learned_rule=LearnedRule(), cross_fit=False, cv_evaluation=False, g_bounds="auto")`:
- outcome learner `InteractionLogistic`, RM30's interaction logistic regression (pairwise
  products of `(A, W1, W2)`, `C = 1e6`) wrapped in a class marked
  `cleverly_learner_family = "parametric"`, because a bare `Pipeline` reads adaptive;
- treatment learner: RM30's logistic regression on `(W1, W2)`.

The fit learns one plug-in rule `d_n` on every row and targets `Psi_{d_n}(P0)` (JCI Sec 6,
Thm 5; C3a, C4a, C5a). Every fit's support key is checked by the harness: `splitting
("in_sample",)`, `outcome_learner_family` and `treatment_learner_family` both `parametric`, one
pseudo-fold with weight 1.

## Cells

| scenario | law | n | stored variance (stated before the run) |
| --- | --- | --- | --- |
| `non_exceptional` | RM30, blip `0.1 + W1` | 2,000 | `{n(n-1)}^-1 sum (phi_i - phibar)^2`, `phibar = 0` to tolerance; factor `n/(n-1) = 1.0005` over the plan's mean squared curve `n^-2 sum phi_i^2` |
| `misspecified_limit` | RM30, blip `0.8 W1 + W1^2 - 0.3` | 2,000 | the same |

One n for the whole study. Efficiency bounds at each law's limit rule: 0.664438 and 0.666347,
equal to the compositions `fold_targeted` and split-mean bounds of the same laws and learner
(recomputed in the design test). The misspecified limit rule's value is 0.554749 against the
optimal 0.560251.

## Truth

Per replication, refit the outcome learner on every row with the package's `fit_on_rows`,
require the fit's rule on every row (rule L4, `rule_rows_checked = n`), and integrate the rule's
value by the trapezoid rule on 4,001 points of `W1` for each `W2` with the known `Qbar0`. The
record declares `truth_varies_by_replicate`, so every statistic reads `estimate - truth`.
`oracle_se = sqrt(Var_P0 D*(d_n, Qbar0, g0)/n)` at that rule is descriptive. The influence-curve
centring of the stored variance matches the harness's oracle (both centred).

## Families, controls and diagnostics

- `interval_calibration`, 7,200 draws per law. Positive `<law>__declared`; derived controls
  `shrunken_se_control` (SE x 0.80) and `noise_control` (one efficiency-bound unit of noise).
  `non_exceptional__interpolating_control`: `DecisionTreeClassifier(min_samples_leaf=1,
  random_state=0)` with `predict_proba` clipped to [0.01, 0.99], unmarked, fitted in sample on
  the same draw and read against its own rule's value. Its expected failing side is `below`,
  added to `SE_CONTROL_SIDES` (the shared calibration rule reads it).
- `targeting_necessity`, 1,200 draws on `non_exceptional`: `WithoutW1MainLogistic` (logistic on
  `(A, W2, A W1, A W2)`, marked parametric). Positive: the fit; control: its initial plug-in at
  the fit's rule. Declared through `Necessity` (`targeting_displacement >= 0.5` positive-arm
  SDs) and read by `necessity_verdicts` and `necessity_rules` (D2).
- `weak_limit_necessity`, 1,200 draws, role `diagnostic`, no verdict and no rule: the same pair
  with RM30's `drop_w1_learner` (the plan's bias-control learner), published with
  `weak_limit_displacement` (D2).
- `target_distinction`, role `diagnostic`, no verdict and no rule: every calibration fit of
  each law (`non_exceptional__fold_average`, `misspecified_limit__fold_average`) read against
  `(1/10) sum_v Psi_{d_v}(P0)`, with `d_v` the declared learner's rule on the training rows of
  `make_folds(n, 10, random_state=<fold seed>)`. Rows carry `full_sample_truth` and
  `grid_disagreement`; the summary publishes `mean_truth_gap`, `truth_gap_sd_ratio` and
  `mean_grid_disagreement` (D4; the `misspecified_limit` cell is review fix 7).
- The `weak_limit_necessity` summary also publishes `weak_limit_flip_share` (the share of
  draws whose truth is not the limit rule's value 0.531616, `WEAK_LIMIT_RULE_VALUE`),
  `weak_limit_settled_bias` and `weak_limit_flipped_bias` (the targeted arm's mean error on
  each subset over its error SD on every draw) (review fix 4).

`PROPERTY_RULES = (calibration_rule(efficiency_band=None), *necessity_rules(TARGETING_NECESSITY))`.
The two diagnostic families write `passed = True` with the published role `diagnostic`, the
convention of the earlier X11 diagnostics, and no rule reads them.

## Pilot (label 20267601, n = 2,000, 4,000 draws per cell)

0 fit errors, 0 solver warnings, rule L4 on every row, in every pass. The declared learner
raised no `InSampleLearnerWarning`; the tree raised one on all 4,000 fits and nothing else.

| cell | SE ratio | coverage | std. bias | notes |
| --- | --- | --- | --- | --- |
| `non_exceptional__declared` | 1.0093 | 0.9495 | +0.123 | oracle SE / SD 1.010 |
| `misspecified_limit__declared` | 1.0206 | 0.9510 | +0.190 | oracle SE / SD 1.020 |
| `non_exceptional__interpolating_control` | 0.387 | 0.000 | +7.85 | |
| shrunken x 0.80 (ne / ml) | 0.8075 / 0.8165 | 0.881 / 0.884 | | |
| noise (ne / ml) | 0.714 / 0.714 | 0.8325 / 0.829 | | |
| `WithoutW1MainLogistic` targeted | 1.0137 | 0.9523 | +0.1185 | untargeted 2.40 own SDs; displacement 1.88 |
| `DropW1Logistic` targeted | 1.0555 | 0.9513 | +0.305 | untargeted 1.37 own SDs; displacement 1.03 |
| declared, `misspecified_limit`, untargeted | | | | 0.29 own SDs; displacement 0.09 |

Every control sits more than 0.05 below the SE-ratio floor 0.93 and below the coverage floor.

Target distinction: truth gap `Psi_{d_n} - fold average` mean 1.5e-4, SD 1.0e-4, which is
0.007 error SDs; mean grid disagreement 0.0188. Read against the fold-average target, the
declared fit's coverage is 0.949 and SE ratio 1.012.

## Sizing

- Calibration: `per_arm_replicates((1.0093, 1.0206), 4000)` = 7,200, family-wise 0.956, per
  cell (0.994, 0.962); 6,800 misses. Screen half-width 0.041; both ratios inside.
- Primary: 14,400 per law (D3, D6). The bias leg (99% interval of the mean error inside
  0.25 SD) has predictive pass probability `P(R) = Phi((0.25 - z/sqrt(R) - b)/s) - Phi((-0.25 +
  z/sqrt(R) - b)/s)`, `z = 2.576`, `s = sqrt(1/R + 1/m)`, with `m` the draws the reading `b`
  rests on. `non_exceptional`: `b = 0.1231`, `m = 4,000` (the pilot). `misspecified_limit`:
  `b = 0.2052`, `m = 8,000` (the pilot and the design reviewer's probe pooled, D6). The product
  is 0.9529 at 14,400 and 0.9498 at 14,000. The first declaration read `b = (0.1231, 0.1898)`,
  `m = 4,000`, and set 8,400 (0.9526); at the pooled reading 8,400 gives 0.857.
- Necessity: 1,200, `P(1200)` = 0.959 at `b = 0.1185` (800 gives 0.852). The control's bias
  (2.40 own SDs) and displacement (1.88 against the 0.5 floor) are more than 20 combined SEs past
  their thresholds. The weak-limit diagnostic draws as many.

All counts are multiples of 400. Totals: 28,800 primary, 14,400 calibration, 2,400 necessity:
45,600 sample seeds.

## Seeds

Record seeds 20263081 and 20263082, unused elsewhere. Every rule-L3 suffix is `()` at 14,400
primary draws as at 8,400. The named streams are distinct from every registered study's.
`learned_rule_run.declared_sample_seeds()` equals this study's seeds plus every other X11
study's, and the smoke record draws none of them.

The 45,600 own sample seeds hold 45,599 distinct values. The one pair appeared with D6: primary
`misspecified_limit` replicate 13,424 = calibration `non_exceptional__declared` replicate 834.
Rule L3 judges a seed against the seeds of the same law, and these draw different laws. The
sampler is the same at the same n, so the pair shares `W1`, `W2` and `A` on all 2,000 rows, not
`Y`. It is pinned with that check (`OWN_SHARED`), as E2 pins its own pair. Each is one draw of
14,400 or 7,200, and no verdict reads the two cells jointly.

Two sample seeds equal another X11 study's, against an expected 3.3 by chance (45,600 x 310,956
/ 2^32), the same two as at 8,400:
- primary `misspecified_limit` replicate 6,476 = split-mean `interval_calibration/
  non_exceptional__declared` replicate 593: the same sampler at n = 2,000, so the same `W1`,
  `W2` and `A` on every row, not `Y` (another blip);
- calibration `misspecified_limit__declared` replicate 156 = E2
  `weak_margin_diagnostic/binary_weak` replicate 3,312: the first 1,000 values of `W1`.

Both are pinned with their variable-sharing checks, and the E2 design test records the second.
One replicate of thousands per cell; no verdict reads two studies jointly.

## Runtime and run

Per draw on the pilot machine: 0.03 core-s for a declared fit, 0.026 for the tree, 0.095 for the
fold-average target; the design reviewer read 0.12 core-s for a `misspecified_limit` fit with
its fold average. Primary 28,800 x 0.03 (864), `non_exceptional` calibration 7,200 x 0.15
(1,080), `misspecified_limit` calibration 7,200 x 0.12 (864), necessity 2 x 1,200 x 0.03 (72):
about 2,900 core-s, 12 to 15 minutes on 4 cores, plus the summaries and bootstraps. Allow an
hour.

```bash
python -u -m tests.canonical.learned_rule_in_sample.regenerate --jobs 4 --output <empty scratch directory>
```

The run must be on rule L7's runtime (Python 3.13.7, numpy 2.4.6, scipy 1.18.0, pandas 3.0.5,
scikit-learn 1.9.0, joblib 1.5.3) with every thread variable set to 1. The pilot ran outside L7
(Python 3.13.17, numpy 2.5.4, scipy 1.18.1, pandas 3.1.0, scikit-learn 1.9.1, joblib 1.6.0) with
the thread variables at 1; that affects only the timing, since the pilot only set counts.

Smoke (`--replicates 4 --jobs 2 --allow-failures --property-harness-check 3`): 7 artefacts and a
manifest in 10.6 s; 36 property rows over 12 cells, rule agreement on every row, 0 solver
warnings. After the review fixes: 7 artefacts and a manifest in 20.7 s wall; 39 property rows
over 13 cells (`misspecified_limit__fold_average` added), rule agreement on every row, 0 solver
warnings.

## Support row (declared before the run)

If and only if these verdicts pass as declared, the registering change adds a P11 row with
`splitting` `in_sample` and exactly `outcome_learner_family = "parametric"`,
`treatment_learner_family = "parametric"` (`SUPPORT_OPTIONS`):
- the primary performance tests of both laws (bias leg, coverage floor, SE sanity);
- every `interval_calibration` verdict;
- the `targeting_necessity` verdicts.

The same condition is written in the `SUPPORT_OPTIONS` comment and the README. No cell fits a
rule learner or passes `treatment_probabilities=`, so the row declares no `rule_learner_family`
and no `known` treatment family (impl review open question 2).

The red route, declared before the run: a red primary bias leg or a red positive calibration
cell is diagnosed as finite-sample in-sample optimism, with no defect, unless the investigation
finds a defect. The cell is published red under `reporting` with an owner row, and no P11 row
is added. Under `gated` a red primary gate still publishes the run (`declared_run.py` copies the
artifacts and then stops). No repeat run and no added replications follow a red verdict.

## What registration must state

- The in-sample estimate is optimistic: +0.12 (`non_exceptional`, pilot) and +0.21
  (`misspecified_limit`, pilot and probe pooled) error SDs at n = 2,000. Quote the realized
  standardized bias of each positive. A passed bias leg means "within 0.25 SD at n = 2,000",
  not "unbiased".
- The bias was measured at n = 2,000 only. Theory makes it vanish beside the SE as n grows once
  the rule settles (C3a); smaller samples lean further, and the weak-limit case shows a
  constant that grows as the limit margin shrinks. The row's key carries no n, so its limits
  must say this (review note 8). Do not write "of order `1/sqrt(n)`" as a measured rate.
- The calibration verdicts cannot tell the full-sample target from the fold average at this
  size: quote both `target_distinction` cells (pilot `non_exceptional` truth-gap SD 0.007 error
  SDs; reviewer's `misspecified_limit` probe 0.013). W-a2 (the cross-fitted-rule mutation) and
  W-a4 (known `g` enters `H`) stay unit witnesses: no calibration verdict can see either.
- The necessity learner replaced the plan's before the run because the plan's rule does not
  settle at this n (C3a, D2). Quote `weak_limit_flip_share`, `weak_limit_settled_bias` and
  `weak_limit_flipped_bias` and the pair's coverage, and carry the review's "Limits text" item 3
  (the row covers fixed-form models whose limit benefit is near zero, and no check in the
  package detects them).
- Adaptive in-sample outcome learners are outside the row (the tree control).
- Intervals are pointwise; weights, clusters, strata, rule learners and known treatment
  probabilities under `cross_fit=False` are not measured. The limits list also names
  continuous outcomes and more than two arms as unmeasured.
- The user guide states C3a and C4a in plain words, with the measured values, in the paragraph
  the review's finding 4 drafts.
- Registration chores the declaration cannot do (review note 9):
  - `tests/canonical/clause-bindings.csv`: rows for `learned-rule-in-sample` with each
    calibration clause, including the new `interpolating se ratio below band` (`se_high` binds
    the other below-band controls), and the three necessity clauses (`bias`, `pair_collapse`,
    `control_concentrated`, as in `learned-rule-compositions`). Add the study to the
    property-differential parametrization in `test_method_evidence.py`.
  - `descriptions.py`: the scenarios, the families `target_distinction` and
    `weak_limit_necessity`, the cells `non_exceptional__interpolating_control`,
    `<law>__fold_average` and `non_exceptional_drop_w1__*`, and the summary columns
    (`mean_truth_gap`, `truth_gap_sd_ratio`, `mean_grid_disagreement`,
    `weak_limit_displacement`, `weak_limit_flip_share`, `weak_limit_settled_bias`,
    `weak_limit_flipped_bias`); quote the weak-limit columns through `claims.py`.
  - The row keeps `point_row`'s defaults (binary outcome, binary treatment, iid, no weights).
  - Keep `passed = True` on the diagnostic families (review note 6).

## Deviations and law choices made from pilots

- **D1 (pilot path).** The task named `scripts/X11-F2-calibration-pilot.py`; the F1 pilot lives
  in `reviews/x11/scripts/`, so this one does too.
- **D2 (necessity learner replaced before the run).** The plan's bias control is the
  untargeted plug-in with `drop_w1_learner()`. The reason for the replacement is condition C3a
  at this n. The cell must sit where Theorem 5 predicts a first-order unbiased targeted
  estimate, which needs the learned rule to settle on its limit rule, and the `drop_w1` rule
  does not settle at n = 2,000. The learner is saturated in `(A, W2)`, so its blip at each `W2`
  is a difference of two cell means. Its limit blip is 0.0371 and 0.0485, with SE 0.0314 and
  0.0317 at n = 2,000 (z 1.18 and 1.53). By quadrature on the exact law the rule flips with
  probability 0.119 at `W2 = 0` and 0.063 at `W2 = 1`, about 17.5% of samples
  (`test_the_weak_limit_rule_flips_in_one_sample_in_six`; pilot shares 446 and 254 of 4,000).
  Its in-sample targeted arm's +0.30 SD is the winner's curse of an unsettled rule (pilot: +0.16
  on settled draws, +1.0 on flipped ones), not a targeting failure. Cross-fitted, the same
  learner on the same law reads -0.009 SD (`learned_rule_cvtmle/properties.csv`,
  `targeting_necessity/non_exceptional__targeted`, 2,655 draws). The plan carried RM30's "C3
  holds" from a cross-fitted design, where a flipping rule does not bias the fold target, to an
  in-sample one, where it does. A bias leg that would pass with probability under 0.2 is a
  consequence of the flips, not the reason
  (`test_a_learner_whose_rule_flips_would_miss_its_bias_leg`).

  How the choice was made, from the declaration session's transcript:
  - The trigger was the first pilot pass (06:09), which read the `drop_w1` targeted arm at
    +0.30 SD. The session's stated reason at the time was that the arm "would fail its own bias
    check". It did not compute the exact-law flip probability; the design review did.
  - The declared learner on `misspecified_limit` was checked next as a control and rejected
    because its *control* would not fail (untargeted displacement 0.09), not because a positive
    arm passed.
  - `WithoutW1MainLogistic` was chosen on its exact-law limit blip, before its pilot. At
    06:12:31 the session computed the population projection's blip of both learners on
    `non_exceptional`: `drop_w1` constant at 0.037 and 0.049; the candidate from -0.311 to
    +0.348, a rule treating 54% of each `W2` level, value 0.577096 against the optimal
    0.577115. Only then was it piloted (06:13 to 06:14, cell index 3 of the label, fresh seeds).
  - It was the only replacement piloted, and it was adopted on that one pilot. Its targeted
    bias (+0.1185) equals the declared cell's generic optimism (+0.123), so it was not picked
    for an unusually small bias.

  Its limit blip crosses zero once at an interior `W1` (-0.086 and -0.080) with slope about
  0.37 (`test_the_necessity_learners_rule_moves_continuously`), so sampling error moves its
  boundary a little and flips no whole level. Its control arm misses the control-arm `W1`
  slope, so the untargeted plug-in is biased (2.40 SDs). `drop_w1` stays as the
  `weak_limit_necessity` diagnostic with no verdict. No declared draw was read.
- **D3 (primary R sized for the bias leg).** The per-arm SE rule alone would give 7,200 primary
  draws. The primary gate also reads the bias leg, and at the pilot's optimism bias it would pass
  with probability 0.54 for `misspecified_limit` at RM30's 2,000. The predictive bias-leg rule
  above set 8,400 on the pilot reading, and sets 14,400 on the pooled reading (D6). The bias
  was not chosen; R was sized to resolve it.
- **D4 (target_distinction added).** Not in the plan. It measures the distance between the
  in-sample and fold-average targets, which W-a3 shows on one draw only; no verdict.
- **D6 (primary R re-sized on the pooled bias reading, before the run).** Prompted by the design
  reviewer's probe (`X11-F2-study-design-review.md`, finding 1). The `misspecified_limit` bias
  leg is the study's binding gate, and its input reading moved between two pre-run pilots of the
  same fit, law and n. The pilot read +0.1898 on 4,000 draws, and the reviewer's throwaway probe
  +0.2206 on 4,000 more (labels 99117731 and 99117732, which no declared stream reads); the two
  agree within 1.4 combined SEs. The declared rule (D3), unchanged, applied to the 8,000 draws
  pooled (+0.2052, `m = 8,000`) gives 14,400 per law (0.9529; 14,000 gives 0.9498). The
  review's table put the count at 14,800, but the rule's smallest passing multiple of 400 is
  14,400 (`test_the_primary_count_is_the_bias_leg_rule`). `PRIMARY_REPLICATES` is shared by
  both laws. No margin, law, learner or cell moves; the rule is the one already declared, and
  the change reads only throwaway draws. The calibration count stays 7,200: the probe's SE
  ratio, 1.0155, sits below the pilot's 1.0206, so the count errs toward more draws. The new
  count changes the primary seeds. Every rule-L3 suffix stays `()`, the two cross-study
  coincidences are the same two, and one within-study pair appears (Seeds).
- **D5 (SE x 0.8).** The plan writes "SE x 0.8 (`noise_control`)". It is declared as the
  framework's pair: `shrunken_se_control` (SE x 0.80) and `noise_control` (one bound unit of
  noise), both derived by `calibration_controls`.
- The tree control uses the SE-below rule, as the plan's "its curve understates the variance"
  states; it did not crash (0 errors in 4,000).
- Shared framework edit: `SE_CONTROL_SIDES` gains `interpolating_control: below`
  (`tests/studies/evidence/property_verdicts.py`), with its framework and method-evidence unit
  entries.
- Cross-study seed tests edited: the E1, E2 and F1 design tests and the learned-rule harness
  test add this study's seeds (the F1 edit is two import lines and one tuple in its seed
  union; no F1 study file was touched).

## Open questions

The design review answered both. The diagnostic families keep `passed = True` (note 6). The
weak-limit pair stays a diagnostic that publishes its mechanism, and registration carries the
limits sentence on it (finding 4).

## Review fixes

Each finding of `X11-F2-study-design-review.md` (verdict RUN AFTER FIXES), fixed before the run
in the commit "Fix the F2 study design review findings (X11 PR F2 (a))".

| finding | handling |
| --- | --- |
| 1, blocking: primary count on one bias reading | Option (a), D6. The declared rule on the pooled 8,000 draws gives 14,400 per law; the review's 14,800 overshoots it (14,000 gives 0.9498, 14,400 gives 0.9529). `PRIMARY_REPLICATES = 14_400`. The design test pins `PROBE_BIAS`, `POOLED_BIAS`, `POOLED_DRAWS`, both probabilities, and 0.857 for 8,400 at the pooled reading. Re-pinned: the primary seeds (total 45,600), the rule-L3 suffixes (all `()`), the new within-study pair `OWN_SHARED`, the two cross-study coincidences (unchanged, with their shared-column checks), `TestTheSeedRules` (+45,597), E2's `SHARED_SEEDS` (unchanged) and `declared_sample_seeds()` (it reads `PRIMARY_REPLICATES`) |
| 2: one support-row condition, and the red route | One condition in this record, the `SUPPORT_OPTIONS` comment and the README: the primary performance tests of both laws, every `interval_calibration` verdict, and the `targeting_necessity` verdicts. The red route is declared under "Support row" |
| 3: D2's reason as the condition | D2 now states C3a, the flip probabilities and the cross-fitted RM30 reading. New design tests: `test_the_weak_limit_rule_flips_in_one_sample_in_six` (quadrature, abs 2e-3, with a 40,000-row mutation) and `test_the_necessity_learners_rule_moves_continuously` (interior crossing and slope, with the `drop_w1` mutation). The bias-leg test is renamed `test_a_learner_whose_rule_flips_would_miss_its_bias_leg` and states a consequence. From the transcript, D2 says that `WithoutW1MainLogistic` was chosen on its exact-law limit blip before its pilot, that no other replacement was piloted, and that the reason the session gave at the time was the bias reading |
| 4: the weak-limit mechanism | `report_weak_limit` publishes `weak_limit_flip_share`, `weak_limit_settled_bias` and `weak_limit_flipped_bias` (in `extra_columns`). A flip is read from the truth against `WEAK_LIMIT_RULE_VALUE`, which a design test recomputes and separates from the other three rule values by at least 7e-3. A harness test populates both subsets. `descriptions.py`, `claims.py`, the limits sentence and the user-guide paragraph are registration items ("What registration must state") |
| 5: the law module docstring | Four learners: `WithoutW1MainLogistic` is the necessity learner and `DropW1Logistic` the weak-limit diagnostic, with finding 3's reason. RM30's `drop_w1_learner` docstring is untouched |
| 6: `passed = True` on diagnostics | Kept, as ruled |
| 7: `target_distinction` on one law | Extended: `misspecified_limit__fold_average` reads every `misspecified_limit` calibration draw against its fold average (about 700 more core-s). A lost `misspecified_limit` calibration draw now costs four cells |
| 8: the rate claim | "What registration must state" says the bias was measured at n = 2,000 only, and the README matches |
| 9: registration chores | Listed in "What registration must state"; not done now |
| 10: runtime and run | Runtime re-estimated at about 2,900 core-s. The README names `--fresh`. Push the branch before a declared run, because the run form refuses without an upstream |
