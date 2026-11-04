# X11 PR F1 study design: `learned-rule-stacked`

Declared on cleverly-tmle worktree branch `x11-pr-f1` in the commit "Declare the
learned-rule-stacked study", on top of "Fix review findings on the stacked learned-rule report".
This is before any registered run. Modules:
- `tests/studies/learned_rule_stacked.py`;
- `tests/studies/learned_rule_stacked_properties.py`;
- `tests/studies/_learned_rule_stacked_law.py`, which reads RM30's `_learned_rule_law.py` and
  the compositions `_learned_rule_compositions_law.py` without editing either.

The run form is `tests/canonical/learned_rule_run.py`. It now lists this study's seeds in
`declared_sample_seeds()`. Its harness check also reads a `rows` column when one is present,
because a clustered draw publishes the nominal n.

The driver is `tests/canonical/learned_rule_stacked/regenerate.py`, with a README beside it.
Unit tests:
- `tests/unit/test_learned_rule_stacked_design.py` checks the constants, the ratio-bias oracle,
  the seeds and the sizing;
- `tests/unit/test_learned_rule_stacked_harness.py` checks the laws, the harness, the stored
  variance rules, the variance terms and the property path.

The study is not registered, because registration needs results. Pilot:
`scripts/X11-F1-calibration-pilot.py`, throwaway label 20267501. Oracle label: 20267502,
equal-size control 20267503. No declared stream reads any of these labels.

Inputs:
- `X11-wave2-plan.md` rev 2.1 section 2 ("Study");
- the plan review, finding 3;
- `X11-F1-impl-review.md` Q3: state the stored variance per cell, and the anti-conservative
  claim.

## Subject

`TMLE(learned_rule=LearnedRule(), n_folds=10, cv_evaluation=False, targeting_scheme="pooled",
g_bounds="auto")` with `repeats=1`. It uses the RM30 learners: the outcome learner is logistic on
the pairwise products of `(A, W1, W2)` with C = 1e6, and the treatment learner is logistic.
- Estimate: `sum_v (W_v/W) psi*_v`.
- Target per replication: `sum_v (W_v/W) Psi_{d_v}(P0)`, where `W_v` is fold v's weight mass
  (`n_v` without weights).

## Cells

| scenario | law | n | folds | stored variance (stated before the run) |
| --- | --- | --- | --- | --- |
| `rows` | RM30 `non_exceptional`, RM30's draw | 2,000 | 10 equal, `W_v/W = 1/V` | `{n(n-1)}^-1 sum (phi_i - phibar)^2`, `phibar = 0` to tolerance; factor `n/(n-1)` = 1.0005 over the plan's `n^-2` form |
| `weighted` | compositions `weighted` (`misspecified_limit`, `w = 1 + 1.5*1{W1>0}`), its draw | 2,000 | equal rows, unequal masses | the same rule on `phi_i = w_i (Z_i - psi)`, mean-one weights |
| `clustered` | `non_exceptional` logit + `1.0 z_j`, `N_j = 5 + Binomial(10, expit(1.5 z_j))`, 200 clusters | about 2,000 (nominal; `rows` column realized, pilot 1,848 to 2,170) | grouped by cluster | `J var(T_j; ddof=1) / n^2` of cluster totals; normal reference (the t rule is only below 40 clusters; pilot `reference_df` unset on all 4,000) |

The weighted cell goes beyond the plan, as the coordinator asked: it is the only cell where
`W_v/W != 1/V` at row-equal folds. The plan does not require strata or fold-targeting cells,
so none is declared. Both are admitted experimental and unit-witnessed (W-e1, W-e4).

### The cluster law, declared on the curve scale

Every number below is at the limit rule of the declared learner's population projection, by
Hermite and trapezoid quadrature. Each is pinned in the design test.
- Correlation of the cluster size with its cluster's mean curve `c(z)`: **0.891**.
- Curve ICC under the row (size-biased) law: **0.077**.
- Row-rule SE over the declared SE: **0.771**.
- Efficiency bound `sqrt(E(T^2)/E(N))` = 0.852277.
- The rows and weighted bounds (0.664438 and 0.715236) equal the compositions bounds of the same
  laws.

The row regression is the size-biased marginal: a row's `z` has density proportional to
`E(N|z) phi(z)`. Two checks:
- an adaptive integral confirms the regression to 1e-10;
- with `KAPPA = 0`, the row masses fall back to the Hermite masses (the mutation control).

