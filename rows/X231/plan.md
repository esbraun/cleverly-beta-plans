# X231 plan: SNMM intervals near the information floor

Rev 5, 2026-12-22

Code is cited at cleverly-tmle `4940e26b`. `S` is `src/cleverly/longitudinal/structural.py`.
Evidence: [scope.md](scope.md) and [pilot/results.md](pilot/results.md).

## 0. Sources read

| source | what it gives |
| --- | --- |
| audit `R-sn-main-results.md`, `R-long-X165-results.md`, `reviews/X165-refute.md` | the finding, its two laws and the sampler |
| X165 `fixes/F10/plan.md`, `plan-review-1.md` finding 4 | HC2 with Bell-McCaffrey df was raised and not adopted: "no theory for cross-fitted g-estimation with estimated nuisances, it changes registered SEs" |
| `tests/canonical/snmm_cell_floor/primary/cells_final.csv` | SE ratios of the shipped variance on six laws |

Not read first-hand, so **not to be cited until the local thread reads them**: Kauermann and Carroll
(2001), Mancl and DeRouen (2001), Bell and McCaffrey (2002), Imbens and Kolesár (2016). Section 2
derives what it uses and needs none of them.

## 1. Scope

**Cause.** The variance (`S:737-752`) sums squared scores at the fitted blips. Each unit pulls the
fit toward itself, so its residual is too small by its own leverage. With K rare rows behind a
coefficient the variance is low by about (K - 1)/K. At K = 6 that is a root-mean-square SE ratio of
0.913; the pilot measured 0.909 and the audit's mean ratio of 0.871 equals 0.913 x 0.952 (the mean
of a root chi-squared on 5 df). With the true nuisances
plugged in, the shortfall remains (coverage 0.933 to 0.935) and the correction removes it (0.9475 to
0.951, [review 1](plan-review-1.md)), so on the audit law and its mirror the cause is established.
For r04b and for flexible learners it is only consistent with the data: a learner's own error can
lower coverage further, and the correction does not address that.

**Ships.**

1. The leverage correction of section 2 in every SNMM influence curve behind a reported
   interval. A status that withholds the interval keeps the uncorrected curve as its diagnostic.
2. The limiting cell in `structural_diagnostics`, and a `PositivityWarning` at the fit that names
   the cell, its rows, and the estimates that rest on it.
3. One new refusal, for a fit that reports an interval: a unit (row or cluster) that alone
   identifies a direction of the blip, where the correction does not exist (section 3).
4. A registered study, `snmm-near-floor`, and the docs.

**Unchanged.** `CELL_INFORMATION_FLOOR` (5), every existing refusal, the
interval scale, the Satterthwaite degrees of freedom, the support keys. The learner-rate sentence of
the support reason stays.

**Rejected.**

- *A warning alone.* The interval would stay wrong for a known, derivable reason.
- *A higher floor.* It refuses fits the correction calibrates.
- *The jackknife power (I - M)^-1.* Conservative by design: 0.954 to 0.959 in the pilot.
- *Design-based (Bell-McCaffrey) df on top.* Derived and checked against brute force
  (`pilot/chk.py`), but the skew-t rule already widens a thin interval: 0.957 to 0.962 with it.

## 2. Theory

Estimand, identification, point estimate and first-order influence curve do not change. The
remainder is not of the linear-remainder form (`docs/technical-reference/structural-dynamic-effects.md`,
"The estimating equation"): no nuisance is fitted on an estimated index.

Notation as in the docs page. For unit i let `A_i` (T x P) stack `w_i Z~_tt` in row t, and `D_i`
(T x P) stack the `Z~_jt`, j >= t, in row t. The scores are `S_i = A_i' r_i` with `r_i` the T
residuals, and `G = E_n[A_i' D_i]`. Define the unit's share of the Jacobian

    M_i = G^-1 A_i' D_i / n,     sum_i M_i = I.

*Exact expansion.* The equations are linear in psi, so with nuisances held fixed
`psi_hat - psi = (1/n) sum_k IC_k` exactly, with `IC_k = G^-1 A_k' e_k` at the true residual `e_k`.
The fitted curve is `IC^_i = IC_i - M_i sum_k IC_k`.

