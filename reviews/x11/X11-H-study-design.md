# X11 PR H study design: `learned-rule-arms`

Declared on the cleverly-tmle worktree `/home/user/x11-pr-h`, branch `x11-pr-h`, in commit f602294
"Declare the learned-rule-arms study (X11 PR H)". Its parent is b8e82f5, "Fix the X11 PR H (d)
implementation review findings". The branch sits on PR G's declaration 3d5edfa; G's fix commit
c67bb0b is not on it. No registered run comes before the declaration, and none was made.

Modules:
- `tests/studies/_learned_rule_arms_law.py`: the law, the learners, the harness truth (fold
  refit, rule L4 against the realized and the stored fold rules, quadrature) and the
  population limits. It reads RM30's `_learned_rule_law.py` and does not edit it.
- `tests/studies/learned_rule_arms.py`: the record, the margin gate (`LIMITS`, `gated`), the
  primary runner and `SUPPORT_ROWS`.
- `tests/studies/learned_rule_arms_properties.py`: the property families, verdicts and
  `PROPERTY_RULES`.
- `tests/canonical/learned_rule_arms/regenerate.py` and its README.

`tests/canonical/learned_rule_run.py` now lists this study's seeds in `declared_sample_seeds()`.
That edit is result-neutral; the ledger row in `tests/canonical/provenance-revisions.md` carries
the new hash `1fed6cd5...`.

Unit tests:
- `tests/unit/test_learned_rule_arms_design.py` covers the law, each cell's population limit
  by quadrature, the `n = 10^6` cross-check, the efficiency bound, Corollary 2's predicted SE
  ratio, the necessity learner's limit, the declaration, the seeds, and the sizing rules from
  pinned pilot readings.
- `tests/unit/test_learned_rule_arms_harness.py` covers the law's draw, the learners, the
  fits, the truth (with a rule-flip and a fold-rule mutation), the controls, the primary rows
  and the property path with lost-fit accounting.

The seed-union tests of E1, E2, F1, F2 and G and `test_learned_rule_study_harness` now include
this study.

Pilot: `reviews/x11/scripts/X11-H-calibration-pilot.py`, throwaway label 20268801, drawn with
`SeedSequence([20268801, cell, i])`. No declared stream reads it (see Open questions on the
label's coincidence with another study's record seed).

Inputs: `X11-wave2-plan.md` rev 2.1, `X11-H-impl-notes.md`, `X11-H-impl-review.md` (the eight
study-design answers), and the F2 and G lessons.

## Subject

`TMLE(learned_rule=LearnedRule(), n_folds=10, cv_evaluation=True, targeting_scheme="pooled",
g_bounds="auto")` on a treatment with three arms coded 0, 1, 2. Each fold's rule is the
plug-in argmax of its outcome model over the arms, a tie going to the lowest code. The fit
reports `ey_learned_rule[learned rule]`, whose target is the data-adaptive fold average
`(1/V) sum_v Psi_{d_v}(P0)`. `truth_varies_by_replicate=True`.

Learners:
- outcome: `ArmLogistic(terms)`, an unpenalized logistic regression (`C=inf`, `tol=1e-10`) on
  fixed products of the outcome design `(A1, A2, W1, W2)`. It carries
  `cleverly_learner_family = "parametric"`.
- treatment: `LogisticRegression(C=np.inf, max_iter=5000)` on `(W1, W2)`, the multinomial
  maximum-likelihood fit of a correct model, which `learner_family` reads as parametric.

| terms | products | role |
| --- | --- | --- |
| `declared` | A1, A2, W1, W2, A1W1, A1W2, A2W1, A2W2, A2W1^2 | correct outcome model |
| `missing_quadratic` | `declared` without A2W1^2 | misspecified in arm 2's regression only (arms 0 and 1 exact at the limit); limit rule differs from the optimal one |
| `drop_w1` | A1, A2, W2, A1W2, A2W2 | necessity learner: cell means `E[Y | A, W2]` |

## Law (`three_arms`)

- `W1 ~ U(-1, 1)`, `W2 ~ Bernoulli(0.5)`.
- `g0` multinomial logit with scores `0`, `0.7 W1 + 0.2 W2`, `-0.4 W1 + 0.2 W2`. The smallest
  arm probability is 0.166.
