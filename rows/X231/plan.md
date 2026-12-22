# X231 plan: SNMM intervals near the information floor

Rev 1, 2026-12-22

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
of a root chi-squared on 5 df). The nuisances play no part, which is why the audit saw it with
correct nuisance classes.

**Ships.**

1. The leverage correction of section 2 in every SNMM influence curve that an estimate reports.
2. The limiting cell in `structural_diagnostics`, and a `PositivityWarning` at the fit that names
   the cell, its rows, and the estimates that rest on it.
3. A registered study, `snmm-near-floor`, and the docs.

**Unchanged.** `CELL_INFORMATION_FLOOR` (5), every identification and training-fold refusal, the
interval scale, the Satterthwaite degrees of freedom, the support keys. The learner-rate sentence of
the support reason stays.

**Rejected.**

- *A warning alone.* The interval would stay wrong for a known, derivable reason.
- *A higher floor.* It refuses fits the correction calibrates.
- *The jackknife power (I - M)^-1.* Conservative by design: 0.956 to 0.959 in the pilot.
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

*Correction.* `IC*_i = (I - M_i)^{-1/2} IC^_i`. It is unbiased when `V_i = M_i V` (each unit's
variance is proportional to its information, the homoskedastic case), since then the bracket is
`(I - M_i) V_i` and `M_i V = V M_i'`. In general it removes the leading term.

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

*Other functionals.* `mu_0`, levels and contrasts are linear in the psi curve plus their own terms
(`S:720-734`, `S:770-789`). They read `IC*` in place of `IC^`; their own terms do not change.

## 3. Code

| where | change |
| --- | --- |
| `S:709-752` `_Solution`, `_solve` | add `reported_curve`, the corrected curve; `psi_curve` stays the pure one. `_solve` takes the cluster codes |
| new `_leverage_root` beside `_scores` | unclustered: `I - H_i` with `H_i = D_i G^-1 A_i'/n` (T x T) is upper triangular, so its inverse root comes from the triangular square-root recurrence, vectorized over units. Then `IC*_i = G^-1 A_i'(I - H_i)^{-1/2} r_i`, which equals the P x P form (checked to 2e-13, `pilot/p2.py`). Clustered: the P x P form with a batched Denman-Beavers iteration. Never an eigendecomposition: `M_i` near 0 is close to defective |
| exact zeros | the df rule counts rows whose curve is exactly 0 (`influence.py` `_carrying_curve`). Correct the residuals, then apply the same `solve` as `S:747`, so a zero stays an exact zero |
| `S:720-734`, `S:770-789`, `S:2619-2690` | the reference mean, levels, contrasts and blips read `reported_curve` |
| `StructuralRepeat.psi_curve`, `StructuralNestedMeanResult.psi_curve` (`S:1019`, `S:3789`) | stay the pure curve; `_median_coefficients` (`S:1124-1156`) reads the draws' `psi_curve`, not `estimate.influence_curve`. The docstrings say which is which |
| `S:955-1016` `StructuralDiagnostics` | add `limiting_cell`: per discrete node with a cell table, the information `k_eff`, the cell text, the level and reference, the rows at the thinner level, and a mapping from estimate name to the share of its variance that those rows hold; and `largest_share`, the largest eigenvalue of any `M_i` per node. `_combined_diagnostics` (`S:1093`) keeps the draw with the largest shares |
| new `_warn_thin_cell` beside `S:3656` | when `k_eff < THIN_CELL_INFORMATION = 10`, one `PositivityWarning` (text below). `_cell_measure` already returns the cell and level (`S:3204`) |
| `S:2597-2617` `_check_positivity` | refuse a unit whose `M_i` has an eigenvalue above `1 - 1e-8`, with the text "one row (cluster) alone identifies the blip at node t" |
| `_record_summary.py`, `_structural_summary.py`, `_structural_memory.py` | print the limiting cell; count the new arrays |

Warning text: "at node 2 (A2), only 6 rows with A1 = 1 take level 0, about 6.0 rows' worth of
information. These estimates rest on them for more than half of their variance: blip[A1:1:intercept],
blip[A2:1:A1]. Their intervals carry a small-sample correction, but a few rows decide them and the
learners see few examples there. Check positivity on those rows, or drop the feature."

The threshold 10 is twice the floor. It is the lowest band edge at which the uncorrected interval
of the committed cell-floor study covered 0.95 on average (0.9511, `glm_k10`, [10, 20)). It decides a
message only. The affected estimates are found from the curve, so the earlier blip is named when,
and only when, the later cell reaches it: with A2 = 0 rare at A1 = 1 the first blip is affected and
the regimen contrast is not; with A2 = 1 rare it is the reverse (pilot).

## 4. Tests

- Exact algebra: `sum M_i = I`; eigenvalues in [0, 1]; the T x T and P x P forms agree; the root
  squared inverts `I - M_i`.
- Unbiasedness, no simulation: on a fixed design with `V_i = M_i V`, the expected corrected variance
  equals V to 1e-12, and the uncorrected one is `(1 - 1/K) V` on a K-row saturated cell.
