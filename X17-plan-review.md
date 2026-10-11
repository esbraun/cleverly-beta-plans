# X17 plan review (rev 1 plan, reviewed 2026-10-06)

Reviewer scope: the plan `X17-plan.md` with its "Orchestrator decisions", the source extract
`_x17_bcvdl.txt` (arXiv:1901.05056v1), worktree `cleverly-tmle-beta-x17` at `a076f407`, and the
`drtmle` extracts `_x18_drtmle.R`, `_x18_estimate.R` and `_x18_fluctuate.R` (drtmle 1.1.2 as read for
X18; the implementer confirms the line numbers against the pinned commit `538a3a2`).

## Verdict

The plan is sound on the construction, the status hook, the bootstrap framing, the deletions, and
the cross-fitted form. The crux holds: Theorem 1 already absorbs the generated-regressor effect, so
`influence_curve` is the right status (finding 1). But the plan rests that status on conditions it
does not carry into the study. Theorem 1 needs (iii), a learner that is consistent for the projection,
and both imported primary laws are degenerate for this row. The registered study as written could
pass while it measures nothing that is specific to X17 (findings 2 and 3). The `drtmle` call as
written fails in R (finding 4). Fix 1 to 4 before the declaration commit. 5 to 15 are plan edits.

| # | severity | topic |
| --- | --- | --- |
| 1 | confirm, with required contract edits | crux: is the design a generated regressor that adds an IC term? |
| 2 | HIGH | the study laws are degenerate: no superefficiency, and the two designs have one limit |
| 3 | HIGH | the adaptive-PS learner in the subject violates condition (iii), or is a constant |
| 4 | HIGH | the `drtmle` single-level `adapt_g` call fails as written; bound and penalty mismatches |
| 5 | MEDIUM | "K-column = K scalar updates" holds at convergence, not per iterate, and not for `one_step` |
| 6 | MEDIUM (confirm) | the cross-fitted form matches Appendix D's pooled coefficient; an overfitting risk |
| 7 | MEDIUM | the Appendix C objection to missing outcomes is misapplied |
| 8 | DECISION | Q2: include weights and repeats now; strata and missing outcomes go to one follow-up row |
| 9 | MEDIUM | the source's own simulations report anti-conservative SEs; declare the consequence now |
| 10 | MEDIUM | add the direct checks of the crux: the exact-law IF and a per-arm generated-design pair |
| 11 | LOW-MEDIUM | the blast radius of the default flip on the fast tests is larger than listed |
| 12 | LOW | docs list gaps and a fourth cross-reference mismatch |
| 13 | LOW | the three-arm "reference" is ambiguous; the K=3 `drtmle` "shared" wording is imprecise |
| 14 | LOW | the per-arm seed wording |
| 15 | LOW | narrow F19 to match findings 7 and 8; add a verdicts row |

---

## 1. Crux: the design is a generated regressor, and Theorem 1 already accounts for it (confirm, with contract edits)

**Evidence (extract, Appendix F proof, printed pp. 30-31).** Theorem 1's expansion has IF
`D(O | Qbar_0, Q_0W, Gbar_0(. | Qbar_0))`. It has no first-order term from estimating the regressor
`Qbar_n`. The proof writes `R2 = R21 + R22 + R23 + R24`:

- R24 = `P0[(G0(.|Qn) - G0(.|Qn,Q0))/G0(.|Qn) (Q*n - Q0)]` is the generated-regressor effect.
  Lemma 1 with condition (v) bounds `||G0(.|Qn,Q0) - G0(.|Qn)|| <= C ||Qn - Q0||`. Condition (ii) then
  makes the product second order.
- R22 is condition (vi), the fit of G on the initial `Qn`.
- R23 is condition (iii), `||Gn(.|Qn) - G0(.|Qn)|| = o_p(n^-1/4)`.

So a generated-design term is absent **because** of (iii), (v) and (vi). It is not absent
unconditionally.

