# X77 plan: censored data for continuous price policies (rev 1)

Row X77 (cleverly-tmle `docs/roadmap.md`, section "X77. Censored data for continuous price
policies"). Code cited at cleverly-tmle main `709e2207`. Branch `claude/project-thread-hkp7cr`
in both repos.

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| Díaz, Williams, Hoffman and Schenck, "Non-parametric causal effects based on longitudinal modified treatment policies", arXiv 2006.01366v4 (6 Jul 2021), read first-hand in the cloud (arXiv was reachable on 2026-11-14) | Section 2, p. 6: `Z = (L_1, A_1, ..., L_tau, A_tau, Y)`, "`A_t` denotes a vector of intervention variables such as treatment and/or censoring status" | censoring is an intervention variable inside `A_t` |
| same | Section 3, after Theorem 1, p. 12: "Let `A_t = (A_{1,t}, A_{2,t})`, where `A_{1,t}` denotes the exposure at time t, and `A_{2,t}` is equal to one if the unit remains uncensored at time t + 1 ... Assume monotone loss-to-follow-up ... we can define `A^d_t = (d{A_{t,1}(A^d_{t-1,1}), H_t(A^d_{t-1,1})}, 1)`" | identification of the shifted, uncensored world by Theorem 1 with the censoring component set to one; Assumption 1 then also requires a positive probability of staying uncensored at every observed history (p. 11) |
| same | Section 3, Theorem 1 (2), p. 12; Section 4 Theorem 2 (EIF with `r_t = g^d_t / g_t`) | the sequential regression `m_t(a_t, h_t) = E[m_{t+1}(A^d_{t+1}, H_{t+1}) | A_t = a_t, H_t = h_t]` and the EIF `sum_t (prod_{k<=t} r_k)(m_{t+1}(A^d_{t+1}, H_{t+1}) - m_t(A_t, H_t)) + m_1(A^d_1, L_1) - theta` |
| same | Section 5.2 TMLE Steps 1 to 4, pp. 20-21; Section 5.3 SDR Steps 1 to 3 | the weights `omega_{s,i} = prod_{k<=s} r_hat_k`, the intercept fluctuation, and the SDR pseudo-outcome, unchanged by what `A_t` contains |
| same | Section 5.4, pp. 27-28 | the classifier density ratio on a stacked 2n dataset, cross-fitted by unit |
| same | Section 6, p. 29-30 | the applied example censors at hospital discharge and adjusts with SDR |
| R `lmtp` 1.5.4 (CRAN tarball, read first-hand) | `R/density_ratios.R`, `estimate_density_ratios` and `stack_data` | `lmtp` estimates the joint ratio of `(A_t, C_t)` in one classifier: the stacked shifted half sets `C_t = 1`, training rows are observed at `t - 1` and at risk, and the ratio is `pred * obs_t * at_risk * followed / (1 - pred)` |

The JASA 118(542) locators of the two Section 3 and Section 5.4 passages are requested from the
local research thread (`rows/X77/sources.md`, via the coordinator). guide/science.md maps
published Section 5 to arXiv Section 4 for this paper, so arXiv locators are not reused as
published ones; the plan cites arXiv v4 until the mapping lands. Nothing here depends on text
that appears only in the published version.

## 1. Scope

**What ships.** Supported censored fits of the continuous-node modified treatment policies of
`LTMLE` and `SDR` on the classifier ratio route, cross-fitted, end-of-study outcome, with a
learned censoring factor. Evidence: a new registered study `mtp-pricing-censored` on law P with
a censoring draw after each price node (law P-C), one calibration cell per engine at three
nodes, a censoring-necessity pair per engine, and support rows `G39.ltmle.tau3_cross_fitted_censored`
and `G39.sdr.tau3_cross_fitted_censored` with `missing=("censoring",)`. A support case in
`tests/studies/support_cases.py`. Fast-tier exact-law witnesses for the censored continuous
classifier route on both engines.

**No new estimator code is expected.** A censored continuous-MTP fit already runs (smoke at
`709e2207`, section 3): the treatment factor of a continuous node is the ratio in the numerator
and the censoring factor sits in the bounded denominator. The row audits that path against the
theory (section 2), pins it with exact-law witnesses, and registers it. If the audit or a witness
finds a defect, the fix lands in this row (guide/science.md, "Defects found along the way").

**What stays experimental (no refusal, the support label already says so).** In-sample censored
continuous-MTP fits, the density route with censoring, two- and five-node censored fits, the
revenue outcome with censoring, censored survival outcomes on a continuous node, and pooled
censoring (`hazard_pooling="pooled"`) on a continuous node. Each is a distinct support key the
study does not reach, so the support resolver keeps the experimental label with the nearest-row
reason it prints today. None is a well-posed composition that returns a different estimand, so no
refusal is added.

**Out of scope.** Non-monotone missingness (a unit returning after `C_t = 0`): the panel
convention already refuses it (`LongitudinalData` censoring is monotone). Informative censoring
beyond what `H_t` and `A_t` explain (Assumption 2 or 3 with the censoring component) is an
untestable condition, stated in the docs.

## 2. Theory

**Estimand.** `theta = E[Y(A^d)]` with `A^d_t = (d_t(A_{1,t}, H_t), 1)`: the mean outcome in a
world where the price follows the modified policy and nobody is lost to follow-up. Law P-C adds
`C_t` after `A_t` and changes no structural equation of `L`, `A` or `Y`, so `theta` on law P-C
equals law P's truth (`tests/studies/mtp_pricing_common.py` `TRUTHS`). The design test checks it
numerically (section 4, T5).

**Identification.** Theorem 1 with `A_t = (A_{1,t}, C_t)` and the censoring component set to one
(arXiv v4 p. 12), under Assumption 1 (positivity of both the shifted price and of staying
uncensored) and Assumption 2 or 3 read with `C_t` inside `A_t` (sequential randomization of
censoring given `(H_t, A_{1,t})`).

**Influence function.** Theorem 2's EIF with
`r_t(a_t, h_t) = g^d_t(a_t | h_t) / g_t(a_t | h_t)` for the joint node `a_t = (a_1, c)`. Since
`g_t(a_1, c | h) = g_{1,t}(a_1 | h) P(C_t = c | a_1, h)` and `g^d_t(a_1, c | h) = g^d_{1,t}(a_1 | h) 1{c = 1}`
(the post-intervention censoring component is degenerate at one), the chain rule gives

`r_t = [g^d_{1,t}(a_1 | h) / g_{1,t}(a_1 | h)] * 1{c = 1} / P(C_t = 1 | A_{1,t} = a_1, H_t = h)`,

evaluated at the **observed** price `a_1`. This is one standard step (the chain rule), so the
extension qualifies (guide/science.md, "Natural extensions"). `lmtp` estimates the same joint
ratio with one classifier; cleverly estimates its two factors separately. Both are consistent for
the same `r_t`; the product form changes the rate condition only by adding the censoring factor's
error to the ratio's error in Theorem 3's product-rate remainder.

**Code correspondence.** `sequential.py:300-305` documents `censoring[t][label]` as
`P(C_t = 1 | H_t, A_bar_t = a_bar_t)`, evaluated at the observed arm at a policy node. The
retention designs are built from `plan.values` (`sequential.py:1649-1652`), and at an MTP node
`values` holds the observed dose (`regimen.py:702-704`, `709-713`). The continuous node's treatment
factor is one in the denominator and its ratio is the numerator (`sequential.py:1525-1534`), and
`node_factors` multiplies the censoring factor into each node's denominator (`sdr.py:152-179`),
so the product of numerator over denominator is exactly the `r_t` above. The classifier trains
on the rows uncensored through `t - 1` (`fit_at`, `sequential.py:1430-1433`), which matches
`lmtp`'s training rows. The witnesses in section 4 pin each of these.

**Remainder.** Theorem 3's remainder is a sum over nodes of products of the ratio error and the
outcome-regression error. The censoring factor enters the ratio error multiplicatively. No reduced
regression on an estimated index is fitted: the censoring model and the classifier condition on
the full history `(H_t, A_t)`, and the outcome regressions on `(H_t, A_t)` among the uncensored.
**Linear-remainder verdict: not of the linear-remainder form** (guide/linear-remainder-audit.md:
no regression on `g_n` or `Qbar_n`). Intervals ship under the ordinary product-rate condition.

## 3. Code

Smoke at `709e2207` (scratch `x77/smoke2.py`): law P at `tau = 3`, n = 2,000, a censoring draw
of about 18% by node 3, `LTMLE` and `SDR` with five folds, the screened `QuadraticLogistic`
classifier and the declared outcome learners. Both run; every estimate reads `experimental`
with "Nearest row: G39.<engine>.tau3_cross_fitted (mtp-pricing), differing on missing". The
study learners `FinalOutcome`, `SplinePseudo` and `QuadraticLogistic` validate the design width
(`mtp_pricing_common.py:391-396`, `530-534`) and did not raise, so the history designs carry no
censoring column.

Changes:

1. `src/cleverly/_support_rows.py`: two rows in `_continuous_dose_rows` (`:712-860`):
   `G39.ltmle.tau3_cross_fitted_censored` and `G39.sdr.tau3_cross_fitted_censored`, with
   `evidence=["mtp-pricing-censored"]`, `regimens=("mtp",)`, `missing=("censoring",)`,
   `treatment=("continuous",) * 3`, `splitting=("cross_fitted",)`, `ratio="classifier"`, and the
   cells of section 5. Same key as the complete-data rows apart from `missing`, so the
   censoring axis is the only axis the new rows add. The row ids reuse the `G39` family, which
   avoids a collision with the ids that parallel rows are taking (X70 holds G60 to G63).
2. `src/cleverly/_support_rows.py`, the experimental notes of the censored continuous keys the
   study does not reach (section 1): no edit unless the resolver's nearest-row text then points
   at a censored row incorrectly; the support case checks the text.
3. No change to `sequential.py`, `sdr.py` or `regimen.py` unless a witness fails.

## 4. Tests (fast tier)

Exact-law witnesses, built on `tests/discrete_law_longitudinal_mtp.py`, whose mixed-node law
already has a censored design (`MIXED_DESIGNS`, `:474-520`) and whose `LTMLE` censored fit is
exact (`tests/unit/test_longitudinal_mixed_node.py:201-202`). What is missing today: `SDR` at a
censored design (the SDR exact fits read only `"end"`, `test_longitudinal_mixed_node.py:1125-1180`),
and a pure continuous node (not mixed) on the classifier route with censoring.

- T1. `SDR` on the censored mixed design equals the g-formula and its Gateaux derivative, in
  sample and cross-fitted with each fold the law (extend `_sdr_fit` with `design`).
- T2. A censored reading of the two-node continuous law on the classifier route, `LTMLE` and
  `SDR`: the censoring factor depends on the current dose (so the observed and the shifted dose
  give different retention), and the plans move the dose. Exact against the longhand g-formula
  under Theorem 1 with `C = 1`.
- T3. Mutation controls on T2, each moving the witness by more than 1e-4 (the threshold of the
  existing mixed-node mutations): (a) retention evaluated at the shifted dose instead of the
  observed one; (b) retention design without the current dose; (c) the censoring factor dropped
  from the SDR `node_factors` (`sdr.py:176-177`); (d) the classifier trained on every row
  instead of the rows uncensored through `t - 1`. Each must be nonzero at the truth: the law is
  chosen so the dose-dependent retention differs between observed and shifted doses on a cell of
  positive mass. The mutations follow the copy-and-restore rule (guide/environment.md, "Source
  mutations") and live as monkeypatched variants where possible.
- T4. The support case: a censored three-node cross-fitted classifier fit of each engine resolves
  to its new row and reads `supported`; the in-sample and density-route censored fits stay
  `experimental` with a nearest-row reason.
- T5. Design test of law P-C (`tests/unit/test_mtp_pricing_censored_design.py`): the censoring
  draw leaves `W1, L, A, Y` bit for bit equal to law P's on the same seed (it draws from its own
  stream after the complete record); the IPCW mean of `Y` under the natural course with the true
  retention on 10^6 draws matches `TRUTHS` within 4 Monte Carlo SE; the retention bounds
  (minimum per-node retention, minimum cumulative retention) are as declared; the pass
  probabilities and control power of section 5 computed by code; the declared tail size read.

## 5. Study `mtp-pricing-censored`

**Law P-C.** Law P at `tau = 3` (`tests/studies/mtp_pricing_common.py`) and, after each `A_t`,

`C_t ~ Bernoulli(expit(alpha + 0.5 W1 + 0.8 L_t - 0.6 (A_t - c_t)))`, monotone: after `C_t = 0`
every later `L, A, C, Y, R` is missing.

Retention rises with engagement and falls with the price gap, so the units who stay are the more
likely buyers: censoring is informative given the history, and a fit that ignores it is biased
upward wherever the outcome model is wrong. `alpha = 2.8` (provisional, fixed at the declaration): a 60-replication pilot at n = 2,000
(scratch `x77/necessity_pilot.py`) read 13.6% censored by node 3; with the wrong outcome GLM the
prior-censoring control's bias was 0.57 SD (`LTMLE`) and 0.72 SD (`SDR`) against 0.09 and 0.04 SD
for the learned factor (at `alpha = 2.2`, 22% censored: 0.79 and 1.01 SD against 0.16 and 0.12).
Per-node retention is at least expit(2.8 - 1.25 - 1.2) = 0.59 on the support; the censoring draw uses a named seed stream of its own so law P's
columns are unchanged. The censoring model is correctly specified by a main-terms logistic
regression on the node's history design (the logit is linear in `W1`, `L_t` and `A_t`).

**Engines and settings.** `LTMLE` and `SDR`, five folds (as the complete-data siblings
`crossfit_*_learned_classifier_tau3`), `ratio="classifier"` with the screened classifier of
`tau = 3` (`SCREENED_CLASSIFIER[3]`, `QuadraticLogistic`), the declared outcome learners
(`FinalOutcome`, `SplinePseudo`), `censoring_learner = LogisticRegression(C=1e6, max_iter=2000)`,
`g_bounds = (0.001, 1.0)`, plans `natural_prices` and `price_up` (`price_down` at three nodes is
below the tail size at n = 5,000 on complete data, `canonical_mtp_pricing.py` docstring, so it is
left out rather than run below the rule). The cells change exactly one thing against their
complete-data siblings, the censoring, so a regression against those rows reads as the
censoring's cost.

**Primary scenarios** (truth tests and the comparator's subject): `censored_ltmle_tau3` and
`censored_sdr_tau3` on the same draws (`scenario_seed_owners`), 1,000 replications at the study n,
estimands `ey_regimen[natural_prices]`, `ey_regimen[price_up]` and
`ate_regimen[price_up vs natural_prices]`. As `mtp-pricing`'s primary: `n_folds = 1`, the exact
treatment ratio (`OracleRatio`), the primary learners (`QuasiBinomialGLM` at the last node, least
squares elsewhere, the `LTMLE` submodel bound `PRIMARY_ALPHA`), plus the learned logistic censoring
factor. Bias interval, coverage floor and SE screen as there. These rows read the censored
recursion with the ratio held exact, so a red primary row isolates the censoring path. The
support rows cite the property cells, which carry the cross-fitted learned-classifier
configuration they license, as the complete-data `G39` cross-fitted rows do.

**Property families.**

| family | cells | target failure | size |
| --- | --- | --- | --- |
| `interval_calibration` | `censored_crossfit_ltmle_tau3`, `censored_crossfit_sdr_tau3`, each with the derived `noise_control` and `shrunken_se_control` | an interval that is miscalibrated under censoring; each control must fail the SE-ratio band | R by the arm-pooled rule over the two positives (guide/studies.md, "Sizing"), from a 400-draw pilot per arm; expected 2,800 to 3,600 |
| `censoring_necessity` | per engine, `up_tau3__learned_censoring` (positive) against `up_tau3__prior_censoring_control`: wrong outcome GLM (`WrongOutcome`) at every node, learned classifier, and a censoring factor from `DummyClassifier(strategy="prior")` | the censoring factor not reaching the weights. With a wrong outcome model, only the weights correct for the informative dropout; a constant per-node factor is what a fit assuming non-informative censoring uses | 1,000 replications at the study n; displacement threshold 0.10 SD as `mtp-pricing`'s `NECESSITY_DISPLACEMENT`; control power at least 0.90 computed from the pilot before the declaration |

The positives of `censoring_necessity` are also double-robustness evidence under censoring (wrong
outcome, correct ratio and censoring): their bias clause gates.

**Size n.** The tail-size rule: a Wald reading gates only at `n >= 2 n_kappa`. On complete law P
at three nodes, `n_kappa` is 312 for `ey[price_up]` and 454 for `ate[price_up]`
(`tests/diagnostics/fix5_heavy_ratios/law_p_moments.csv`). Censoring multiplies the weights by
`1 / prod P(C = 1)`, which raises the kurtosis. The row computes `n_kappa` on law P-C before the
declaration by extending `tests/studies/mtp_tail_size_common.py:law_p_moments` and the own curve
of `tests/studies/mtp_pricing_own_curve.py` with the known retention factor (the curve's weights
times `C_t / pi_t`, terms after censoring zero), at the same draws and the 99% chunk-bootstrap
upper bound. The study n is `max(2,000, gated_size(n_kappa))` over the gated quantities, one n for
every row (guide/studies.md, "Primaries").

**Pass probability.** Computed in the design test from the pilot: each calibration positive's
SE-ratio band pass at the declared R, and the family product at least 0.95; the primary coverage
floor pass at 1,000 replications.

**Red-cell reading (declared before any run).** As `mtp-pricing`: publication policy `reporting`
with gated verdicts read by code. A red calibration positive is a defect suspect unless the
finite-sample route holds (its 99% SE-ratio interval contains 1, its coverage interval contains
0.95, and a paired-arm diagnosis on fresh seeds against the complete-data sibling finds no defect);
then it reports under a named owner. A control that does not fail is a red of the study, and the
cell it guards loses its claim until the control is repaired under a fresh declaration. No
replicate count, law, learner, margin or seed moves after a verdict.

**Comparator.** R `lmtp` 1.5.4, pending (`pending_reference=`), a local-queue item after the
merge. Primary rows read the exact treatment ratio as `mtp-pricing`'s primary does
(`OracleRatio`) and a learned censoring factor, and write the per-node ratio column
`ratio__<plan>__<node> = r_t * C_t / pi_hat_t` beside the sample so the existing adapters
(`tests/canonical/lmtp_mtp_adapter.R`, `lmtp_sdr_adapter.R`) get the full joint ratio and the
`cens` columns, an exactness witness. The adapter change and the R run never block the merge.

**Budget.** About 0.5 s per cross-fitted fit at n = 2,000 on one core (pilot: 240 fits in 32 s on 4 cores). Primary 2 x 1,000 fits (in
sample, faster); calibration about 2 x 3,200; necessity 2 x 2 x 1,000; pilots about 3,200: about
16,000 fits, roughly 5 to 8 CPU-hours at n = 2,000, more if the tail size moves n. The tail-size
Monte Carlo is about 2 to 4 CPU-hours. A cloud runner suffices; the local queue if it is free and
faster.

## 6. Docs

- `docs/roadmap.md`: X77 leaves the open table (`:93`), the tier-3 list (`:72`) and its section
  (`:1554-1567`); it joins the delivered-items page.
- `docs/technical-reference/method-evidence/`: a new page `mtp-pricing-censored.md` with the
  generated blocks, and the evidence index (`docs/technical-reference/evidence.md`) row for
  continuous MTPs (censoring now covered on the classifier route, cross-fitted, three nodes).
- `docs/technical-reference/longitudinal-tmle.md` (the continuous-policy section): censoring
  with a continuous policy, the joint ratio factorization, and the support scope. Reader pages
  (`docs/user-guide/longitudinal.md`, the pricing tutorial `docs/examples/`) only if they state
  that censored price policies are experimental; grep for it.
- `tests/studies/evidence/descriptions.py`: every new scenario, estimand, family and cell.
- Prose ledger refresh (`python -m tests.prose`, `--update`, judged findings).

## 7. Order of work and dependencies

1. Plans PR: this plan, the review, TRACKER. 2. Witnesses T1 to T3 (and any defect fix). 3. Law
P-C, the alpha pilot, the tail size, the declaration, the design test T5, the support rows
(pending until the run), the descriptions. 4. Study design review (step-prompts section 7).
5. Smoke, pilot, sizing, runner brief, run. 6. Register, docs, support case T4, implementation
review, PR, merge. 7. Comparator adapter and local R run in a later PR.

Fix-9 PR 4 adds step features to the classifier's stacked design; it will regenerate this study
with `mtp-pricing` (agreed with the Fix-9 thread 2026-11-14). X77 runs now on the current
classifier route and does not wait.

## 8. Open questions

1. New study or new cells in `mtp-pricing`? Recommended: a new study. Adding cells to
   `mtp-pricing` would regenerate a 1,000 x n = 5,000 primary and its R comparator for no gain,
   and the roadmap's "a censoring draw on the `mtp-pricing` law" is met by law P-C reusing law P.
2. Learned censoring factor beside the classifier, or the `lmtp` joint classifier? Recommended:
   the shipped separate factor, which is what users fit and what the roadmap names; both target
   the same `r_t`.
3. Register in-sample censored fits too? Recommended: no. The shipped default is cross-fitted
   (`n_folds=10`), the complete-data in-sample rows rest on the oracle primary, and an in-sample
   learned-classifier censored cell would add a key few users reach. They stay experimental.