- `logit Qbar0(a, W) = 0.2 + 0.5 W1 - 0.3 W2 + b_a(W)`, with `b_0 = 0`, `b_1 = -1 + 6 W1` and
  `b_2 = -1.75 - 6 W1 - W2 - 4 (W1^2 - 1/3)`.
- One size, n = 2,000; ten folds.

Population limits, by Newton on each learner's population score equations (the outcome
indicators weighted by `g0`) and trapezoid quadrature on 4,001 points of `W1` per level of `W2`:

| cell | arm shares | P(gap < 0.01) | differs from optimal rule | value |
| --- | --- | --- | --- | --- |
| optimal (`declared` limit) | 0.175, 0.417, 0.408 | 0.0159 | 0 | 0.732720 |
| `missing_quadratic` limit | 0.246, 0.417, 0.338 | 0.0183 | 0.0705 | 0.727895 |
| `drop_w1` limit | 0, 1, 0 (arm 1 everywhere) | 0 (gaps 0.0245 at `W2 = 0`, 0.0720 at `W2 = 1`) | n/a | 0.42718 |

- Efficiency bound of the optimal rule's value: SD 0.670220 (one unit of the noise control).
- `missing_quadratic` limit coefficients (intercept, A1, A2, W1, W2, A1W1, A1W2, A2W1, A2W2):
  (0.2, -1, -0.663332, 0.5, -0.3, 6, 0, -3.524057, -0.958982). A fit on 10^6 rows (throwaway
  seed 99,001) agrees within 0.052 on every coefficient, 0.001 on the shares, and gives a
  disagreement of 0.0714. The design test pins this cross-check (tolerances 0.06 and 0.002).
- The misspecification is confined to arm 2. Every term interacts fully with the arm, so the
  population score equations decouple by arm, and arms 0 and 1 are correctly specified
  submodels whose limits are exact: the arm-0 coefficients are (0.2, 0.5, -0.3) and arm 1 adds
  (-1, 6, 0), which is `Qbar0` on both. Only `Qbar(2, .)` is wrong, and the 7.05% disagreement
  is where that wrong curve moves the argmax.
- Corollary 2's predicted SE ratio, from the multinomial `g` tangent space: 1.000445 on
  `missing_quadratic`, exactly 1 on `declared`. A witness limit off by `0.15 W1` on every arm
  predicts more than 1.005.
- `drop_w1` cell means: `W2 = 0` (0.544780, 0.569279, 0.516446), `W2 = 1` (0.471167, 0.543176,
  0.319569). The limit rule's plug-in sits 0.12905 above its value, 9.39 SEs at n = 2,000.
  Every other rule it can learn is biased by 1.78 SEs or more, except arm 0 everywhere
  (-0.21), which no limit is near.
- `drop_w1` limit margins: arm 1 leads arm 0 by 0.0245 at `W2 = 0` and by 0.0720 at `W2 = 1`,
  and leads arm 2 by 0.053 and 0.224. The limit is constant in `W1`, so P(gap < 0.01) = 0 at the
  limit, and the gate refuses the cell on its shares (0, 1, 0) only.

### How the law was chosen

Only quadrature, before any pilot draw, against conditions declared first: min `g0` at least
0.15; the correct cell's shares at least 0.15 and P(gap < 0.01) at most 0.02; the misspecified
limit's shares at least 0.12, P(gap < 0.01) at most 0.02 and disagreement at least 0.05; the
`drop_w1` limit plug-in bias at least 3 SEs. The review's example law (curvature 0.8, slopes
±4, `g` slopes ±0.6 with `W2` ±0.2) failed: min `g` 0.122, P(gap < 0.01) 0.021, disagreement
0.018, and the `drop_w1` rule (0, 0) had no bias. A grid search over `g` slopes, blip
intercepts, slopes, curvature and `W2` terms then picked the declared law. No pilot reading
moved the law, a learner or a size of a declared cell.

## Margin gate

A law cell gates only if, at its learner's population limit, every arm's share is at least 0.10
(`MIN_ARM_SHARE`) and P(top-two gap < 0.01) is at most 0.02 (`MAX_NEAR_TIE`). `gated(terms)`
reads `LIMITS`, which the design test recomputes. Both law cells gate. The `drop_w1` limit loses
two arms and the gate refuses it; it is the necessity control, not a law cell.

## Cells