The choice of `(sigma_u, kappa) = (1.0, 1.5)` came from the oracle alone, before any fit or
pilot. The candidates were (sigma, kappa) = (1, 1.5), (1, 3), (1.5, 1.5), (1.5, 3) and
(0.75, 3). Their fold-evaluated ratio biases were -0.12 to -0.19 stacked SDs, and their
row-rule ratios were 0.68 to 0.85. The first pair matches the 0.13-against-0.02 motivation in
`cv-tmle.md`, and its row ratio leaves a clear row-variance control. No pilot reading changed
the law.

### Ratio bias, rebuilt before the run

This uses the method of `test_fold_evaluated_ratio_bias.py` (`ratio_bias_oracle`). There is no
fit. Each cluster carries its size and its exact `c(z_j)` at the limit rule, and the clusters are
dealt into 10 folds of 20. Over 200,000 draws, in stacked SDs at n = 2,000:
- fold-evaluated report: **-0.1198**;
- stacked report: **-0.0090**, below the study's resolution (1/sqrt(8,800) = 0.011), so it is
  quoted as "about -0.01 SD" (the design review's independent run read -0.0126, SE 0.0021);
- each has a Monte Carlo SE of 0.0015.

At 40 clusters, the smallest count on the normal reference and so the smallest that shares the
`dependence="clustered"` key, the same oracle (200,000 draws, label 20267504) gives -0.2855
fold-evaluated and -0.0276 stacked, MC SE 0.0015 each. The design test pins both.

Equal sizes, the control, give 0 to MC error. The pilot's fold-evaluated companion read -0.111
of its own SD, which agrees.

## Truth

The truth is computed per replication (`truth_varies_by_replicate=True`):
- Refit each fold's outcome learner on the fit's training rows with the fit's weights and
  clusters (`fit_on_rows`).
- Require the fit's rule on every validation row (rule L4).
- Integrate each rule's value on the RM30 grid: 4,001 points of W1 for each W2, plus 64 Hermite
  nodes over the size-biased z for clustered.
- Weight fold v by `W_v/W`, computed from the fit's data and folds. The harness raises
  `HarnessMismatch` unless these weights equal the record's `fold_weights` to 1e-12 (the
  mutation test patches the masses).

The reporting fit's truth weights the same fold values by `1/V`. It reuses the same folds and
rules, which are checked on every draw (`same_partition`). `oracle_se` is descriptive.

## Families, controls and the diagnostic

`interval_calibration` has 3 positives. Each carries the framework's shrunken-SE control at the
plan's factor **0.80** and the noise control at one efficiency-bound unit.
`clustered__row_variance_control` is the stacked estimate with the row rule of the same curve
(`influence_variance`, no clusters). It is a below-band SE control (`SE_CONTROL_SIDES`). In all,
10 cells.

`fold_evaluated_reporting/clustered__fold_evaluated` has the role `diagnostic` and no verdict.
It holds the fold-evaluated fit of each clustered calibration draw. Each row carries the paired
stacked estimate, SE and truth. The summary publishes:
- `stacked_bias` and `stacked_standardized_bias`;
- `paired_error_difference` and its MC SE.

A lost clustered draw costs 5 cells, and a lost rows or weighted draw costs 3 (pinned).

Diagnostic columns on every positive and primary row:
- `cross_term` and `between_term` are the two extra terms of the stacked variance identity over
  the fold-evaluated second moment. They use the weighted form, which reduces to the doc
  identity without weights. The stored variance equals `within (1 + cross + between)`, unit
  tested to 1e-8.
- `rows`.

Verdicts: `apply_shared_verdicts(rate_labels=())`, then `calibration_verdicts`, then
`report_fold_evaluated`. `PROPERTY_RULES = (calibration_rule(efficiency_band=None),)`, and the
reporting family has no rule.

## The `unequal_clusters` rule (pre-declared)

`UNEQUAL_CLUSTERS_RULE`: the registering change drops `unequal_clusters` from fits keyed
`stacked` if and only if every clause below holds:
- `clustered__declared` passes the calibration rule (coverage and SE-ratio bands);
- `clustered__declared` has `bias_equivalent`;
- the row-variance, shrunken-SE and noise controls of the clustered cell each fail;
- no clustered replications were lost beyond the failure bound.

- the reporting row's `paired_error_difference` is negative with its upper 99% bound below
  zero (`mean + 2.576 * se < 0`). Design review finding 1: at 200 clusters the fold-evaluated
  report would pass the first two clauses too (pilot SE ratio 0.987, coverage 0.941, bias
  -0.111 SD inside the 0.25 margin). Only this clause shows that the sizes were informative and
  that the stacked fit weights by `W_v/W`. On the pilot it reads -0.00210 +/- 2.2e-5, so its
  power is effectively 1.

