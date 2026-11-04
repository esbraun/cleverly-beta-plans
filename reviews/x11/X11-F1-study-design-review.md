# X11 PR F1 study design review: `learned-rule-stacked`

Reviewed: `X11-F1-study-design.md` against `X11-wave2-plan.md` rev 2.1 section 2, the plan review
(finding 3, and finding 1 on the cross term), `X11-F1-impl-review.md` (Q3), the implementation
notes, and the E1 and E2 study design reviews as precedent. Code: worktree `/home/user/x11-pr-f1`,
branch `x11-pr-f1` at 188c94b (declaration) on 7b8b0e1 and b64c149:
`tests/studies/_learned_rule_stacked_law.py`, `learned_rule_stacked.py`,
`learned_rule_stacked_properties.py`, `tests/canonical/learned_rule_stacked/`, the run-form edit
in `tests/canonical/learned_rule_run.py`, and the design and harness tests. RM30's
`_learned_rule_law.py` and the compositions law are read, not edited (188c94b touches neither).
Rules: `CLAUDE.md`, `method-benchmarking.md`, `testing-strategy.md`,
`tests/canonical/provenance-revisions.md`, `src/cleverly/_support.py` (`point_key`). Reviewer:
Opus, 2026-11-01.

No study was run. I ran:
- `test_learned_rule_stacked_design.py` and `test_learned_rule_stacked_harness.py`: 50 passed;
- `test_fold_evaluated_strata_design.py`, `test_learned_rule_strata_design.py` and
  `test_learned_rule_study_harness.py::TestTheSeedRules`: 60 passed.

I re-read the pilot rows (`scratchpad/f1study/pilot/*.parquet`, label 20267501) with my own
script, bootstrapped the SE-ratio spread, and ran the ratio-bias oracle at J = 40, 100 and 200
(100,000 draws each, seeds 817, 877 and 977, read by no declared stream). The scripts are in
`scratchpad/f1review/`. The worktree is unmodified.

## Verdict: APPROVE WITH CHANGES

The design is sound. Its three cells, truth harness, stored variance rules, controls, sizing and
seeds are correct, and the pilot numbers in the record reproduce. The cluster cell now does what
plan-review finding 3 asked for: the sizes depend on the outcome effect, and the ratio bias of
the fold-evaluated point, about -0.11 SD, appears in the pilot's paired difference. One change
must land before the run, because the rule it touches is pre-declared: the `unequal_clusters`
rule needs a clause showing that the run actually measured the stacked report's advantage
(finding 1). Findings 2 to 4 are for registration and the ledger. Findings 5 to 8 are nits about
the record.

## What I checked and found correct