| family | cell | role | draws |
| --- | --- | --- | --- |
| primary | `three_arms`, `declared` | bias leg, coverage floor, SE sanity | 1,200 |
| `interval_calibration` | `three_arms__declared` | positive | 3,200 |
| | `three_arms__shrunken_se_control` | SE times 0.80 | (same draws) |
| | `three_arms__noise_control` | noise of one bound unit | (same draws) |
| `conservative_coverage` | `missing_quadratic__declared` | positive: bias leg, CP 99% lower bound ≥ 0.92 | 1,200 |
| | `missing_quadratic__shrunken_coverage_control` | SE times 0.60; CP upper bound < 0.92 | (same draws) |
| `targeting_necessity` | `drop_w1__targeted`, `drop_w1__untargeted` | Necessity, displacement 0.5 positive-arm SDs | 1,200 |
| `rule_margin_diagnostic` | `three_arms__rule_margin`, `missing_quadratic__rule_margin` | diagnostic, no verdict | (law-cell draws) |

The coverage family's rule is G's `conservative_coverage`, copied. The diagnostic reports, per
law cell: the mean share of rows whose fitted rule differs from the cell's limit rule, the mean
share whose own fold's top-two gap is below 0.01, the mean smallest arm share, and the share of
draws in which an arm gets no row.

## Truth

Per replication, `harness(result, learner)`:
1. checks `arm_design` against the package's `counterfactual_design`;
2. refits each fold's outcome learner on that fold's training rows, takes the argmax at the
   three arms, and requires the fit's realized rule on every validation row and the stored
   `fold_rules` column on every row (rule L4). Any mismatch raises `HarnessMismatch`;
3. integrates `Qbar0(d_v(W), W)` by quadrature for each fold rule, weight `1/V`.

`oracle_se` is descriptive.

## Pilot (label 20268801, n = 2,000, 4,000 draws per cell, 4 jobs)

No failed fit, no solver warning, rule L4 held on every row and stored fold rule.

| cell | s/fit | SE ratio | std bias | coverage | ×0.8 control | ×0.6 control | noise control | untargeted bias (own SD) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `declared` | 0.302 | 0.9986 | -0.0108 | 0.9500 | 0.7989 / 0.8818 | 0.5992 / 0.7580 | 0.7092 / 0.8260 | +0.220 |
| `missing_quadratic` | 0.261 | 0.9953 | -0.0062 | 0.9515 | 0.7962 / 0.8782 | 0.5972 / 0.7508 | 0.7158 / 0.8347 | +0.169 |
| `drop_w1` | 0.224 | 0.9371 | -0.0714 | 0.9347 | | | | +4.179 |

Controls are shown as SE ratio / coverage. For `drop_w1`, the displacement is 6.053
targeted-arm SDs. Its fitted rules vary across draws: the limit rule (1, 1) in 1,702 of 4,000.
Its oracle-to-SD ratio is 0.746, because the truth moves with the rule.

Margin diagnostic readings:

| cell | mean disagreement with limit rule | mean near-tie share | mean min arm share (min) | draws losing an arm |
| --- | --- | --- | --- | --- |
| `declared` | 0.0361 | 0.0165 | 0.177 (0.0925) | 0 |
| `missing_quadratic` | 0.0385 | 0.0183 | 0.246 (0.129) | 0 |
| `drop_w1` | 0.180 | 0.123 | 0.007 | 0.9245 |

## Sizing

Each count is the smallest multiple of 400, at least the floor of 1,000, whose predictive pass
probability under the declared rules (pilot error and run error) reaches 0.95. Each rule is a
function in `test_learned_rule_arms_design.py`.

| family | rule | count | pass | next count down |
| --- | --- | --- | --- | --- |
| primary | bias leg (F2 rule) | 1,200 (floor) | 0.99999 | 400: 0.976 |
| `interval_calibration` | `per_arm_replicates` on one positive | 3,200 | 0.952 | 2,800: 0.924 |
| `conservative_coverage` | bias leg × floor_pass × control ceiling_pass | 1,200 | 0.953 | 800: 0.809 |
| `targeting_necessity` | positive bias leg | 1,200 (floor) | 0.9992 | 800: 0.988 |

- The calibration controls fail at 3,200: the ×0.8 and noise SE ratios sit more than 0.05
  below the 0.93 floor, and each coverage clears the 0.92 ceiling with probability over 0.999.
- The coverage control (0.751) fails at 1,200 with probability over 0.9999.
- The necessity control's bias (4.18) and the displacement (6.05) sit over 100 SEs past their
  thresholds. Necessity power is 1.0.

