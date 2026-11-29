# X7 plan review (rev 2)

**Verdict: amend then implement.**

Plan read at plans `main` 968b8abe (`rows/X7/plan.md` rev 2; `git diff 968b8abe -- rows/X7 guide` is empty).
Code read at cleverly-tmle 305c37c. Sources: `rows/X7/sources.md`, the `txshift` 0.4.0 source at
`/tmp/claude-0/x7src/txshift/src`.

Counts: **3 blockers, 8 majors, 7 minors, 3 nits.**

The core theory holds. That covers the two-phase EIF, the general-V extension through Rose and van
der Laan (2011) §3.2.1, the iterated sampling tilt, refitting pass 2 at 1/π*, the product remainder,
the case-control stratified variance in expectation, the matched-design weights and the design I
prevalence term. The linear-remainder check passes. The problems are in the plan's scope and
integration and in its evidence. The recovery D^F = IC / w̃ is claimed for configurations where it
is false. The result object pairs n-row curves with an n2-row `CausalData`. Fit-level artefacts are
left stale. The tilt is rank-deficient on the default estimand set. Several study controls cannot
show their declared failure.

Scratch scripts cited below are in `/tmp/claude-0/x7review/` (`share.py`, `cc.py`, `tb2.py`,
`band.py`). Each was run as `/home/user/cleverly-tmle/.venv/bin/python <script>`.

## Verified plan claims

| claim | verdict |
| --- | --- |
| Two-phase EIF $D = \frac{C}{\pi_0}D^F - (\frac{C}{\pi_0}-1)G_0$, nonzero on $C=0$ rows where it equals $G_0$ (Hejazi §2.3 Eq. 3; Rose & vdL 2011 §3.2.1 p. 6) | correct; matches sources.md §1, §2 |
| EIF is the same with π known or unknown | correct conclusion (the EIF is orthogonal to the CAR tangent space); the "locally saturated" wording is wrong for known π (nit 3) |
| Extension to general $V \subseteq X$ and other estimands is standard | correct for V (Rose & vdL 2011 §3 p. 3, §3.2.1 p. 6). For "every estimand", see B1 |
| Iterating the tilt is required; one logistic step with $\pi_n$ in the covariate solves the score at $\pi_n$ | correct (sources.md §1 [derivation]; Rose & vdL 2011 p. 6; supplement S2) |
| Constant direction gives $\sum C/\pi^* = n$, so Hájek-normalised 1/π* weights equal $(n_2/n)\,C/\pi^*$ | correct |
| Pass 2 with π* in fits, fluctuation and plug-in makes the C1 parts cancel | correct |
| $P_n \mathrm{IF} = 0$ up to targeting tolerance | correct; the displayed factor $n_2/n$ is wrong (nit 1). Holds only where the pass-2 curve is $\tilde w^* D^{F*}$ with mean zero (B1) |
| Recovery $D^F_i = \mathrm{IC}_i/\tilde w_i$ (`influence.py:3348-3406`) | true for `counterfactual_means` (`w * (...)`, line 3395) and for the 7 binary estimands tested in `test_weighted_estimand.py:28,110`. False for some configurations (B1) |
| Stratum embedding keeps the identity | correct: `subset` renormalises (`causal_data.py:1610-1632`) and `embed_stratum_curve` scales by n/n_s (`_strata.py:63-72`), so IC/w̃ = 1(S=s) D_s / P_{n,w}(S=s) |
| One pass suffices (G_n from pass 1) | correct: the difference enters as π error × (D^F(P*) − D^F(P^(1))), and both are O_P(r_n) |
| Remainder $E_0[\frac{\pi_0-\pi^*}{\pi^*}(G^*_0-G_n)]$ | correct sign and form against S4 |
| Linear-remainder check: no nuisance regressed on an estimated index | **passes** the guide's test: G_n regresses a pseudo-outcome on observed V, π_n regresses C on V, and nothing conditions on $(index_n, index_0)$ |
| i.i.d.-row case-control variance exceeds the stratified one by $q_0^2m_1^2/n_1+(1-q_0)^2m_0^2/n_0$ | correct in expectation |
| Stratified variance equals the set-curve variance | correct **in expectation only**; not an in-sample identity (minor 2) |
| Matched weights $\bar q_0(m) = q_0 q_0(0\mid m)/q_0(1\mid m)$ | correct: $P(m\mid 1)\,\bar q_0(m) = (1-q_0)P(m\mid 0)$ |
| Matched variance = cluster variance over sets | correct (`cluster.py:161-165`) |
| $\partial_\psi P_0 D_{q_0} = -1$ and $a_0 = m_1 - m_0$ (design I) | correct for arm means, ATE and ATT. Not for MSM coefficients (−M). Design II: see M7 |
| `bootstrap.py:30-37` never re-derives weights | correct |
| Anchors `study.py:534, 772, 7914`; `tmle.py:1956, 7316, 8148-8165`; `validate.py:138, 616` (inside `check_covariates` at 586); `causal_data.py:432-436, 1608-1645, 2259` (inside `to_frame` at 2235); `influence.py:725, 2752`; `cluster.py:95, 135-165`; `base.py:853, 961, 1049`; `_support.py:568`; `_summary/_data.py:187`; `iterative.py:660-720` | all open and say what the plan says |
| `data.with_weights(...)` | **does not exist** on `CausalData` (minor 4) |
| Source locators (Hejazi §§2.1, 2.3, 3.1, 3.2.2-3.3, 4, S2, S4; Rose & vdL 2011 pp. 3-6; vdL 2008 pp. 1-5, 10, 15-16, 26, 29, 39-40; Rose & vdL 2008 pp. 6, 9) | match sources.md. Exceptions: "Hejazi Figure 1" (S1 table) is not in sources.md, and the txshift tolerance is misquoted (minor 3) |
| txshift: Hájek weights, G by HAL/GLM among C=1, `C ~ -1 + offset(logit) + G/g`, max 10 steps | correct (`eifs.R:57, 205-240`; `tmle_txshift.R:77, 103`) |