*Bias.* If `Var(IC_i) = V_i`, independent across i, and `V = sum V_i`,
`E[IC^_i IC^_i'] = V_i - V_i M_i' - M_i V_i + M_i V M_i'`. Where a coefficient rests on K
exchangeable units, `M_i = 1/K` and the sum is `(1 - 1/K) V`.

*Correction.* `IC*_i = (I - M_i)^{-1/2} IC^_i`. It is exactly unbiased when
`V_i = M_i V`, since then the bracket is `(I - M_i) V_i` and `M_i V = V M_i'`. That holds for one
node with equal weights and homoskedastic residuals. Elsewhere a term of the same order,
`-(V_i M_i' + M_i V_i)/2 + M_i V M_i'`, remains:

- *Several nodes.* A thin cell enters through the scores of its own node, which have mean zero given
  `(H_t, A_t)`, and there `M_i` is close to 1/K, so equal-weight rows give a ratio of 1.000 on the
  three audit-type designs. A dense small sample can read slightly high (1.021 at n = 60).
- *Unequal weights.* The variance of a row grows as the weight squared and its information as the
  weight. On 243 weighted thin cells the expected variance over truth rises from a mean of 0.766 to
  0.943, lowest 0.845. The interval improves and stays low. The limits of `G42.weighted` say so.

*Existence.* G is block upper triangular, so M_i is too, with diagonal blocks
`G_tt^-1 w_i Z~_tt Z~_tt'/n`. Each is similar to a positive semidefinite matrix and they sum to I, so
every eigenvalue of M_i lies in [0, 1]. The root is the principal one. It fails only at an
eigenvalue of 1: one unit alone identifies a direction.

*First order.* `M_i = O(1/n)` under average positivity, so `IC* - IC^ = O_p(1/n)` per unit and the
limit theory cited on the docs page is untouched. The nuisances are held fixed as in that theory:
their error enters through the product remainder, which the correction neither helps nor hurts. This
answers X165's objection: the claim is a finite-sample correction of a linear estimating equation,
not a new limit theorem.

*Clusters.* The unit is the cluster: `M_g = sum_{i in g} M_i`, and each row's curve takes the matrix
of its cluster, so the within-cluster sum is `(I - M_g)^{-1/2} IC^_g`.
The clustered variance (`src/cleverly/inference/cluster.py:196-256`) is already a delete-one-cluster
jackknife. It re-centres each cluster's sum and divides it by `1 - s_g`, with `s_g` the cluster's
share of the centring mass. That share says nothing about a thin cell, and dividing twice
over-corrects. So the row curve of cluster g also takes the factor `(1 - s_g) sqrt(J/(J - 1))`,
which cancels the divisor. `influence_variance`, `influence_covariance` and the band terms divide
by the same `s_g`, so one factor serves all three.

`s_g` is the mass the reported variance reads: the weights on a weighted fit, rows otherwise.
`restamp_cluster_reference` (`S:2684`) recomputes a weighted fit's variance with weight shares
(`influence.py:878`). With row shares the variance is 1.030 times its target on a real weighted fit;
with weight shares it is 1.0003 ([review 2](plan-review-2.md), F1).

The factor does not cancel the re-centring. With equal shares and a corrected curve that sums to
zero the result is exactly `sum_g IC*_g IC*_g' / n^2`. Otherwise a term remains that no per-cluster
factor can remove. Expected variance over truth with `V_g = M_g V`
(`pilot/review2/exact.py`):

| design | shipped | corrected |
| --- | --- | --- |
| 20 equal clusters | 1.000 | 1.000 |
| 16 clusters of 10, 4 of 60 | 1.060 | 1.005 |
| 9 clusters of 10, 1 of 60 | 1.179 | 1.077 |
| 20 equal clusters, thin cell in 6 of them | 0.737 | 0.998 |
| 200 equal clusters, same thin cell | 0.704 | 1.000 |

Without the factor, the 16 and 4 design reads 1.19 (`pilot/cl2.py`). The rest is upward on these
dense designs, and smaller than the shipped excess.