### Robustness, and the review's second pilot

The stress test was already conditional and counts pilot error once: it reads the true value as
known at one pilot SE adverse and adds only run error (the bias leg keeps its predictive pilot
error, which is immaterial at 0.9999). On the declarer's pilot alone the calibration positive
(SE ratio 0.9986 - σ_P, σ_P = 0.01195) passes with 0.952 at 3,200, and the coverage cells
(coverage 0.9481) with 0.907 at 1,200. At 1,200 the floor needs an observed coverage of at least
0.940, so the predictive 0.953 sat at the target.

The design review's probe prompted a second pilot: the pilot script unchanged except for the
throwaway label 99137761 (no registered record or resampling seed, no declared sample seed) and
the cell loop (`missing_quadratic` and `declared`). It drew 4,000 draws of each at n = 2,000 on
4 jobs: no fit error, no solver warning, rule L4 on every row and stored fold rule, 0.303 and
0.267 s per fit.

| reading | pilot (20268801) | probe (99137761) | pooled 8,000 |
| --- | --- | --- | --- |
| `missing_quadratic` coverage | 0.9515 | 0.9535 | 0.9525 |
| `missing_quadratic` std. bias | -0.0062 | +0.0066 | +0.0002 |
| `missing_quadratic` SE ratio | 0.9953 | 1.0208 | 1.0081 |
| coverage control (x0.6) coverage | 0.7508 | 0.7668 | 0.7588 |
| `declared` SE ratio | 0.9986 | 0.9991 | 0.9988 |
| `declared` coverage | 0.9500 | 0.9535 | 0.9518 |
| `declared` std. bias | -0.0108 | +0.0378 | +0.0135 |
| x0.8 / noise SE ratio | 0.7989 / 0.7092 | 0.7993 / 0.7118 | |
| margin: mean disagreement, near tie, min share (`declared`) | 0.0361, 0.0165, 0.177 | 0.0367, 0.0165, 0.177 | |
| margin: same (`missing_quadratic`) | 0.0385, 0.0183, 0.246 | 0.0379, 0.0182, 0.246 | |
| draws losing an arm (both law cells) | 0 | 0 | |

The declared rules, unchanged, on each input:

| input | coverage rule: R, P | P(coverage) at 1,200 | calibration rule: R, P | P(calibration) at 3,200 | P(primary) at 1,200 |
| --- | --- | --- | --- | --- | --- |
| pilot alone | 1,200, 0.953 | 0.953 | 3,200, 0.952 | 0.952 | 0.99999 |
| probe alone | 1,200, 0.979 | 0.979 | 3,200, 0.952 | 0.952 | 0.99999 |
| pooled 8,000 | 1,200, 0.976 | 0.976 | 2,800, 0.954 | 0.975 | 1.00000 |

The stress test on the pooled reading puts the coverage one pooled SE adverse, at 0.950, and
gives 0.953 at 1,200. The earlier 0.948 sits 2.4 pooled SEs below the pooled reading. The two
`missing_quadratic` SE ratios differ by 1.5 combined SEs, which is noise, and their pooled 1.008
agrees with the predicted 1.0004. No count is resized: the probe reproduces every declared count
on its own, and the pooled reading's 2,800 for calibration errs the other way (the declared
3,200 errs toward more draws, and lowering it would move the seeds). `REVIEW_PROBE` and
`test_the_review_probe_gives_at_most_the_declared_counts` in `test_learned_rule_arms_design`
pin these readings and counts.

## Seeds

- Record seeds: `SEED = 20268111`, `RESAMPLING_SEED = 20268112`. The first choice, 20263101,
  was `canonical_vector_mtp`'s record seed. `test_the_record_seeds_are_unused` caught it, and it
  was replaced before any draw from the record. That choice was seed hygiene, not result-driven.
- Named streams are distinct from every registered study's and every X11 study's.
- 6,800 sample seeds (1,200 primary + 3,200 + 1,200 + 1,200 property), all distinct, none equal
  to another X11 or RM30 seed. Rule L3 adds no suffix. The smoke record draws no declared seed.

## Runtime and run

About 6,800 fits at 0.22 to 0.30 core-seconds, truth included: about 2,000 core-seconds, or
roughly ten minutes at four jobs. Run on rule L7's environment with one thread per numerical
library:

```bash
python -u -m tests.canonical.learned_rule_arms.regenerate --jobs 4 --output <empty scratch directory>
```

Smoke (passed at declaration):

```bash
python -u -m tests.canonical.learned_rule_arms.regenerate --replicates 4 --jobs 2 --allow-failures --output <scratch> --property-harness-check 3
```

## Support rows (declared before the run)

`SUPPORT_ROWS = {"fold_evaluated": {"splitting": ("fold_evaluated",), "treatment": ("arms3",)}}`.
The support key is experimental today ("Nearest row: T24, differing on treatment").

Registration adds one P11 row if and only if these pass as declared:
- the primary bias leg, coverage floor and SE sanity;
- every `interval_calibration` verdict;
- both `conservative_coverage` verdicts;
- the `targeting_necessity` verdicts.

A red cell is diagnosed first. With no defect found, it is published red under `reporting` and
the row is not added.

These stay experimental: `arms4` and above, weights, clusters, strata, fold targeting, repeats,
the stacked report and contrasts on three arms.

## What registration must state

- `missing_quadratic` claims coverage at or above the floor, not SE calibration. Corollary 2's
  projection is negligible on this law (predicted 1.0004), so the cell measures coverage when
  one arm's outcome regression is misspecified (arm 2's quadratic; arms 0 and 1 are exact at the
  limit), not conservativeness. Quote the realized SE ratio.
- `drop_w1` is the targeting-necessity pair and reads bias only. Its fold rules have not settled
  at n = 2,000 (C3a is not reached; the limit margin is 0.0245 at `W2 = 0`). Quote the targeted
  arm's SE ratio and coverage (pilot 0.937 and 0.935) as a weak-margin reading. Do not present
  them as calibration evidence, and do not describe the cell as valid inference under a
  misspecified outcome model.
- The claim holds for a correct multinomial `g` fitted by maximum likelihood. Known `g` and a
  super-learner `g` are not measured.
- One law, one size, ten folds, no weights. Quote the margin diagnostic.
- No comparator exists.

Registration chores (design review note 6; none is needed before the run):
- register `STUDY` and add it to `property_differential`'s parametrization;
- register `learned_rule_arms_properties`, so that
  `TestDeclaredRules::test_every_verdict_writer_is_read_by_a_property_module` passes (Open
  question 2);
- add `rule_margin_diagnostic` to the no-verdict family list in
  `tests/unit/test_method_evidence.py`, beside `weak_margin_diagnostic`;
- add `clause-bindings.csv` rows for `COVERAGE_RULE`'s three clauses, the calibration clauses
  and the necessity clauses;
- add `descriptions.py` entries for `rule_margin_diagnostic` and the cells, and a `document.py`
  rendering of the diagnostic's four summary columns;