## Findings

### B1 (blocker). "Every estimand the weighted point TMLE reports" includes configurations where IC ≠ w̃·D_{P_w}

**Evidence.** The recovery D^F = IC / w̃ and the final variance Var_n(IF)/n assume that each
reported curve is the globally normalised weight times a mean-zero tilted-law curve. Several shipped
configurations break that:

- `cv_evaluation=True` (fold-evaluated CV-TMLE). The weights are renormalised inside each fold
  (`tmle.py:7316-7335`, "Multiplying a fold by n / (V * sum(w_fold))"). The variance is
  `_second_moment_over_n_squared` (`tmle.py:4243`). Dividing by the global w̃ returns neither D^F
  nor the right centring.
- `repeats > 1`. The report is a median over draws, which is "no draw's report"
  (`base.py:874-876`). Its curve is not the curve of the reported ψ.
- A learned rule with several splits. The reported value is the mean over splits, with a split-level
  variance rule (`tmle.py:4225-4245`).
- The cross-fitted natural-course mean declares `covariance_rule="second_moment"`
  (`tmle.py:7919`). The rebuild through `make_estimate(..., n=n)` drops non-default rules unless they
  are carried.
- The point TMLE also reports MSM coefficients, IPSI, policies, MTPs, effect modification and
  `conditional_form="known_score"`. Only the 7 binary estimands have the identity tested in sample
  under weights (`test_weighted_estimand.py:28, 110-113`). T-A4 extends only that file.

**Remediation.** Add an explicit admitted list to Section 1 for Part A and Part B. Name the families
and the options (`cross_fit` in/out, `cv_evaluation=False`, `repeats=1`, no learned rule unless
tested). Refuse the rest with `implementation_gap` X7 before any learner runs. Make T-A4 a
parametrised oracle-nuisance identity test (IC/w̃ against the longhand tilted-law curve) for every
admitted family, both in sample and cross-fitted. The Gateaux files (`test_influence_gateaux_shift.py`,
`test_influence_gateaux_learned_rule_weighted.py`) are models for it. Carry `covariance_rule`,
`scale`, `log_psi`, `bounds` and `rule_widened` through the rebuild, as `embedded` does.

### B2 (blocker). The result pairs n-row curves with an n2-row `CausalData`