*Other functionals.* `mu_0`, levels and contrasts are linear in the psi curve plus their own terms
(`S:720-734`, `S:770-789`). They read `IC*` in place of `IC^`; their own terms do not
change, except that on a clustered fit they keep the jackknife's `1/(1 - s_g)`: the factor multiplies
the psi part only. Their own terms also read the fitted blips, so for them the correction is
approximate (level of `a` with A2 = 1 rare: coverage 0.9501, ratio 1.003).

## 3. Code

| where | change |
| --- | --- |
| `S:709-752` `_Solution`, `_solve` | add the corrected `reported_curve`, `reported_mu0_curve`; `psi_curve` and `mu0_curve` stay pure. `_solve` takes the cluster codes |
| new module `_structural_leverage.py` | unclustered: `I - H_i` with `H_i = D_i G^-1 A_i'/n` (T x T) is upper triangular, so its inverse root comes from the triangular square-root recurrence, vectorized over units. Then `IC*_i = G^-1 A_i'(I - H_i)^{-1/2} r_i`, which equals the P x P form (checked to 2e-13, `pilot/p2.py`). Clustered: each diagonal block of `I - M_g` is whitened by the Cholesky factor of `G_tt`, which makes it symmetric; its eigendecomposition gives the block roots, and the block triangular recurrence fills in the rest (equal to a Denman-Beavers root to 3e-14, and faster). Then the centring-share factor of section 2, with the mass `ClusterReference.centring` returns. Never an eigendecomposition of `M_g` itself: near 0 it is close to defective |
| exact zeros | the df rule counts rows whose curve is exactly 0 (`influence.py` `_carrying_curve`). Correct the residuals, then apply the same `solve` as `S:747`, so a zero stays an exact zero |
| `S:720-734`, `S:770-789`, `S:2619-2690` | the reported reference mean, levels, contrasts and blips read the corrected curves. `_level_curve` takes the curves as arguments, so tests can build the pure level curve |
| `S:4169-4413` `check_model` | `StructuralRepeat` gains `pure_curves`, a mapping from each `ate_regimen` name to its uncorrected curve. Both read sites use it: the difference (`S:4327-4334`) and the scale of the rank rule (`S:4341-4350`). A further split takes it from `self._refit(folds).repeats[0]`. Correcting one side adds a spurious 0.3% to 0.9% of variance to a difference that can be exactly zero, far above `RANK_FLOOR` |
| `assessment.py:695` | the support redirect also names `limiting_cell` |
| `StructuralRepeat.psi_curve`, `StructuralNestedMeanResult.psi_curve` (`S:1019`, `S:3789`) | stay the pure curve; `_median_coefficients` (`S:1124-1156`) reads the draws' `psi_curve`, not `estimate.influence_curve`. The docstrings say which is which |
| `S:955-1016` `StructuralDiagnostics` | add `limiting_cell`: per discrete node with a cell table, the information `k_eff`, the cell text, the level and reference, the rows that decide the contrast (`decided_by`: the fewest groups of one cell at one level that hold three quarters of its variance by count, which can lie in another cell of an additive design), and a mapping from estimate name to the share of its variance that those rows hold; and `largest_share`, the largest eigenvalue of any `M_i` per node. `_combined_diagnostics` (`S:1093`) keeps the draw with the largest shares |
| new `_warn_thin_cell` beside `S:3656` | when `k_eff < THIN_CELL_INFORMATION = 10`, one `PositivityWarning` (text below). `_cell_measure` already returns the cell and level (`S:3204`) |
| `S:2597-2617` `_check_positivity` | when the status supplies an interval, refuse a unit whose `M_i` has an eigenvalue above `1 - 1e-8`. A status that withholds the interval keeps the point estimate and the uncorrected curve as its diagnostic, so `_status` moves above `_check_positivity` and `_solve` (`S:1849-1852`). The refusal is a `DataError`, code `invalid_declaration`, text "one row (cluster) alone identifies a blip coefficient at node t, so its interval has no residual to read" |
| `_record_summary.py`, `_structural_summary.py`, `_structural_memory.py` | print the limiting cell; memory below |
| memory | the root is computed in blocks of at most 64 MB of matrices, over rows (T x T) and over clusters (P x P), so its peak does not grow with n or J. `M_g` is accumulated per block of clusters, never as one `J x P x P` array (9.7 GB at P = 90, n = 300,000 and two-row clusters, against a guard prediction of 2.1 GB). Both `kept` terms of the guard count the corrected and the pure curves. Rerun `structural_run.py` and `structural_fit.py` with clustered records added, and refit `DRAW` and `BAND` |