- keep the two copies of `coverage_verdicts` and `COVERAGE_RULE` identical with G's
  registration (H's `coverage_verdicts` docstring now says the claim is one-sided rather than
  "admits a conservative interval"; carry the same wording to G's copy), or move them into
  `tests/studies/evidence/` in a later result-neutral change;
- add the P11 row with `treatment=["arms3"]`, and quote the realized solver-warning count (0 in
  both pilots);
- write `docs/technical-reference/method-evidence/learned-rule-arms.md` at anchor
  `learned-treatment-rules-over-three-arms`;
- H sits on G's declaration 3d5edfa, not G's fix commit c67bb0b. After merging G, re-run the
  X11 seed tests.

Optional diagnostic (design review note 8, recorded only, not added): a fifth
`rule_margin_diagnostic` column, the disagreement of the fitted rules with the optimal rule,
would show `missing_quadratic`'s 7% separation from the correct cell directly. The quadrature
already pins the 0.0705, and the column could be added before the run only, so it is not.

## Deviations and choices

- `C=np.inf` instead of the review's literal `penalty=None`, which raises a FutureWarning in
  scikit-learn 1.9. The two are the same unpenalized fit.
- Calibration sizing uses `per_arm_replicates`, because `replicates_from_pilot` needs at least
  two arms and this family has one positive.
- The diagnostic family is named `rule_margin_diagnostic`, distinct from E2's
  `weak_margin_diagnostic`.
- `conservative_coverage` and its rule are copied from G, as are the `bias_pass`,
  `floor_pass` and `ceiling_pass` predictive rules. H adds a `pilot=None` option for the
  conditional stress test.
- Pilot-driven choices (all disclosed):
  - every count above;
  - `PILOT_*` constants pinned in the design test.
  No law, learner, size, threshold or control factor was chosen from a pilot reading. The ×0.8,
  ×0.6 and noise factors and the 0.5 displacement were declared before the pilot.
- Law conditions: the search required the misspecified limit's smallest share to be at least
  0.12, stricter than the gate's 0.10. The declared cell's 0.246 clears both.

## Open questions

1. Settled by the review's second pilot (see "Robustness, and the review's second pilot"):
   pooled over 8,000 draws, the declared rule gives 1,200 (0.976), and the stress test at one
   pooled SE adverse gives 0.953. Neither count is resized.
2. `TestDeclaredRules::test_every_verdict_writer_is_read_by_a_property_module` in
   `test_method_evidence` fails until registration, as for G: unregistered property modules
   write `passed`.
3. The pilot label 20268801 equals `canonical_stratified_incremental_msm`'s record seed. The
   pilot draws from `SeedSequence([label, cell, i])`, a different derivation from the record
   streams, so no declared sample is affected. Future pilots should pick an unused label.
4. Ruled by the design review: the `drop_w1` cell is not degenerate, and the necessity verdict
   is sound. Its limit has no near tie, but its fold rule has not settled at n = 2,000. A
   training fold has about 300 rows per arm at each `W2`, so arm 1's cell mean minus arm 0's
   has SD 0.041 at `W2 = 0`: the limit gap sits at z = 0.6, and a fold learns arm 0 there with
   probability about 0.27. In the pilot every fold learned the limit rule (1, 1) in only 1,702
   of 4,000 draws, the near-tie share was 0.123, and 92% of draws left an arm with no row. Each
   fold's target is the value of its own learned rule, so a flip does not bias the targeted
   value (pilot bias -0.07 SD). The untargeted plug-in's limit bias is 9.39 SEs at the limit
   rule and at least 1.78 SEs for every rule that uses arm 1; the one unbiased rule, arm 0
   everywhere, needs arm 0 to lead at `W2 = 1` (z about -1.7, probability near 0.01). The cell
   tests that the fluctuation removes the confounded plug-in's bias through `W1`, not the
   multi-arm argmax at its limit, which the two law cells carry. The targeted arm's SE ratio of
   0.937 and coverage of 0.935 are the cost of the unsettled rule (C3a not reached), not a
   defect; no verdict reads them.

## Review fixes

The pre-run design review (`X11-H-study-design-review.md`, verdict RUN AFTER FIXES) asked for
three record and text fixes before the run. No count, threshold, law, learner, cell or seed
changed.

1. Second pilot. "Robustness, and the review's second pilot" replaces the robustness paragraph
   and Open question 1 with the two-pilot tables. The README's sizing sentence quotes the
   pooled reading. `test_learned_rule_arms_design` pins `REVIEW_PROBE` (probe and pooled
   readings, checked against the probe's rows) and tests that the declared rules on them accept
   at most the declared counts, with the pooled stress test at 0.953.
2. `drop_w1` disclosure. The limit table gives its gaps (0.0245, 0.0720; P(gap < 0.01) = 0) and
   says the gate refuses it on shares only. Open question 4 carries the review's ruling. "What
   registration must state" and the README quote the targeted arm's SE ratio and coverage as a
   weak-margin reading. The hashed `NECESSITY_FAMILY` comment in `learned_rule_arms.py` says the
   fold rules have not settled at n = 2,000, the family reads bias only, and the cross-fitted
   target follows each fold's rule.
3. `missing_quadratic` text. The properties module docstring's `conservative_coverage` entry
   now carries the 1.0004 caveat, and `coverage_verdicts` says the claim is one-sided instead
   of "admits a conservative interval". The record, the study docstring and the README's
   registration limits say the outcome model is misspecified in arm 2's regression only, with
   arms 0 and 1 exact at the limit.

From the notes:
- Note 4: `test_learned_rule_arms_harness` checks that the declared treatment learner fits
  under warnings-as-errors, and that its coefficients equal `penalty=None`'s. The second check
  skips where `penalty=None` warns, which it does under the local scikit-learn 1.9.1 (the 1.8
  deprecation `FutureWarning`), so it only runs on a library without the deprecation.
- Notes 6 and 8: listed under "What registration must state".
- Notes 5 and 7 need no change. `learned_rule_run.py` is unchanged, so its ledger row stands.