Otherwise the qualifier stays. A dropped qualifier claims only `UNEQUAL_CLUSTERS_SCOPE`: 200
clusters, sizes 5 to 15 rising with the outcome effect, 10 folds, size-curve correlation 0.891
and ICC 0.077. Registration implements a drop as a support row that declares
`unequal_clusters` with that scope in its limits, not by editing `point_key` (design review
finding 2).

The fold-evaluated report keeps the qualifier either way, by theory and not by this run. Its
ratio bias is O(V/J) in absolute terms, so O(V/sqrt(J)) in SDs, against O(1/sqrt(J)) for the
stacked point: -0.12 SD at 200 clusters and -0.29 SD at 40 by the oracle. Registration must not
say that the fold-evaluated report fails in this cell, because at 200 clusters it would pass the
same bands.

## Pilot (label 20267501, n = 2,000, V = 10, 4,000 draws per positive)

There were 0 fit failures, 0 solver warnings and 0 harness mismatches in 12,000 draws plus 4,000
reporting fits. The reporting fit always drew the same partition.

| cell | SE ratio | coverage | std. bias | truth SD | oracle SE / SD | mean cross / between |
| --- | --- | --- | --- | --- | --- | --- |
| rows | 0.9936 | 0.9483 | +0.006 | 0.0015 | 0.991 | -0.0009 / 0.0003 |
| weighted | 0.9758 | 0.9400 | -0.014 | 0.0032 | 0.972 | -0.0011 / 0.0002 |
| clustered | 0.9882 | 0.9433 | -0.003 | 0.0018 | 0.760 (row-level) | -0.0017 / 0.0002 |
| clustered, fold-evaluated report | 0.9867 | 0.9413 | -0.111 | | | |

At n = 2,000 the cross term is negative and larger than the between term in every cell. The
stacked variance is therefore not guaranteed to be at least the fold-evaluated second moment.
Both terms are about 0.1% of that second moment, so `sqrt(1 + cross + between)` averages 0.9993
to 0.9997, about 20 times smaller than the 99% SE-ratio half-width at 8,800. No calibration
reading here is attributed to them; the columns publish a precisely measured size.

The `weighted` cell's SE ratio of 0.976 is a property of the law: the fold-evaluated
compositions study read the same law at 0.969 and coverage 0.941, and the oracle SE over SD is
already 0.972 (design review finding 6).

In the clustered pilot the `W_v/W` truth and the `1/V` truth differ by SD 2e-5, about 0.001
error SDs, and less elsewhere. No calibration verdict can tell the declared target from the
fold average. The unit witness W-e2 and the harness's fold-weight mutation test establish the
target's weighting, and the reporting row the estimator's (design review finding 7). The paired error difference (fold-evaluated minus stacked) is -0.00210, with SE
2.2e-5.

Controls on the same draws (SE ratio, coverage); each must fail:

| control | rows | weighted | clustered |
| --- | --- | --- | --- |
| shrunken SE x 0.80 | 0.795, 0.881 | 0.781, 0.876 | 0.791, 0.876 |
| noise (one bound unit) | 0.707, 0.835 | 0.698, 0.829 | 0.706, 0.835 |
| row-level variance | | | 0.762, 0.861 |

Each sits at least 0.14 below the SE-ratio floor of 0.93, and below the coverage floor of 0.92.

## Sizing

`mtp_study_tools.per_arm_replicates((0.9936, 0.9758, 0.9882), 4000)` gives **R = 8,800** per
calibration cell:
- family-wise pass probability 0.9528, with per-cell probabilities 0.998, 0.959 and 0.995;
- 8,400 gives a family-wise 0.9475 (pinned);
- `weighted` sets the count;
- every arm passes the screen (half-width 0.0408).

The primary phase has 2,000 replications per scenario, as in learned-rule-strata.

## Seeds

The record seed is 20263071 and the resampling seed 20263072. Neither is used by any registered
study or by E1, E2, learners or split-mean. Rule L3 keeps every label bare. The 32,400 own
sample seeds are distinct.

Four of them equal a seed of another X11 study. That is about chance for 32,400 against 278,560
32-bit seeds:

| this study | other study and draw | what the two samples share |
| --- | --- | --- |
| rows calibration replicate 1,784 | E2 `binary_steep` calibration replicate 9,841 | the first 1,000 values of W1 (pinned) |
| clustered replicate 2,299 | learned-rule-cvtmle primary replicate 1,874 | no variable |
| clustered replicate 5,240 | compositions primary `weighted` replicate 3,894 | no variable |
| clustered replicate 7,192 | E2 `weighted` calibration replicate 4,518 | no variable |

A clustered draw spends its first draws on 200 normal cluster effects, which is why those three
pairs share no variable. Each pair is one replicate of 8,800, and no verdict reads two studies
jointly. The E2 design test now declares its two pairs, and the E1 test needs no change. The
seed count in `test_learned_rule_study_harness` grows by 32,396. The smoke record draws no
declared seed.

## Runtime and run

Draws: 6,000 primary and 26,400 calibration. Each clustered calibration draw also fits the
reporting fit. From the pilot (4 jobs):
- rows: 212 s per 4,000 draws, about 0.21 core-s each;
- weighted: 231 s, about 0.23 core-s each;
- clustered pairs: 900 s, about 0.9 core-s each.

That is about 13,600 core-s, about one hour on 4 cores. Allow three hours.

The pilot ran outside rule L7: Python 3.13.17, numpy 2.5.4, scipy 1.18.1, pandas 3.1.0,
scikit-learn 1.9.1 and joblib 1.6.0, against 3.13.7, 2.4.6, 1.18.0, 3.0.5, 1.9.0 and 1.5.3.
Sizing reads population SE ratios, whose pilot MC SD is about 0.012, so this matters for timing
only. The declared run's `runtime_refusals` refuses that environment, so the run needs the L7
environment.

```bash
python -u -m tests.canonical.learned_rule_stacked.regenerate --jobs 4 --output <empty scratch>
```

The smoke run used `--replicates 4 --jobs 4 --allow-failures --property-harness-check 3` into
the scratchpad:
- exit 0, wall 19 s;
- 12 primary rows, and `harness.csv.gz` with `rows`, `cross_term` and `between_term`;
- the property check wrote 33 rows over all 11 cells;
- the rule agreed on every row of every cell (after the run-form fix for the nominal n);
- 0 solver warnings and 15 manifest modules.

## What registration must state

- Carry the limits text of `X11-F1-study-design-review.md` (items 1 to 8). In particular, the
  stacked variance is not guaranteed to be at least the fold-evaluated second moment, because
  the cross term can be negative; quote the realized `cross_term` and `between_term`, and
  attribute no calibration reading to them.
- Quote the artifact's paired difference for the ratio bias, and the oracle's stacked value
  only as "about -0.01 SD".
- Update the provenance-revisions row of `learned_rule_run.py` if its bytes move again (done for
  188c94b in the review-fix commit).
- The target weights folds by row share (by weight mass under weights), so at unequal folds it
  is not the fold-evaluated target.
- The pointwise intervals are measured at V = 10 and n = 2,000. Strata, fold targeting, rule
  learners and `repeats > 1` under the stacked report remain experimental and unmeasured.
- Apply the `unequal_clusters` rule above as written, and quote the reporting row's bias
  difference from the artifact.
- The bound stays refused under (n2).
- No comparator: polle's Algorithm 4 is the source, not a pinned comparator.

## Deviations and notes

- **D1:** a weighted cell is added beyond the plan's two cells (coordinator).
- **D2:** V = 10, the RM30 convention, not the 5 folds of the `cv-tmle.md` motivation. The
  oracle and the reporting row are at V = 10, where the ratio bias is about V/J = 1/20.
- **D3:** "SE x 0.8 (`noise_control`)" in the plan is read as the framework pair: the
  shrunken-SE control at 0.80 and the noise control. Both are pilot-checked.
- **D4:** `learned_rule_run.py` gains this study and a `rows`-aware rule-agreement check. Both
  are result-neutral for every other study.

## Design review disposition (`X11-F1-study-design-review.md`)

| finding | disposition |
| --- | --- |
| 1 rule cannot tell the reports apart | done before the run: fifth clause on `paired_error_difference`, design test requires it, theory statement in the rule's comment, README and here |
| 2 key covers more than the cell | J = 40 oracle pinned in the design test; the support-row form of a drop is a registration item |
| 3 cross-term wording | done here and in the README |
| 4 provenance ledger | done: `learned_rule_run.py` row's `current` set to `a58b0400…`, judgement extended |
| 5 pilot environment | recorded; the declared run needs the L7 environment |
| 6 weighted shortfall | recorded as a property of the law |
| 7 target weighting invisible to verdicts | recorded |
| 8 stacked oracle | quoted as "about -0.01 SD" |