- One node, one binary treatment, no covariates, in sample: the corrected variance equals the HC2
  variance of the least-squares slope, computed from the hat matrix in the test.
- Mutations that must fail: no correction; M_i transposed; the later node's leverage dropped (the
  first blip on the rare-A2 = 0 law sees it, a one-node law cannot); a row matrix in place of the
  cluster's.
- W2 (EconML covariance) and W3 (derivative in the weights) read `psi_curve`, and stay exact.
- `contrast()` of blips equals the reported regimen contrast; `covariance()` diagonal equals the
  reported variances; bands and `check_model` read the corrected curves.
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
  ratio lies inside [0.93, 1.07]. `bands`: the cell-floor rule (exact 99% interval inside
  [0.92, 0.98]) and the same SE-ratio gate.
- **Mutation, paired on the same fits.** The uncorrected curve must fail the coverage gate in
  `rare0`, `rare1` and `r04b`.
- **Dense guard.** The corrected width over the uncorrected is below 1.005 on average, and no dense
  fit warns.
- **Reported apart from coverage.** Attempts; refusals by kind (missing level, floor, training
  fold, learner separation); warnings; issuance, with the tail mass P(K >= 6); each with its Monte
  Carlo error.
- **Size.** At true coverage 0.947, R = 30,000 kept fits put the 99% interval above 0.94 with
  probability above 0.995 per target; the uncorrected 0.932 passes with probability below 1e-6. The
  design test computes the joint pass probability, which must reach 0.90. Pilot rate: about 14 fits a
  second on 4 cores. `rare1` loses about 60% of attempts to learner separation, so it needs about
  75,000 attempts. Budget: about 15 CPU-hours for the first four cells, about 10 for `bands`.
- **Red reading.** A coverage red with a passing SE ratio points at the reference df or the skew
  term; a red SE ratio points at the correction or at nuisance error. Neither moves a threshold.
- **Comparator.** None: EconML ships the uncorrected sandwich. The in-sample one-node HC2 identity
  of section 4 is the independent check of the changed term.

**Registered studies on the changed path.**

| study | call | reason |
| --- | --- | --- |
| `structural-nested-mean`, `structural-nested-mean-repeated` | stands | the variance rises by about P/n (under 0.5% at n = 2,000), and by about P/200 on the 200-cluster law; SE ratios read 0.947 to 1.046 |
| `snmm_cell_floor`, `snmm_few_folds` (decision studies) | stands | on one-split arms thin-cell coverage rises toward 0.95. The risk is over-coverage on `spline_k2_r11`, which already reads 0.972 (99% upper end 0.977) in [10, 20), and a 3% to 4% wider SE could push that upper end past the study's 0.98. The probe before the ledger row reads that arm on its three highest cells (r04, complement and product, n = 500), paired. A projected failure changes the call: the repeated route is then conservative, which its page already says, and open question 2 is decided on it |

Each gets its `recorded-before.md` row and note.

## 6. Plots and assessment

No new estimator, engine, target, option, result class, method, estimand or support-key value. Every
plot and every refutation, validation and sensitivity answer is unchanged: they read the estimate's
interval, or refit through the same path. `check_model` reads the corrected structural curve. Only
the summary and `structural_diagnostics` gain a line, and the summary snapshot tests move.

## 7. Docs

`structural-dynamic-effects.md` ("Influence curves", "Checks before fitting", "After fitting",
"Validation"; state that the older studies' tolerance was [0.92, 0.98] and is not evidence of
nominal coverage, and what the new gate is); the method-evidence page and grid row of the new study;
`evidence.md`; `longitudinal-estimators.md`; the G42 `limits` in `_support_rows.py` (measured
near-floor coverage, and that a warning names thin cells); the class docstring (`positivity_margin`,
Notes); `recorded-before.md`; changelog of the next release. Run `python -m tests.docs_impact`.

## 8. Order of work

1. Correction, its algebra tests and mutations. 2. Diagnostics, warning, summary, memory. 3. The
paired probe of section 5 and the ledger rows. 4. Implementation review. 5. Study declaration,
design review, run, registration. 6. Docs review. 7. PR, held until the coordinator says the 0.2.12
release PR is in. The change does not differ by interpreter; no `full-ci` label.

X151's screen lists X231 as moving `structural-nested-mean*` if intervals change. Section 5 answers
it: they stand.

## 9. Open questions

1. **Binary outcomes.** An unclustered SNMM of a binary outcome reads the normal reference, not the
   skew-t (`influence.py`, `effective_df`), so near the floor it would still under-cover. No G42 row
   covers a binary outcome, so it reads `experimental`. Recommended: set `curve_t_reference=True`
   for these estimates in this row, after a probe confirms the shortfall, and check that the bands
   still form (`has_t_reference` reads `reference_df` only).
2. **Repeated splits.** Each split's curve is corrected before the median rule. Recommended: yes;
   the bias is a property of each split's variance.
3. **Dose nodes.** The correction applies; no study measures a dose node under weak positivity, and
   the docs say so already. Recommended: apply it, add `largest_share` to the diagnostics, no claim.