Warning text: "at node 2 (A2), the contrast of level 1 against level 0 where A1 = 1 holds about 6.0
rows' worth of information. It rests on 6 rows with A1 = 1 at level 0. These estimates take more than
half of their variance from those rows: blip[A1:1:intercept], blip[A2:1:A1]. The intervals there carry
a small-sample correction, but a few rows decide them and the learners see few examples there. Check
positivity on those rows, or drop the feature."

A fit whose status withholds the interval gets the warning without the sentence on the correction.

The threshold 10 is twice the floor. It is the lowest band edge at which the uncorrected interval
of the committed cell-floor study covered 0.95 on average (0.9511, `glm_k10`, [10, 20)). It decides a
message only. The affected estimates are found from the curve, so the earlier blip is named when,
and only when, the later cell reaches it: with A2 = 0 rare at A1 = 1 the first blip is affected and
the regimen contrast is not; with A2 = 1 rare it is the reverse (pilot).

## 4. Tests

- Exact algebra: `sum M_i = I`; eigenvalues in [0, 1]; the T x T and P x P forms agree; the root
  squared inverts `I - M_i`.
- Unbiasedness, no simulation: on a fixed design with `V_i = M_i V`, the plain sum
  `sum IC*_i IC*_i' / n^2` has expectation V to 1e-12, and the uncorrected one is `(1 - 1/K) V` on a
  K-row saturated cell. The reported variance is tested against its own closed
  form, which centres the corrected curve and divides by n - 1. It is n/(n - 1) larger only at equal
  leverage (1.0256); a 6-row cell split 1 to 5 reads 1.0183.
- One node, one binary treatment, no covariates, in sample: the reported variance equals n/(n - 1)
  times the HC2 variance of the slope with leverage `z^2/z'z`, z the residualized treatment. It is
  not HC2 with the full hat matrix, which adds the intercept's leverage.
- Mutations that must fail: no correction; M_i transposed; the later node's leverage dropped (the
  first blip on the rare-A2 = 0 law sees it, a one-node law cannot); a row matrix in place of the
  cluster's.
- Clustered: the plain sum of squared corrected cluster totals has expectation `sum_g V_g` to 1e-12
  on equal, unequal and thin designs. The reported variance equals its own closed form, re-centring
  term included. Dropping the factor fails on unequal clusters.
- Through a whole weighted fit with unequal clusters: the reported variance equals a
  closed form computed in the test from the corrected curve and the weight shares. A row-share factor
  must fail this (1.030 against 1.000). Agreement with `covariance()` and the band terms is checked
  too, but holds under either factor, so it is not the witness.
- Weighted thin cell: the expected variance rises toward the truth and is pinned at its computed
  value, so the stated shortfall stays visible.
- W2 (EconML covariance) reads reported covariances today (`test_structural_econml_parity.py:102-105,
  173, 201`) and would fail: rebuild it from the pure curves. EconML parity then covers the
  uncorrected sandwich, and the docs say so. W3 (derivative in the weights) keeps reading the pure
  `psi_curve`, `mu0_curve` and level curve. W8 (`the_variance_sums_the_curve_within_a_cluster`)
  asserts equal curves with and without `id=`; assert it on the pure curve. Keep M6's mutated source
  line in step.
- The new refusal, matched on its own text because simple fixtures meet older refusals first: a
  feature equal to 1 on one cluster and about 1e-6 elsewhere, and one high-leverage row whose
  treatment model does not separate (a penalized treatment learner, five folds, 1e-6 elsewhere; 1e-3
  does not trigger it). Two clusters in sample keep their point estimate.
- `check_model` returns today's statistic bit for bit on a one-split, a repeated and an in-sample
  fit. `pure_curves` survives `save()` and `load()`.
- `contrast()` of blips equals the reported regimen contrast; `covariance()` diagonal equals the
  reported variances; bands read the corrected curves.
- Block size does not change a reported number beyond rounding.
- A constant-weight rescale and a relabelling of folds change nothing. A zero-weight row is inert.
- Warning: fires at k_eff just below 10 and not at 10; names the right estimates in both rare
  directions; is silent on every dense law of `structural-nested-mean`.