**A step the proof needs that the contract must state.** The proof replaces `A` with
`G0(.|Qn,Q0)` inside `P0[(Gn - A) f]`. That step needs `f = (Q*n - Q0)/G0(.|Qn)` to be measurable in
`(Qn(W), Q0(W))`. In `cleverly`, the per-arm targeted fit is
`Q*(a,W) = expit(logit(shrink(Qn(a,W))) + eps_a / bound(g_a(Qn(a,W))))`. Here
`mean_submodel` (`fluctuation/submodel.py:463`) reads only column `a`, and `shrink` and `bound` act
elementwise. So `Q*(a,.)` is a function of `Qn(a,W)`, and the step holds per arm, in sample and in
each fold.

**Required plan or contract edits.**

1. State (iii) as an operational condition: "the treatment learner is consistent for
   `P(A = a | Qbar_n(a, W))` at `o_p(n^{-1/4})`". A misspecified learner makes R23 first order whenever
   `Q*_n - Q_0 = O_p(n^{-1/2})`, which includes every GLM-correct outcome model. The generated-design
   term then returns. See finding 3.
2. State positivity as "the projection `P(A = a | Qbar_0(a, W))` lies inside `g_bounds`". A binding
   bound makes `Gn` inconsistent for the projection on the clipped set, and R23 is first order there.
   The plan has only "> delta".
3. The reported curve is the IF of Theorem 1, not the EIF. Its variance `sigma_0^2` is at most the
   EIF variance (superefficiency). No doc, summary label or `assessment_note` may call the
   per-arm curve "efficient". The implementer greps `efficient` in the status and summary strings
   that an admitted `oat` fit reaches.

Verdict: `influence_curve` is correct for the admitted configurations under these conditions. No
extra IC term is required.

## 2. HIGH: the declared laws are degenerate for X17

**Evidence.**

- Binary canonical law (`datasets/synthetic.py:1332-1349`): the outcome index is `(0.7, -0.5, 0.4)'W`
  and the propensity index is `(0.4, -0.3, 0.2)'W`. With iid standard-normal `W` (the implementer
  confirms the covariate law), their cosine is 0.998. So `P(A=1 | Qbar_0(a,W)) ≈ g_0`. The
  superefficient variance then equals the EIF variance to about 0.1 %.
- Both laws are additive in the arm on the link scale. Binary: `0.9*a`. Multi-arm:
  `multi_arm_common.py:75`, `effect * code`. Every `Qbar_0(a, .)` is then a monotone function of
  **one** index. The per-arm designs and the shared design condition on the same sigma-field and have
  the **same limit**. The registered per-arm study on these laws repeats the shared-design study,
  which already passes, and `design_gap` measures only finite-sample noise.
- The property law `canonical_properties.null_dgp` (and its bounded twin) has the same
  arm-additivity. Superefficiency is active there (index cosine 0.40), but the designs still
  coincide in the limit.

**Required change.** Declare laws for the properties and the primary that meet all of these:

- (a) `Qbar_0(a, .)` has arm-specific indices, through an `A x W` interaction on the link scale;
- (b) `g_0` is not measurable in any `Qbar_0(a, .)`;
- (c) the projection lies inside `G_BOUNDS`.

Before the declaration commit, compute and record from the law, by numerical integration or a
Monte Carlo of size 10^6 on the law and not on a fit:

- the efficiency ratio `Var D(Q0, G0(.|Q0)) / Var EIF` (aim for a ratio of 0.8 or less, declared
  before any fit);
- the `L2` gap between the per-arm and shared limit mechanisms (aim for 0.02 or more);
- the projection range.

Keep the canonical laws only for the `drtmle` pairing replicates, where the target is implementation
equivalence. An honest alternative is to keep the canonical laws for the paired primary and to put
the active laws in every property family. Either way, the plan must say which cells carry the
X17-specific claim. The plan's "confirm before declaration" check is right, but it has no fallback,
and it would fail for both primary laws.

## 3. HIGH: the subject's adaptive-PS learner violates (iii), or is a constant

**Evidence.**

- `canonical_multi_arm_ctmle_oat.py:121` uses `treatment_learner=DummyClassifier(strategy="prior")`.
  Under "GLM learners as the parent studies", the per-arm design returns the marginal share. The
  design is then void, and the plan's own `mean |g_per_arm - g_shared|` probe reads 0.