| item | judgment |
| --- | --- |
| cells | **Correct, and they test the construction.** `rows` (equal folds, so `W_v/W = 1/V`) isolates the pooled centring. `weighted` is the only cell where `W_v/W != 1/V` at equal row counts. `clustered` has 200 clusters, `N_j = 5 + Binomial(10, expit(1.5 z_j))`, and an outcome effect `1.0 z_j`. At the limit rule the size-curve correlation is 0.891 and the curve ICC 0.077, both pinned. Pilot realized n: 1,848 to 2,170 |
| informative sizes really bite | **Yes.** Pilot paired error difference (fold-evaluated minus stacked) = -0.002096, MC SE 2.25e-5, which is -0.108 stacked SDs. The fold-evaluated standardized bias is -0.111 (SE 0.016) and the stacked one -0.003. The estimates differ by -0.002095 and the truths by +1e-6, so the whole difference comes from how the estimator weights the folds, which is the ratio bias. `same_partition` held on all 4,000 draws |
| truth | **Correct.** Per replicate, the refit goes through `fit_on_rows` with the fit's weights and clusters, and rule L4 is checked on every validation row. `rule_value` for clustered is the size-biased row value `sum(row_masses * c(z))`. That is the stacked row mean's own target, and also the fold-evaluated report's per-fold target. Fold weights are `W_v/W` from `result.data.weights` and the validation folds, with `HarnessMismatch` at 1e-12 against `split.fold_weights` (mutation-tested). The reporting fit uses `1/V`. `ClusterMoments` is right: `E(Z|W,z) = Q_z`, the conditional variance formula, and `E(T^2)/E(N)` with `E(N^2|z)` |
| stored variance | **Declared and correct.** `influence_variance(phi)` = `np.var(phi, ddof=1)/n` = `{n(n-1)}^-1 sum (phi - phibar)^2`. `phibar = 0` holds to solver tolerance, because `sum w Z = W psi + (pooled score)`. With clusters the rule is `J var(T_j; ddof=1)/n^2` (`cluster.py:159`) with the normal reference, and `reference_df` was unset on all 4,000 pilot draws. The weighted form equals the plan's `W^-2 sum w^2 (Z - psi)^2` on mean-one weights. `TestTheStoredVariance` pins all three |
| controls fail, and are powered | **Yes.** On the pilot, SE ratios 0.70 to 0.80 and coverage 0.83 to 0.88 in every cell. Row-variance control: 0.762 (limit 0.771), coverage 0.861. At R = 8,800 the 99% SE-ratio half-width is about 0.021, so each control sits at least 6 half-widths below 0.93, and each coverage sits below 0.92 by more than 6 binomial SEs. Compositions precedent at 8,400: row-variance 0.657, shrunken 0.68 to 0.69 (at factor 0.70), all failed as declared |
| reporting row | **Legitimate as a diagnostic, and correctly paired.** It uses the same frame and fold seed, `same_partition` is checked (a mismatch raises, and the draw is lost from all 5 cells, pinned), it has role `diagnostic`, and `report_fold_evaluated` writes `passed=True` the way `fold_policy_diagnostics` does. `property_failures` gives a diagnostic row no accounting row, so its having no `PROPERTY_RULES` entry is right. The paired difference is powered: about 93 MC SEs at 4,000 draws, so about 138 at 8,800 |
| `PROPERTY_RULES` | **Complete.** `calibration_rule(efficiency_band=None)` covers `interval_calibration`, including `row_variance_control` through `SE_CONTROL_SIDES`. The reporting family needs no rule. `undeclared_verdict_writers` is empty (harness test) |
| sizing | **Correct.** `per_arm_replicates((0.9936, 0.9758, 0.9882), 4000)` gives R = 8,800, family-wise 0.9528, and 8,400 gives 0.9475. The pilot ran at the declared n and V. My bootstrap of the pilot SE ratio gives a spread constant of 0.99 to 1.01 against the model's 1.069, so the rule errs toward more replicates, as its docstring says. Clustered SE CV is 0.049, absorbed by that margin. Coverage is not the binding clause: the weighted pilot coverage of 0.940 has a 99% lower bound near 0.934 at 8,800 |
| seeds | **Correct.** The record seeds are unused. Own seeds: 32,400 distinct. Four cross-study coincidences, against an expected 2.1 for 32,400 x 278,560 / 2^32 (P(at least 4) is about 0.16 under Poisson), all declared in both directions (E2's test). For the three clustered pairs, "shares no variable" is literally true: the same bit stream feeds `z_j` here and `W1` there, which is harmless. The smoke record is clear |
| run-form edit | **Result-neutral for every earlier study.** `_property_harness_check` runs only under `--replicates` (a declared run refuses `--property-harness-check`), and no other X11 study's rows carry a `rows` column, so their check is the old expression. `declared_sample_seeds()` is read only by a smoke run. See finding 4 for the ledger |
| runtime | 8,800 x (0.21 + 0.23 + 0.9) + 2,000 x (0.21 + 0.23 + 0.45) is about 13,600 core-s, which agrees with the record |

## Findings

### 1. MAJOR, before the run: the `unequal_clusters` rule cannot tell the stacked report from the fold-evaluated one at this J

The four clauses of `UNEQUAL_CLUSTERS_RULE` are calibration, `bias_equivalent`, three failing
controls, and the failure bound. On the pilot, the **fold-evaluated** reporting fit would satisfy
the first two clauses too:
- SE ratio 0.987 and coverage 0.941, inside both bands;
- standardized bias -0.111, with a bootstrap 99% CI of (-0.153, -0.069), inside the 0.25 margin.

At 200 clusters in 10 folds, the ratio bias the qualifier exists for is 0.12 SD, which is below
what the calibration rule reads. So passing the rule shows that the stacked interval is
calibrated here. It does not show that this run measured the property that sets the stacked
report apart. If the law were silently non-informative, the rule would still drop the qualifier.
The same holds if the stacked fit reported the `1/V` point. The study can detect either failure,
but only through the reporting row, which the rule does not read. The pilot shows that the
calibration verdicts are blind to the target's fold weighting as well (finding 7).

The rule is pre-declared, so this has to change before the run. Fix:

- Add a fifth clause: "the `fold_evaluated_reporting/clustered__fold_evaluated` row's
  `paired_error_difference` is negative with its upper 99% bound below zero
  (`mean + 2.576 * paired_error_difference_se < 0`)". The pilot gives -0.00210 +/- 2.2e-5, so the
  clause's power is effectively 1. It also witnesses that the cell drew informative sizes and that
  the stacked fit weights by `W_v/W`. Extend `test_the_unequal_clusters_rule_is_declared` to
  require `paired_error_difference` in the text.
- In the rule's docstring and the record, state why the fold-evaluated report "keeps it either
  way": theory, not this run. Its ratio bias is O(V/J) in absolute terms, so O(V/sqrt(J)) in SDs,
  against O(1/sqrt(J)) for the stacked point. The oracle numbers are in finding 2. Registration
  must not say that the fold-evaluated report fails in this cell, because it does not.

### 2. MINOR, before registration: the key covers more than the cell measures

`point_key` puts every fit with 40 or more positive-mass clusters on `dependence="clustered"`.
Removing `unequal_clusters` from fits keyed `stacked` would therefore cover any size law, any n,
and every J from 40 up, while the run measures J = 200. The bias side of the extrapolation is
benign. My oracle runs give, in stacked SDs (MC SE about 0.002):

| clusters | stacked | fold-evaluated |
| --- | --- | --- |
| 40 | -0.027 | -0.286 |
| 100 | -0.019 | -0.177 |
| 200 | -0.013 | -0.124 |

The variance calibration under informative sizes at 40 to 199 clusters is unmeasured. Fix:
- Implement the drop as a registered support row that **declares** `unequal_clusters`
  (`point_row(..., splitting=("stacked",), dependence="clustered",
  qualifiers=["unequal_clusters"])`, plus the equal-size row), rather than by editing
  `point_key`. The qualifier then stays visible in every key, and the row's `limits` carry the
  scope. Update the `_support.py:644` comment and the `T37` `equal_sizes` text.
- Optionally pin the J = 40 oracle in the design test before the run, so that the extension
  below 200 clusters rests on a declared number.
- Put the scope sentence in the limits text below.

### 3. MINOR, record and registration wording: "anti-conservative through the cross term" overstates what is measured

The `cross_term` and `between_term` are measured relative to `sum_i w_i^2 D_i^2`, with
`D_i = Z_i - psi_v` and `psi_v` the fold plug-in. That sum is neither the sampling variance nor
the fold-evaluated report's stored variance (`cross_validated_variance` centres per fold). The
stacked variance is the ordinary centred variance of `Z` about its own mean. The correct
statement is the plan-review one: the stacked variance is **not guaranteed** to be at least that
second moment, because the cross term can be negative.

On the pilot, the cross term has mean -0.0009 to -0.0017 (SD about 0.001, negative in 88% to 97%
of draws) and the between term about +0.0002. The implied SE factor `sqrt(1 + cross + between)`
averages 0.9993 to 0.9997. That is about 20 times smaller than the 99% SE-ratio half-width at
8,800. So the diagnostic is meaningful as a precisely measured size: its means carry MC SEs of
about 1.5e-5. It is not meaningful as an explanation of any SE ratio below 1. The weighted
cell's 0.976, for example, is a property of the law (finding 6). Fix: replace "the
anti-conservative direction is real" in the record, and "can be anti-conservative through the
cross term" in the README, with the wording in the limits text below. Keep the impl-review Q3
requirement to quote the realized means.

### 4. MINOR, ledger: the `learned_rule_run.py` row in provenance-revisions is now stale

The "Study module edits after a run" row (`learned-rule-strata`, `learned_rule_run.py`) records
`current` = `eeb9ba0c…`, the bytes at b64c149. 188c94b moves the file to `a58b0400…`. No test
parses that table, so nothing fails. The `CLAUDE.md` rule is still to declare a result-neutral
edit there rather than leave a row that describes other bytes. The edit is result-neutral for
every study this file drove, for the reasons in the "run-form edit" row above. Fix, here or in
the registration commit (E2 did it at registration): set that row's `current` to the committed
hash, and extend its judgement with one sentence. For example: "X11 PR F1 adds
`learned-rule-stacked`'s seeds to `declared_sample_seeds()` and makes the smoke-only
`_property_harness_check` read a `rows` column when present; no earlier study's rows carry one,
so its check is unchanged". Do not touch any manifest hash. If F1 registers in the same commit,
no F1 row is needed: its manifest will record the bytes that ran.

### 5. NIT, record: the pilot environment differs in every package, not only in Python

The pilot's run log shows Python 3.13.17, numpy 2.5.4, scipy 1.18.1, pandas 3.1.0,
scikit-learn 1.9.1 and joblib 1.6.0, against rule L7's 3.13.7, 2.4.6, 1.18.0, 3.0.5, 1.9.0 and
1.5.3. None of this matters for sizing. The rule reads pilot SE ratios whose own MC SD is about
0.012. Patch or minor version moves in a logistic solver at `tol=1e-10` or in the RNG cannot move
a population SE ratio by a measurable amount. The sizing also carries the slack noted in the
table (spread constant 0.99 to 1.01 against 1.069). Fix: say "the pilot ran outside rule L7
(Python 3.13.17, numpy 2.5.4, …); sizing reads population ratios, so this matters for timing
only". The declared run's `runtime_refusals` will refuse this venv, so the run needs the L7
environment.

### 6. NIT, registration: attribute the weighted shortfall to the law

`weighted` is the tightest positive: pilot SE ratio 0.976, coverage 0.940, per-cell pass
probability 0.959. The fold-evaluated compositions study read the same law at 0.969 and 0.941
(8,400 draws, registered). The pilot error correlates with the data-adaptive truth (-0.28,
against about +0.05 in the other cells), and the oracle SE/SD is already 0.972. So this is the
known behaviour of the `misspecified_limit` weighted law, not the stacked construction, and
certainly not the cross term. The page should say so if it quotes the number.

### 7. NIT, limits: the verdicts cannot see how the target weights the folds

In the clustered pilot, the `W_v/W` truth and the `1/V` truth differ by SD 2e-5, which is 0.001
error SDs. In the other cells the difference is smaller or zero. So no calibration verdict
distinguishes the declared target from the fold average. That weighting is established by W-e2
and the harness's `fold_weights` mutation test, and the estimator's weighting by the reporting
row (finding 1). The limits should say this rather than imply that the study measured the
target's weighting.

### 8. NIT: quote the stacked oracle as "about -0.01 SD"

My oracle at J = 200 gives a stacked bias of -0.0126 (SE 0.0021) against the record's -0.0090
(SE 0.0015). They agree at 1.4 combined SEs, and the fold-evaluated values (-0.1235 and -0.1198)
agree too. Both stacked values are below the study's resolution (1/sqrt(8,800) = 0.011).
Registration should quote the artifact's paired difference, and give the oracle's stacked value
only as "about -0.01 SD".

## Limits text registration must carry

1. The pointwise stacked interval is measured at nominal n = 2,000, V = 10 and `repeats=1`, with
   the RM30 logistic learners and the plug-in rule, in three settings: equal folds (`rows`), known
   weights (`weighted`), and 200 clusters (`clustered`). Strata, fold targeting, rule learners,
   `repeats > 1`, weights with clusters, and other n, V or learners under the stacked report
   remain experimental and unmeasured.
2. The target is data-adaptive, `sum_v (W_v/W) Psi_{d_v}(P0)`: each fold weighted by its share of
   the rows (of the weight mass under `weights=`). At unequal folds it is not the fold-evaluated
   target. The calibration verdicts cannot distinguish the two targets in these cells. The
   weighting is established by the unit witnesses and the harness's fold-weight check.
3. The stacked variance is not guaranteed to be at least the fold-evaluated second moment,
   because the cross term of the variance identity can be negative. In this study the realized
   mean cross term is [quote from artifact, about -0.1%] and the between term [quote, about
   +0.03%] of that second moment. This moves the SE by under 0.1%, far below the study's
   resolution, so no calibration reading here is attributed to it. The terms scale as V/n and are
   unmeasured at smaller n or larger V.
4. `unequal_clusters`: apply the pre-declared rule (with finding 1's clause) exactly as written.
   If it drops, the row claims only the measured scope: about 200 clusters of size 5 to 15 in
   10 folds, sizes rising with the cluster's outcome effect (size-curve correlation 0.891, curve
   ICC 0.077), with no weights. Fits with 40 to 199 clusters share the key. The law's oracle puts
   the stacked ratio bias at about -0.03 SD at 40 clusters, but the interval was not measured
   there. Under t-reference fits (fewer than 40 clusters) the qualifier is unaffected.
5. The fold-evaluated report keeps `unequal_clusters`. That rests on its ratio bias growing as
   V/sqrt(J) in SDs: -0.12 SD at 200 clusters here, which the reporting row measures as [quote
   paired difference and SE from the artifact], and about -0.29 SD at 40 clusters by the oracle.
   It does not rest on a failed verdict, because at 200 clusters the fold-evaluated interval
   would pass the same bands.
6. The `weighted` cell's SE ratio below 1 matches the fold-evaluated compositions cell of the same
   law, and is a property of that law.
7. The omitted-variable bound stays refused under (n2) for the stacked report.
8. No comparator. R `polle`'s Algorithm 4 is the construction's source, not a pinned comparator.

## Plan items

- Before the run: finding 1 (rule clause, design test, docstring and record).
- At registration: findings 2 to 4 and the limits text above. Findings 5 to 8 are record and page
  wording.