- Refusals keep their exact order and text.

## 5. Study `snmm-near-floor` (registered)

Five folds, one split, n = 2,000, GLM learners unless stated. Fresh named seed streams, none of the
audit's or the pilot's.

| cell | law | gated targets |
| --- | --- | --- |
| `rare0` | the audit's in-class law, A2 = 0 rare at A1 = 1, K >= 6 | first blip, modifier |
| `rare1` | its mirror, A2 = 1 rare at A1 = 1, K >= 6 | modifier, regimen contrast |
| `r04b` | the original X165-F10 law, nonlinear outcome mean | first blip, modifier |
| `dense` | the audit's dense control | all four |
| `bands` | the six cell-floor laws in [5, 10), n = 500 and 2,000, GLM and spline | the law's target |

- **Gates, fixed now.** First four cells: the exact 99% coverage interval lies inside
  [0.94, 0.97] (dense: [0.935, 0.965]), and the 99% bootstrap interval of the root-mean-square SE
  ratio lies inside [0.93, 1.07]. `bands`, GLM arm: the cell-floor rule (exact 99% interval inside
  [0.92, 0.98]) and the same SE-ratio gate. `bands`, spline arm: reported, not gated, because its
  shortfall is learner error (projected ratio 0.952 against 1.007 with the GLM on the same draws).
- **Reported cells.** `weighted` (`rare0` with lognormal weights) and `clustered` (`rare0` in 200
  clusters, equal and unequal), 10,000 kept fits each. They support the limits of `G42.weighted` and
  `G42.clustered`; no claim of nominal coverage rests on them.
- **Mutation, paired on the same fits.** The uncorrected curve must fail the coverage gate in
  `rare0`, `rare1` and `r04b`.
- **Dense guard.** The corrected width over the uncorrected is below 1.005 on average, and no dense
  fit warns.
- **Reported apart from coverage.** Attempts; refusals by kind (missing level, floor, training
  fold, learner separation); withheld intervals, zero or not; warnings; issuance, with the tail mass
  P(K >= 6); each with its Monte Carlo error. Every cell but `bands` also reports `ey_reference` and both levels; a band reports its law's target alone, and the error of its treatment probabilities.
  `rare1` coverage is conditional on a fit that returns, and says so.
- **Size.** Kept fits: 60,000 in each of `rare0`, `rare1` and `r04b`; 20,000 in `dense`; 10,000 in
  each of the 12 GLM `bands` cells and 2,400 in each spline cell. For the six rare targets the joint
  coverage pass probability at R = 60,000 is 0.927 at the pilot's pooled values (lowest 0.9439) and
  0.978 if every target covers 0.945; the uncorrected 0.937 passes one target with probability 1e-8
  (`pilot/size.py`). At 30,000 it is 0.54, and widening the gate would let the uncorrected interval
  through. The pilot is too small to settle this: averaged over its own error the joint value is
  0.45. So a second excluded pilot of 20,000 kept fits per rare cell runs first. The declaration then
  sets R as the smallest multiple of 10,000, at least 60,000, whose joint pass probability over
  **all** gated cells, `dense` and `bands` included, is at least 0.95, a margin over the
  guide's 0.90. Inputs: pooled pilot values for
  the rare and dense cells, SE ratios included, and the projection of the correction on the committed
  cell-floor draws for `bands` (joint 0.998 at 10,000 fits, 0.941 at 6,000). At the present pilot
  values that gives R of about 70,000. Above R = 120,000 the plan returns to review. If a
  target's pooled 99% interval lies wholly below 0.945, stop: that is a finding about the correction,
  and the plan returns to review.
- **Set by the declaration** ([size](study/size.txt), [bands](study/joint.txt), [review 1](design-review.md)).
  R = 60,000 per rare law. The two `balanced` GLM bands take 40,000 kept fits: both their levels are thin,
  so the correction widens by 1.03 and not by the 1.08 the projection above assumed, and the projected SE
  ratio at n = 2,000 is 0.961. All gated cells pass together with probability above 0.999 at the projected
  values, and 0.98 averaged over the projection's own error. A spline band draws the samples of its GLM band.