- `canonical_ctmle_oat.py:142` and `ctmle_oat_properties.py` fit `LogisticRegression` on the
  **probability-scale** column `Qbar(a,W)`. For a logistic-outcome law, the projection is close to
  logistic in `logit Qbar` (it is a Gaussian mixture of logistics in the index), not in `Qbar`. So the
  GLM converges to a wrong limit, and condition (iii) fails (finding 1, edit 1). The paper's own
  simulation uses HAL for the adaptive PS (Section 4.1).

**Required change.** Declare the treatment learner per law as a pipeline that is identical in Python
and R:

- logit-link laws: unpenalized logistic regression on `(logit q, (logit q)^2, (logit q)^3)` of
  `q = Qbar(a, W)`;
- identity-link bounded laws: the same basis on `q`.

Use `penalty=None`, not `C=1e6`. Before declaration, record the large-n `L2` distance between the
learner's limit and the numerically computed projection. The run probes respect the 8k / 4 GB memory
rule; the projection itself comes from the law. If the distance is not small (declare a threshold,
for example 0.01), add knots. Do this before any coverage is seen. The R side gets a
SuperLearner-style wrapper with the same basis (finding 4).

## 4. HIGH: the `drtmle` pairing call fails as written

**Evidence (`_x18_estimate.R`).**