**Evidence.** Plan §3 "Data": `CausalData.n` stays n2. The rebuilt estimates carry the cohort curve
of length n (§2.1 step 5). Consumers check curve or score length against `data.n`:
`validation/refute.py:1334, 1405`, `study.py:6366`, `effect_curves.py:1910`,
`_curve_assessment.py:1135`. `inference/multiplier.py:1085` checks that curve lengths agree. Plots
pair estimates with `result.data` (`plotting/_diagnostics.py:1852-1856` reads `result.data.cluster`).
`covariance()`, `contrast()` and `ratio()` pass `self.data.cluster` (`base.py:910, 1046, 1133`). Section 6
nevertheless marks "every plot that reads ... the curve" as supported.

**Remediation.** Decide what `result.data` is for a two-phase fit and state it. Option (a): a
cohort-level `CausalData` of n rows that holds C and V, with phase-2 columns masked. Option (b): the
phase-2 data, with curves kept at n only inside `extra["two_phase"]` and the reported estimates on a
declared unit. Then list every reader of `result.data.n`, `.weights` and `.cluster` that the choice
moves. Put a plot-matrix and sweep test on each, so a misalignment fails loudly.

### B3 (blocker). Fit-level inference artefacts from pass 2 stay stale

**Evidence.** A default weighted binary fit reports 7 estimands and stores simultaneous bands. The
script `band.py` prints `['atc', 'ate', 'att', 'ey0', 'ey1', 'or', 'rr']` and `simultaneous: True`.
Bands are built from the pass-2 curves at fit time (`tmle.py:3445, 3903-3958`). The plan rebuilds
only the `ParameterEstimate`s, so `result.simultaneous` would publish bands from the
fixed-weight n2 curve. The in-fit bootstrap (`TMLE(n_bootstrap=...)`, `tmle.py:3960-3970`) would
resample phase-2 rows with π fixed. That is exactly what the Section 1 bootstrap refusal says is
wrong, but the refusal names only the full-refit bootstrap.

**Remediation.** Either recompute `simultaneous` from the augmented curves, or refuse
`simultaneous=True` with more than one estimand. Refuse `n_bootstrap > 0` explicitly. Add a test
that the two-phase result's band reads the augmented covariance, or that the fit refuses.

### M1 (major). Cross-fitting uses two fold partitions

**Evidence.** Plan §3 "Engine" fits `sampling_learner` and `phase_one_learner` on folds over all n,
stratified by C. Passes 1 and 2 instead draw their own folds on n2 rows. The cross-fitting argument
that replaces Donsker (Hejazi C6, sources.md §1) needs every nuisance evaluated on fold k to be
trained off fold k. With two partitions, D(P̂) on a cohort fold depends on that fold through Q̂ and ĝ.
`TMLE` accepts frozen folds (`_frozen_folds`, `tmle.py:1491, 2999-3091`).

**Remediation.** Draw one cohort partition stratified by C. Pass its restriction to phase 2 into
both passes as frozen folds, and use the same partition for π_n and G_n. Add a test that every
nuisance shares the fold of each row.

### M2 (major). Units sampled with certainty (π = 1) are not handled

**Evidence.** The S1 ATE family samples every case (C = 1 when Y = 1, plan §5). Declared π = 1 has
an infinite logit in the tilt (§2.1 step 3). The "correct logistic" arm of C on (W1, Y) has
quasi-complete separation (every Y = 1 row has C = 1), so it is not a correct parametric model. Any
upper bound would also shift the declared design. txshift clips (`bound_precision`, `eifs.R:229`).
The plan says nothing about π = 1.

**Remediation.** Treat rows with declared or structural π = 1 as a certainty stratum. They get
C/π − 1 = 0, they are excluded from the tilt likelihood, and they are excluded from
`sampling_bounds`. In S1, make the correct parametric arm π = 1{Y=1} + 1{Y=0}·expit(α + βW1),
fitted among controls. Refuse a fitted π at the upper bound on rows the user has not declared
certain, or report it. Add a unit witness: a case-cohort law with π = 1 on cases.

### M3 (major). The tilt is rank-deficient on the default estimand set

**Evidence.** The plan fits "one fit per reported parameter" and tilts on (1, G_{n,1..K})/π. The
reported curves are linearly dependent. In `band.py`, `max|IC_ate-(IC_ey1-IC_ey0)| = 0.0`, and the
singular values of the 7 centred curves are
`[1.00e+00 1.68e-01 2.44e-02 9.53e-05 9.30e-17 5.47e-17 2.07e-17]`, so the curves have rank 4. With
a linear G learner, the G columns inherit the exact collinearity, which makes the logistic Newton
Hessian singular. With a nonlinear learner they are nearly collinear. The contrasts that `contrast()`
and `ratio()` build later also need G to compose linearly.