- **Budget.** About 14 fits a second on 4 cores. `rare1` returns 39% of attempts, so 60,000 fits take
  about 154,000. Second pilot about 7 CPU-hours, main cells about 28 at R = 70,000, `bands` about 12.
- **Red reading.** A coverage red with a passing SE ratio points at the reference df or the skew
  term; a red SE ratio points at the correction or at nuisance error. Neither moves a threshold.
- **Comparator.** None: EconML ships the uncorrected sandwich. The in-sample one-node HC2 identity
  of section 4 is the independent check of the changed term.

**Registered studies on the changed path.**

| study | call | reason |
| --- | --- | --- |
| `structural-nested-mean`, `structural-nested-mean-repeated` | stands | the variance rises by about P/n (under 0.5% at n = 2,000), and by about P/200 on the 200-cluster law; the committed `cleverly` rows of its evidence page read SE ratios of 0.947 to 1.046, far from the gate edges at this shift |
| `refuter_calibration_longitudinal` (cell SN1) | stands | dense, so the SE moves by about P/2n; paired probe of SN1's subset rule (14 of 200 against a limit of 17) |
| `blip_projection` (`snm_s`, `snm_p0`) | stands | descriptive rows, dense |
| `snmm_cell_floor`, `snmm_few_folds` (decision studies) | stands | one-split thin-cell coverage rises toward 0.95. `spline_k2_r11` already reads 0.972; projected 99% upper ends reach 0.983, and the study's own declared reading above 0.98 is then `conservative` when the width ratio is at most 1.10, not a failure. A paired probe reads that arm in [5, 10) and [10, 20) |

The registered studies get a `recorded-before.md` row and note (`structural_nested_mean_study`
extends its row). The two decision studies have no `manifest.json`, so their note goes on the docs
page beside their results.

## 6. Plots and assessment

No new estimator, engine, target, option, result class, method, estimand or support-key value. Every
plot and every refutation, validation and sensitivity answer is unchanged: they read the estimate's
interval, or refit through the same path. `check_model` keeps
reading the pure curves, so its published size table stands. The support redirect, the summary and
`structural_diagnostics` gain the limiting cell, and the summary snapshot tests move.

## 7. Docs

`structural-dynamic-effects.md` ("Influence curves", "Checks before fitting", "After fitting",
"Validation"; state that the older studies' tolerance was [0.92, 0.98] and is not evidence of
nominal coverage, and what the new gate is); the method-evidence page and grid row of the new study;
`evidence.md`; `longitudinal-estimators.md`; the G42 `limits` in `_support_rows.py` (measured
near-floor coverage, and that a warning names thin cells); the class docstring (`positivity_margin`,
Notes); the refusal table; the Memory section and its constants; the EconML parity README; the
`refuter-calibration-longitudinal` and `blip-projection` evidence pages;
`docs/examples/model-based-over-time.ipynb` and its `tutorial_semantics` module (printed intervals
move: run its slow cells); the summary fixtures; `recorded-before.md`; changelog of the next release. The page's "Sources" table cites Bell and McCaffrey for the model
check; do not extend that citation to this correction. Run `python -m tests.docs_impact`.

## 8. Order of work

1. Correction, its algebra tests and mutations. 2. Diagnostics, warning, summary, memory. 3. The
paired probe of section 5 and the ledger rows. 4. Implementation review. 5. Study declaration,
design review, run, registration. 6. Docs review. 7. PR, held until the coordinator says the 0.2.12
release PR is in. The change does not differ by interpreter; no `full-ci` label.

X151's screen lists X231 as moving `structural-nested-mean*` if intervals change. Section 5 answers
it: they stand.

## 9. Decisions on the open questions (review 1 agrees)

1. **Binary outcomes.** An unclustered SNMM of a binary outcome reads the normal reference, so near
   the floor it may still under-cover. It reads `experimental`. The probe showed a shortfall after the correction (0.912 of
   3,998 fits, 0.932 with the t; [probe/results.md](probe/results.md)), so these estimates set
   `curve_t_reference=True`. No calibration claim.
2. **Repeated splits.** Each split's curve is corrected before the median rule: the bias sits in each
   split's variance. The route is described as conservative.
3. **Dose nodes.** The correction applies and `largest_share` is reported. No calibration claim.