- With `a_0 = a`, a single level, the test `length(a_0) == length(unique(A)) & 2 levels` is false.
  The call therefore enters the multi-level branch. There, `for (a in a_0[1:(length(a_0) - 1)])`
  evaluates `a_0[1:0] = a_0[1]` (R's `1:0` quirk). It runs once over all rows. It fits
  `I(A = a) ~ design` and then appends `gn_A[[2]] <- 1 - gn_A[[1]]` (lines 337, 371).
- The `glm_g` sub-branch then runs `colnames(thisDat) <- c("A", colnames(W))` (line 351). Under
  `adapt_g=TRUE`, `thisDat` has two columns (`A`, `Q<a>W`), but `colnames(W)` has the original three
  covariate names. That is a names-length error, so **`glm_g = "Q<a>W"` cannot run**. The plan's
  fallback (`glm_Q`) does not touch this branch.
- Even through the `SL_g` path, `gn` has length 2 against `Qn` of length 1. `fluctuateQ1`'s
  `mapply(a = a_0, Q = Qn, g = gn)` (`_x18_fluctuate.R:64`) recycles, so `tmle$est` has two entries.

**Required change.** Use the binary recode route. For each arm `a`:

- call `drtmle(W, A = as.numeric(A == a), Y, a_0 = c(1, 0), adapt_g = TRUE, Qn = list(Qbar(a,W),
  Qbar(a,W)), glm_g = "Q1W" (or the finding-3 basis as an SL wrapper), cvFolds = 1, guard = NULL,
  targeted_se = TRUE, tolg = <lower bound>)`;
- read `tmle$est[1]` and `tmle$cov[1, 1]`.

This lands in the two-level branch (lines 316-329), which builds the design from `trainW` with the
`Q1W`/`Q0W` names. Level 1 is then exactly `P(A = a | Qbar(a, W))` with `H1 = 1{A = a}/g`. The
smoke asserts `length(tmle$est) == 2`, which arm each entry belongs to, and agreement of `gn[[1]]`
with `cleverly`'s column.

Two further alignments are needed for the 1e-6 smoke:

- `drtmle`'s `tolg` truncates below only (lines 593-596), while `cleverly` clips both sides at
  `(0.025, 0.975)`. Require zero rows at either `cleverly` bound in every paired replicate, record
  the count, or give the pairing fit an inactive upper bound.
- `LogisticRegression(C=1e6)` against unpenalized `glm` differs at about 1e-6 relative. Use
  `penalty=None`.

Record the decision in `X17-progress.md` before the declaration commit.

## 5. MEDIUM: "the K-column fluctuation is exactly K scalar updates" needs qualifying

**Evidence.** `mean_submodel` (`submodel.py:463-470`) builds disjoint columns `1{A=a}/g_a`, so
`x' V x` is diagonal. But `_newton_logistic` (`fluctuation/iterative.py:733-771`) backtracks with
**one** step scale for all arms. The outer loop stops on the joint maximum relative score (line 579).
So the iterates are coupled. The converged MLE equals the per-arm MLEs only to solver tolerance,
because the objective is separable and strictly concave. `CTMLE` does not refuse
`targeting="one_step"`. There, the universal-path direction is joint, and `Q*` differs from K scalar
one-step updates. Each arm's score is still solved, so condition (i) holds and the status is
unaffected.

**Required change.**

- Reword 1.2 and the contract: "equal at convergence for the iterative logistic and linear
  fluctuations; the one-step path solves each arm's equation, which is condition (i)".
- Add a test: the K-column fit's `epsilon_a` and `Q*(a,.)` equal K separate scalar
  `solve_fluctuation` calls to 1e-9.
- 3.1 #4 (`ey1`-only equals the full fit) is trivially bitwise. `mean_submodel` always builds all K
  columns, whatever estimands are requested. Keep the test, but do not cite it as evidence for
  part (a). The longhand of 3.1 #3 carries part (a).

## 6. MEDIUM (confirm): the cross-fitted form matches Appendix D

**Evidence.** In `_cross_fit_outcome_adaptive` (`ctmle.py:1071-1192`), one outcome model fitted on
`train_v` builds the design on all rows. `g_v` is fitted on `generated[train]` and predicts
`generated[test]`. This is Appendix D's `G0n,v(. | Q0n,v)`, trained on the training sample. `CTMLE`
refuses `targeting_scheme="fold"`, so the fit pools one coefficient per arm over the stacked
validation rows, which matches Appendix D's pooled `epsilon_n`. There is no fold-local update, so the
named failure is avoided. The per-arm change keeps this nesting with K binary fits per fold.

**Risk to declare.** The training-side design uses in-sample `Qbar_v`. Under the overfitting cell's
`DecisionTreeRegressor(min_samples_leaf=1)`, arm `a`'s observed training rows have
`Qbar_v(a, W_i) = Y_i`. So `g_v` learns from a design whose distribution differs from the test
side's. This is Appendix D's own construction, so no code change follows. The parent's shared cell
passed (coverage 0.92, CI [0.879, 0.951]). The per-arm cell may not, and the declared red-cell
policy applies.

## 7. MEDIUM: the Appendix C objection to missing outcomes is misapplied

**Evidence.** The p. 24 sentence leaves open "general strategies for selecting adaptive censoring
mechanism target parameters" in the **general CAR** model. A point treatment with an MAR outcome
needs no such strategy. Take `C = 1{A = a, Delta = 1}` and `Qbar = E[Y | A = a, Delta = 1, W]`. The
data `(W, C, CY)` then has exactly the Theorem 1 structure, with EIF
`C/P(C = 1|W) (Y - Qbar) + Qbar - psi`, and the adaptive target is `P(C = 1 | Qbar(a, W))`. The
composite-indicator reduction is a listed standard step (the Eligibility rule; the user's
generous-extension policy). The Appendix C sentence does not record this step as open. A pure
relabelling of `A` needs no new limit theorem.

**Required change.**

- Do not write "outside the theorem" or "Appendix C records it as future work" for missing outcomes
  (2.5 row, 2.6 reason text, 2.7 F19 item 3, Q3).
- Say the step qualifies and is not built in X17.

It is not cheap. It needs a new design target, it interacts with `pi_a`, `ey_obs`,
`missingness_tilt` and the missingness diagnostics, and cross-fitted `delta=` is already refused for
`oat`. Route it to the follow-up row of finding 8.

## 8. DECISION on Q2: weights and repeats now; strata and missing outcomes in one follow-up row

| setting | decision | why it is cheap or not | evidence to add |
| --- | --- | --- | --- |
| fixed `weights=` | **include in X17** | No new nuisance code. The in-sample design already passes `data.weights` (`ctmle.py:1033`), and the cross-fitted `fit_on_rows` does too (`ctmle.py:1135`). The weighted TMLE curve already ships. The argument is Theorem 1 under the weight-tilted law: the projection identity `E^w[(G^w(.\|Q) - A) f(Q)] = 0` holds, and the weighted empirical process gains a fixed bounded factor. Estimated weights keep their status through `super()._inference_status`. | (a) an exact witness: integer weights equal row duplication for `psi`, to solver tolerance, with unpenalized GLMs; (b) one property cell, binary, cross-fitted, `interval_calibration`, with a declared known weight function |
| `repeats=R` | **include in X17** | No new code. `median_estimates` (`inference/influence.py:1130+`) ships. Each draw is asymptotically linear with the same split-free IF `D(Q0, G0(.\|Q0))`, which is the Chernozhukov et al. (2018) eq. 3.14 setting. | one cell, binary, cross-fitted, `repeats=3`, `simultaneous=False`. Document that an admitted per-arm fit with `repeats > 1`, more than one estimate and the default `simultaneous=True` now raises through `refuse_after_repeats` (`tmle.py:1533`), as `TMLE` does |
| `strata=` | **follow-up row** | The projection step needs `1{S = s}` to be measurable in the design. So the design must be fitted inside each stratum, `P(A = a \| Qbar(a,W), S = s)`. That mirrors DR-TMLE's "reduced regressions fitted inside each stratum" (`dr-tmle/supported-estimands.md:163`). It adds per-stratum fits in two builders, stratum-by-fold trainability refusals, an exact-subset test (the `test_stratified_drtmle_exact.py` pattern) and cells. That is moderate work, not cheap. | — |
| `delta=` | **the same follow-up row** | finding 7 | — |

The follow-up row is "per-arm outcome-adaptive C-TMLE with baseline strata and missing outcomes".
Its readiness is natural extension: a finite partition with a per-stratum design, and the
composite-indicator reduction. The orchestrator assigns the ID.

`per_arm_design_admits` then keys on: `strategy`, `oat_design`, missing outcomes, and `strata`. The
2.6 reason text drops "weights" and "repeated splits".

## 9. MEDIUM: the source reports anti-conservative SEs for this estimator

**Evidence (extract).**

- Section 4.1: "the estimated standard errors of CTMLE had poor performance, often underestimating
  the true variability".
- Discussion, p. 17: "poor behavior of the confidence intervals in both simulations"; "an irregular
  estimator, it may perform poorly for certain data generating distributions".

This applies even with the Section 3.1 cross-validated variance. The plan's R3 cites only the
non-uniformity.

**Required change.**

- Cite both passages in the contract and in R3.
- Decide now (orchestrator) what a red positive `interval_calibration` or primary coverage cell does
  when no defect is found. The plan keeps `influence_curve` and publishes under `reporting` with an
  owner row. A precedent exists for the other route: `POINT_BOOTSTRAP_INFERENTIAL`
  (`tmle.py:449-453`), where "a red `boot_ate_point_tmle` cell sets this to `False`".
- **Reviewer recommendation:** declare the same kind of module flag for the per-arm status in the
  declaration commit. The rule: "a red positive coverage or calibration cell of `ctmle-oat-per-arm`
  leaves the per-arm status at `generated_design_plugin`, with the reason citing the cells". This is
  not buying a pass. It is a pre-declared consequence, and it keeps an interval that the evidence
  shows undercovers from being published as inference. If the orchestrator prefers the plan's route,
  record that choice explicitly.

## 10. MEDIUM: add the two direct checks of the crux

1. **Exact law.** On the 3.1 #1 tie law, with an oracle `Qbar` and a saturated design learner,
   assert that the reported per-arm curve equals `D(Q0, G0(.|Q0))` row-wise to 1e-12, and **not** the
   EIF. The witness: the two curves differ by more than 1e-3 on the tied rows. This ties the reported
   variance to Theorem 1's `sigma_0^2`. 3.1 #1 checks only the mechanism.
2. **Study.** Add a per-arm `generated_design` pair (`oracle_design` vs `estimated` `Qbar`, one seed)
   on each active law of finding 2. Reuse `ctmle_oat_properties.summarize_properties`' verdict logic
   (each arm calibrated, with the deficit reported) and `GENERATED_DESIGN_REPLICATES`. This pair is
   the empirical test of "no generated-design term". Without it, a missing term shows only as a
   generic calibration failure.

## 11. LOW-MEDIUM: the default flip touches more fast tests than listed

`strategy="oat"` occurs 22 times in `tests/unit` and `tests/e2e`. The files are:

- `test_ctmle.py` and `test_ctmle_logistic_plugin.py`;
- `test_fold_policy_rules.py` and `test_inference.py`;
- `test_influence_gateaux_multi_collaborative.py` (line 227 asserts IC = EIF on an injective shared
  design);
- `test_multi_arm_collaborative.py` and `test_natural_course_boundary.py`;
- `test_outcome_adaptive_status.py` and `test_post_fit_assessment_battery.py`;
- `test_selector_path_inference_reach.py` and the three `test_simulated_confounding*` files;
- `test_summary_and_message_accuracy.py`, `_capability_sweep_support.py` and `_confounding_support.py`;
- `tests/e2e/test_ctmle.py`.

Some pass custom K-class learners, which must now accept a binary target with `classes=(0, 1)`.
Others assert the refusal. Checklist step 4 must enumerate them and decide for each one: pin
`"shared"`, or move to a per-arm assertion.

Studies (verified by grep): only the four named modules construct an `oat` fit. Pinning
`oat_design="shared"` keeps the path. The multi-arm parent's prior learner would give per-arm equal
to shared up to ULP anyway. No registered study moves if the shared branch stays byte-identical. The
3.5 baseline proof stands.

## 12. LOW: documentation gaps

Add to step 9:

- `validation-methods.md`, lines 455-462 (the `CTMLEOutcomeAdaptiveFit` describe text "used 2 Qbar
  feature(s)" changes under per-arm) and lines 1266-1388;
- `scope-and-refusals.md`, lines 178 and 315 (the `logistic_plugin` refusal on `oat`);
- `inference.md`, line 428 ("outcome-adaptive paths ... no band" is false for per-arm);
- `evidence.md`, lines 298-324;
- the `omitted_variable.py:197` refusal text (check that it is still accurate).

Step 2 gains a fourth preprint mismatch. Appendix F's discussion (p. 33) points to "a CVTMLE routine
described in Appendix F", which is Appendix D. It also gains the "Appendix XXX" and "Appendix 17"
placeholders (pp. 2 and 10).

## 13. LOW: wording

- 3.4 primary, three-arm: "against the parent study's reference" is ambiguous. The parent's
  comparator is shared-design `ctmle3`, which cannot be an equivalence reference for per-arm. State
  the truth (the law functional), the `drtmle` per-arm pairing, and `reference=` as the contrast arm.
- 1.5 parity table: `drtmle` `adapt_g` with `a_0` set to every level and K = 3 is a sequential
  conditional-binary chain (multi-level branch, lines 337-371), not one multinomial.

## 14. LOW: the seed wording in 2.1

`_resolve_learner(..., seed=seed)` with the same seed for every arm gives the same stream for each
arm, not independent draws. Either say "one seed for every arm" or derive per-arm seeds. Both are
deterministic, so the choice does not matter.

## 15. LOW: roadmap and verdicts after findings 7 and 8

- F19 keeps two items: the shared multinomial (with its vector target and joint covariance) and
  uniformity for both designs. Its transport item narrows to the shared design.
- The per-arm strata and missing-outcome work moves to the new X row, not to F19, because it
  qualifies.
- Add a `natural-extension-verdicts.md` row for that work, "qualifies for implementation", owned by
  the new row.
- Rewrite the F19 grid-row wording of 2.7 to match: "Every `oat_design="shared"` fit, and every
  per-arm fit with missing outcomes or strata, refuses".

## Points checked and agreed (no change)

- Per-arm construction, `Propensity(simplex=False)` and column-wise bounding (`_nuisance.py:142-200`).
- Status hook order, and the clusters refused first (`id=`, F22).
- The bootstrap hook. A superefficient estimator's bootstrap is not covered, so the diagnostic
  framing is right.
- `ey_obs`, `par` and `paf` by linearity and the delta method. The band is a fixed-dimension
  multiplier band.
- The plug-in divergence `O(V/n)`.
- `ddof=1` on both sides (`inference/cluster.py:152`; `drtmle` `stats::cov/n`).
- MC SDs (0.0077 at R=800; 0.0069 at R=1,000).
- The seeds, failure rule, smoke and red-cell route. Add the finding-9 declaration.
- The data-adaptive selection named failure is not triggered: the design is fixed, and the user
  declares it.
- No fold-local update (finding 6).