**Remediation.** Fit G on a basis of the curves: the arm-mean curves, plus the ATT and ATC
denominators where needed. Build each reported G by the same linear map (delta-method coefficients
for ratios) that builds its D^F. Tilt on the basis only, with a rank check. Add a T-A2 test that
every reported parameter's equation holds when only the basis is tilted.

### M4 (major). The Section 6 table does not match the shipped entry points

**Evidence.** The plots in `test_plotting_result_matrix.py:79-90` are forest, curve, influence,
overlap, weights, balance, learners, calibration, repeats and bootstrap. Section 6 names "effect"
and "support", which are not plots. It omits curve, balance, learners, calibration, repeats and
bootstrap. The sweep rows in `_capability_sweep_support.py:3160-3173` are nuisance_models,
score_equations, support, refute, truncation_curve, contour, elements, omitted_confounding,
robustness_value, evalue, benchmark, missingness, tipping_gamma and marginal_bounds. Section 6 omits
truncation_curve (a g_bounds refit), the four omitted-variable rows, benchmark, score_equations and
nuisance_models. The refutations in `validation/refute.py` also include plasmode,
simulated_outcome, negative_control_outcome, bootstrap_stability and bootstrap_measurement_error,
which are omitted.

The refits that are listed are underspecified:

- **Subset.** The subset refutation must drop cohort units, not only phase-2 rows. Dropping only
  phase-2 rows biases π.
- **Dummy outcome and generated outcomes.** When Y ∈ V, these must regenerate the outcome on all n
  rows, or keep the original Y in V as a sampling variable.

**Remediation.** Rewrite Section 6 row by row against `PLOTS`, `OTHER_INPUTS`, the sweep row names
and the refuter names. Each row gets a test, or a refusal code with its text and X7, or an
"unchanged" with its reason. State the cohort-level semantics of each refit.

### M5 (major). S1 controls cannot all show their declared failures, and none is powered

**Evidence.**

1. **Reweighted control under declared π.** With π known, the reweighted (IPCW) TMLE has IC
   (C/π0)D^F and a consistent variance (sources.md §2, Rose & vdL 2011 p. 5). Its SE ratio is about
   1, not "above 1". The declared π shows only inefficiency.
2. **Mutation control.** "Augmented, sampling tilt removed" is pass 2 at π_n, which is the
   reweighted TMLE's point estimate. Its bias reading duplicates the reweighted control.
3. **No predicted magnitudes.** No control has a predicted magnitude or power. That covers the
   booster bias, the complete-case bias and the mutation bias. `guide/studies.md` ("Sizing", "Power
   cells") and the audit's rule ("a predicted term computed before the run") require one.
4. **Phase-2 shares are wrong.** The shares quoted ("about 45% and 40%" by n) are properties of the
   law, not of n. `share.py` on the shift law prints `P(Y=1)=0.415 P(C=1)=0.691 min pi=0.1907`.
   The case-cohort law gives about 0.15 + 0.85·0.25 = 0.36. A 69% phase 2 with π ≥ 0.19 leaves a
   small two-phase effect, so the booster control may not separate at n = 4,000.

**Remediation.** Relabel the declared-π reweighted arm as the efficiency comparison. Gate its
calibration as a passing control. Keep "conservative" for the logistic-π arm. Drop the duplicate
bias reading or say it is the same estimator. In the design test, compute each control's predicted
term from the exact law and its power at the declared R before the declaration, and choose
booster settings that make the reweighted bias detectable. Correct the shares.

### M6 (major). The S2 i.i.d.-row variance control can sit inside the calibration band

**Evidence.** On a case-control law of the plan's shape (`cc.py`: q0 = 0.108, n1 = 2,000), the
predicted SE ratio of the i.i.d.-row variance is 1.036 (J = 1) and 1.039 (J = 3) for the ATE, and
1.001 for the log RR. Both are inside [0.93, 1.07]. For ey1 it is 1.519 and 1.624. `cc.py` printed:

- `ate J=1 m1=0.484 m0=-0.0587 SEratio_iid=1.036`
- `ate J=3 ... SEratio_iid=1.039`
- `logrr J=1 ... SEratio_iid=1.001`
- `ey1 J=1 m1=1.106 m0=-0.1341 SEratio_iid=1.519`

The declared failure ("SE ratio above 1, overcoverage") is therefore not observable on the plan's
two targets.

**Remediation.** Use the arm means as the control's witness estimands. Compute the predicted excess
$q_0^2m_1^2/n_1 + (1-q_0)^2m_0^2/n_0$ by quadrature in the design test, and declare it before the
run.

### M7 (major). Part B estimand scope is unstated, and the design II prevalence term is ill-posed

**Evidence.**

- Part B (§1) names no admitted estimands. T-B3 asserts ∂ψ P0 D_q0 = −1 "for each shipped
  estimand", which fails for MSM coefficients (−M).
- Design II: cases get weight q0, and controls get q0·q0(0|m)/(q0(1|m)·J). So q0 is a common factor
  that the library's mean-one normalisation removes (`weighting.py:134-150`). The matched estimate
  depends only on {q0(1|m)}.
- Given that, `prevalence_se` has no first-order effect in design II: the per-set a0 has mean
  P0 D_q0 / q0 = 0. The uncertainty that does matter, in q0(1|m), is not covered by the Appendix
  result (sources.md §3), which concerns q0.

**Remediation.**

- List the Part B estimands, the same list as B1, and refuse the rest.
- Refuse `prevalence_se > 0` with a matched design (`invalid_declaration`, with text). In design
  II, take q0(1|m) as known and say so. Do not require `prevalence` for design II, or check it only
  for consistency.
- Restrict T-B3's −1 check to the admitted mean-type families.

### M8 (major). The docs page list is incomplete

**Evidence.** The grep finds X7, two-phase and case-cohort text that the plan does not touch:

- `docs/roadmap.md:76` (step list) and `docs/roadmap.md:158` (status row, "pending source read").
- `docs/roadmap.md:1052` ("which X7 holds").
- `docs/technical-reference/point-treatment-tmle.md:1678-1683` ("that is two-phase estimation (X7)",
  outside the "Weights, strata, and clusters" section at 512).
- The case-cohort readings at `point-treatment-tmle.md:1435-1468` and in `known_mechanism.py:28, 266`.

The new studies need rows in `docs/technical-reference/method-evidence/validation-grid.md`,
`docs/technical-reference/evidence.md` and `docs/technical-reference/index.md`. `docs/references.md`
already holds Hejazi et al. and van der Laan 2008 (2875-2880), so only the two Rose and van der Laan
papers are new.

**Remediation.** Add these pages to §7. Run `python -m tests.docs_impact` on the branch before the
docs review.

### Minor

1. **T-A1 tests a formula, not the code.** It compares a Gateaux EIF with "the reported curve
   formula at the true nuisances", and its mutation controls mutate that formula. Run
   `fit_two_phase` with oracle Q, g, π and G (the `tests/conftest.py` oracles plus oracle sampling)
   and compare the reported IF row by row. Apply the mutations to the code path, through a
   monkeypatched sign or mask.
2. **T-B2's in-sample identities are false.** On a generic sample (`tb2.py`, n1 = 50, J = 3) the
   output was `stratified=1.268321e-02 set(ddof1)=1.290895e-02 set(raw)=1.284391e-02` and
   `iid-strat=8.238728e-04` against the formula's `8.924216e-04`. The ddof factors and the in-sample
   case-to-control covariance break exactness. Test the expectation identity on an enumerable law.
   Test the in-sample decomposition
   Σ(IC−ĪC)² = Σ_y SS_y + Σ_y n_y(ĪC_y−ĪC)² with matching denominators.
3. **Locators.**
   - The txshift stopping rule is σ̂/(√n·max(10, log n)) (`tmle_txshift.R:150-151`), not
     σ̂/(√n log n), and the loop runs while `n_steps <= max_iter`.
   - "Hejazi Figure 1" is not in sources.md. Cite §4.
4. **Missing method.** `CausalData.with_weights` does not exist. Specify it, and say whether the
   pass weights carry `weights_estimated=True`, which changes the summary and the support key.
5. **Support key.** It should record the `sampling_learner` and `phase_one_learner` classes, since
   the studies measure a logistic and a shallow booster only (`_support.py:1340-1345` records the
   other learners).
6. **Compositions.** `treatment_probabilities=` (known mechanism, with its case-cohort "target"
   reading) beside a two-phase design is unaddressed. Support it with a witness or refuse it. Q4's
   "conservative under fixed-size sampling" has no read source; state it as not covered, or read
   Breslow and Wellner (2007) first.
7. **Study records.** S1 and S2 use two n per study, but `guide/studies.md` says "A study record
   holds one n for all rows". Make the n = 1,000 rows a separate record or reporting-only phase.
   Also name the per-arm fallback for 400-draw pilots ("Calibration budgets across arms").

### Nits

1. §2.1 step 5: $n^{-1}\sum C D^{F*}/\pi^* = P_{n_2}\mathrm{IC}^{(2)}$, not $(n_2/n)P_{n_2}\mathrm{IC}^{(2)}$.
2. S1 budget arithmetic double-counts families. Pass 1 *is* the reweighted control, so that arm costs
   nothing extra.
3. §2.1 "locally saturated": with π known the model is not saturated. The EIF is the same because it
   is orthogonal to the CAR tangent space.

## Open questions

- **Q1.** Agree: one pass. Both equations are solved, and the gap to txshift's loop is second order.
  S3 must state which Python variant it compares, and set its per-draw tolerance with that gap and
  the txshift tolerance (minor 3) in view.
- **Q2.** Support `weights=` beside two-phase as a chain-rule composition: divide by the π part of
  the normalisation only. Ship it experimental with a T-A4-style witness. Agree to refuse it for
  case-control.
- **Q3.** Keep the bootstrap refusals for both designs in this row, including the in-fit
  `n_bootstrap` (B3). No cell would measure a cohort-level or within-stratum bootstrap, and design
  II would need set resampling. X7 stays on the roadmap with the cluster design, the other
  estimators and the bootstrap as named parts.
- **Q4.** Document that the variance models phase 2 as Bernoulli sampling and that read sources do
  not cover fixed-size sampling without replacement. Drop the "conservative" claim unless a source
  is read (minor 6).
- **Q5.** Agree: the default regressor, with G_n's R² recorded in `extra["two_phase"]`. Fit G on the
  basis curves (M3).

## Remediation (plan rev 3)

| finding | adopted or rejected | section changed | note |
| --- | --- | --- | --- |
| B1 | adopted | 1 (admitted list, refusal rows), 4 (T-A4 parametrised per family), 3 (rule fields carried) | |
| B2 | adopted, option (a) | 3 ("Data", "Readers of the filled rows"), 6 | one cohort `CausalData` of n rows; phase-2-only columns filled on C = 0 rows, zero weights there; fill-invariance test T-A7 catches any reader of the fill values |
| B3 | adopted | 1, 3 (bands rebuilt), 4 (T-A10) | `n_bootstrap` refused |
| M1 | adopted | 2.1, 3, 4 (T-A9) | one cohort partition, frozen folds for every nuisance; the cohort data makes the passes run on all n rows anyway |
| M2 | adopted | 2.1 (certainty stratum), 1 (refusal), 4 (T-A8), 5 | |
| M3 | adopted | 2.1 steps 2-3, 4 (T-A2) | basis by pivoted QR; reported G by the exact linear map |
| M4 | adopted | 6 rewritten against `PLOTS`, sweep rows and refuters | subset drops cohort units; generated outcomes refused with X7 |
| M5 | adopted | 5 (S1 laws, arms, predicted readings, power) | shift law's sampling changed to a 0.30 share; mutation arm dropped as a duplicate |
| M6 | adopted | 5 (S2 arms) | arm means are the witnesses |
| M7 | adopted | 1, 2.2, 4 (T-B3) | design II needs only q0(1 \| m); `prevalence_se` refused there |
| M8 | adopted | 7 | |
| minor 1 | adopted | 4 (T-A1 on the code path) | |
| minor 2 | adopted | 2.2, 4 (T-B2) | |
| minor 3 | adopted | 0, 5 | |
| minor 4 | adopted | 3 (`with_weights` specified) | |
| minor 5 | adopted | 2.1 (labels) | |
| minor 6 | adopted | 1 (known mechanism with "target" admitted, "sample" refused), 0 and 9 (Q4) | |
| minor 7 | adopted | 5 (one n per record; per-arm fallback named) | |
| nits 1-3 | adopted | 2.1 | |
