# X4 plan review (SDR longitudinal estimator)

Reviewer: opus, 2026-10-06. Plan reviewed: `X4-plan.md` Revision 1 with the "Orchestrator decisions"
block. Read first-hand: Díaz et al. (2023) arXiv text (`_x12_diaz2023_arxiv.txt` Section 5.3 lines
846-1000, Section 5.4 lines 1043-1058, supplement Sections 4-6 lines 1728-1880) and the journal text
(`_x18_diaz2.txt` Sections 5.2-5.3); Luedtke et al. (2017) Section 3, Lemma 1, Theorem 2, Remark 1,
Section 12, Algorithm 2; Rotnitzky et al. (2017) Algorithm 6, the paragraph after Equation (72),
Section 7.5; `lmtp` 1.5.4 `sdr.R`, `eif.R`, `theta.R`, `density_ratios.R`, `make_folds.R`,
`recombine.R`, `sl.R`, `utils.R`, `Task.R`, `lmtp_survival.R`, `estimators.R::lmtp_sdr`; worktree
`cleverly-tmle-beta-x4` at d7727727 (`sequential.py`, `estimators/_nuisance.py`
`cross_fit_predictions`/`cross_fit_companion`, `estimator.py::_inference_status`,
`msm.py::solve_projection`, `tests/studies/canonical_ltmle_crossfit.py`,
`tests/canonical/lmtp_crossfit_adapter.R`, `tests/canonical/lmtp_ltmle/equivalence.csv`); X12 branch
`sequential.py::node_ratios`, `untargeted_fold_recursions`; F1 plan and progress (pairing). I re-ran
`_x4_probe_witness2.py` with the X4 venv: every number in the plan's probe table reproduces, and the
ATE EIF SD is 2.574884; the exact-law power at n = 4,000 is Phi(1.878) = 0.970.

## Decisions

| id | decision |
| --- | --- |
| D-Q1 | **Neither printed construction is covered; ship the fold-measurable one.** Use the training-fold recursion: fold j fits every nuisance on T_j and builds its training pseudo-outcomes from fold j's own outcome fits **and fold j's own mechanism fit evaluated on its training rows**; the estimate is the pooled mean over all rows of phi_1(Z_i; eta_j(i)). This is the construction that Theorem 3's printed proof template covers, and it equals `lmtp::cf_sdr` exactly whenever the ratios are fold-free (known, supplied, X15). It ships **inferential** under the Theorem 4 conditions. Step 2 verbatim (stitched) and `lmtp`'s recombined-ratio variant become mutations. See finding 1. It is not a "fold-local update replacing pooled": SDR has no update, and the estimate pools every row |
| D-Q2 | Accept the class `SDR`, `sdr()`, `SDRMethod("sdr")`. Prefer a sibling class over the `_SequentialEstimator` base refactor (finding 13) |
| D-Q3 | Accept `msm=` as a natural extension (unpublished, standard steps), identity link unconditionally; non-identity links only with the convergence refusal of finding 6 |
| D-Q4 | Keep the partial-product bound, but correct the theory statement (finding 4) |
| D-Q5 | Reject refusal R1. Default the pseudo learner to unclipped for `lmtp` parity; allow a clipping learner (finding 5) |
| D-Q6/Q7 | Accept, with the gate changes of findings 3 and 8 |
| D-pair | The `n_folds = 1` 1e-6 gate applies only to plans whose two designs span the same columns (finding 2) |

## Findings

### 1. Critical. Q1: Step 2 (B) and `lmtp`'s shipped construction (A) both break the independence the proof needs

Evidence.
- Díaz supplement Section 6 (proof of Theorem 3, arXiv lines 1801-1880): "Because the function
  phi_{eta_j, epsilon} is fixed given the training data, we can apply Theorem 2.14.2 ... conditional
  on T_j". The only allowed dependence on V_j is the finite-dimensional epsilon. No proof of
  Theorem 4 is printed (the plan's section 0 is right).
- Díaz Section 5.4 (arXiv lines 1043-1058) says the cross-fitting scheme "ensures that certain
  independencies required for the proofs of Theorems 3 and 4 remain true". The authors therefore
  intend Theorem 4's proof to use the same conditional-independence step.
- Section 5.3 Step 2 (lines 868-880) computes Y_{t+1,i} = phi_{t+1}(Z_i; eta_{t,j(i)}) "for all i",
  then regresses on i in T_j. For i in T_j, eta_{t,j(i)} was fitted on T_{j(i)}, which contains V_j.
  So m_{t,j} is an infinite-dimensional function of V_j. The template fails for (B). The plan's own
  Q1 caveat says this.
- `lmtp` (A): `cf_density_ratios` recombines out-of-fold ratios (`density_ratios.R`, `recombine`),
  and `estimate_sdr` reads `get_folded_data(density_ratios, ...)$train` (`sdr.R` line 3 of the
  function). A training row's ratio in fold j came from a fit on T_{j(i)}, which contains V_j. So
  (A) as shipped is not fold-measurable either. The plan describes (A) as "in-sample training
  predictions and out-of-fold ratios" but does not draw this consequence.
- (C) / training-fold recursion: if fold j also evaluates **its own** mechanism fit on its training
  rows, then eta_j is a function of T_j alone. The Theorem 3 template applies with no epsilon at
  all, Lemma 3 (Equation (8)) bounds P phi_1(eta_j) - psi, and Theorem 4's conclusion follows under
  Theorem 4's stated rate. This is the sample-splitting discipline of Rotnitzky Algorithm 6
  (steps a-c in the training sample).
- Rotnitzky's conjecture (after Equation (72), lines 3536-3586) concerns this construction. In-fold
  pseudo-outcomes are not iid with mean m~_t, so deriving the rate of ||m_t - m~_t|| from learner
  smoothness is open. That is a primitive-condition gap, not a defect in the asymptotic-linearity
  step. Theorem 4 assumes the rate at a high level, and so does the shipped LTMLE.
- With supplied or known ratios, which covers every paired cell in the plan, the training-fold
  recursion and `lmtp::cf_sdr` are the same algorithm. The cross-fitted parity then becomes exact
  (subject to finding 2), and the owner `X4-crossfit-construction` is no longer needed.
- Engineering: `cross_fit_predictions` returns only out-of-fold rows. `cross_fit_companion`
  (`_nuisance.py` lines 780-880) already returns each fold's model at every row as `(K, n)` slabs
  from the **same fitted object**. X12's `node_ratios` reads `mechanism.treatment[t][label]`
  (out-of-fold only).

Required plan changes.
1. Section 2.4: replace the "stitched" construction with the training-fold recursion. Reuse the
   shipped `untargeted_fold_recursions` machinery (per-fold predictions at training and validation
   rows), not "the single-fold loop with outer folds handed to `cross_fit_predictions`" (that
   produces (B)).
2. `fit_mechanism` (SDR only): request per-fold slabs through `cross_fit_companion` for treatment,
   censoring, F1/X12 numerators and the X12 densities. Leave the LTMLE call unchanged so that T10
   holds. Add the slab memory (K x n x plans x T, and x bins for X12 binned densities) to K4.
3. Section 2.11: invert the text. Both LTMLE and SDR use fold-measurable nuisances; SDR's transform
   uses the fold's own mechanism at training rows.
4. M7 becomes two mutations: M7a stitched transform (Step 2 verbatim) and M7b training-row ratios
   read from the out-of-fold mechanism (`lmtp`'s recombined matrix). **T5 must use an estimated
   mechanism.** With a known mechanism M7b is identically zero, which is the blind spot that
   CLAUDE.md "nonzero witness" forbids.
5. Construction label: the shipped construction is `SDR_TRAINING_FOLD_RECURSION`. Drop
   `SDR_STITCHED_CROSS_FIT` as a shipped label, or keep it only for a diagnostic cell (finding 14).
6. Section 1.2 "objection search" and F5/F7: say that the printed Step 2 is stitched, that the
   paper's own Section 5.4 requires fold independence for Theorem 4, and that cleverly ships the
   fold-measurable variant. The verdict is "Theorem 3 proof template plus Lemma 3, applied to a
   fold-measurable construction; standard step". State Rotnitzky's caveat on primitive rates.
7. S1 `n_folds = 5` paired rows: with supplied ratios they become an exactness comparison
   (gated when finding 2 allows). Drop the `X4-crossfit-construction` owner.

### 2. High. The `n_folds = 1` 1e-6 gate cannot pass on S1 or S2: cleverly stratifies, `lmtp` pools

Evidence. `sequential.py::_fit_node_regression` fits on `masks.following(time)`, and
`outcome_design` adds no arm column at a label or rule node (docstring lines 1027-1060).
`lmtp::estimate_sdr` fits on `c1 & y1 & d0` (all uncensored at-risk rows) with the natural `A_t` in
`history("L", time + 1)`. On `make_longitudinal`, `L2` is standard normal, so no saturated design
exists. Precedent: F1-progress lines 53-55 report `taper` (stratified versus pooled) differing by up
to 0.012-0.025, while `mix` (all-policy, same columns) passes at 1.5e-10. Also,
`lmtp_ltmle/equivalence.csv` reads its paired rows under margins (mean differences about 1e-4), not
under exactness.

Required. Do not add a pooled SDR design: it would split the estimator from LTMLE. Instead:
(a) apply the 1e-6 gate to S3 (all-MTP) and to an S4 plan whose nodes are all policy nodes;
(b) add an exactness smoke for static and dynamic regimes, censoring and survival on a discrete law
with saturated learners on both sides (an R `SL.cellmeans` wrapper defined in the runner; it
resolves through `SuperLearner`'s namespace parent chain), where pooled and stratified cell means
coincide;
(c) read S1 and S2 GLM rows under default margins, as `canonical-ltmle-crossfit` does, and state
this in 1.4, 3.4 and the red-cell policy ("a red `n_folds = 1` paired row blocks" applies to (a) and
(b) only).

### 3. High. The primary claim "Theorem 4 holds for any outcome learner" is misstated

Evidence. Theorem 4 concludes variance = Var phi_1(Z; eta) (the efficiency bound), which needs
consistent m. The Theorem 3 template also uses "since eta-hat is consistent" to make the
empirical-process term o_P(1). S1 uses misspecified sequential GLMs (the `canonical_ltmle_crossfit`
design: "The sequential regressions stay misspecified on both sides").

What is true. With exact ratios, Rem_0 = 0 for any m. Under a fold-measurable construction, if
m_j converges in L2 to a fixed limit m-bar (true for GLMs), sqrt(n)(psi - psi_0) is asymptotically
normal with variance Var phi_1(r, m-bar). The empirical variance of phi_1 estimates that variance.
This is a standard-step extension, and it holds only under D-Q1, not under (B).

Required. Rewrite 3.5 "validity of the primary claim" and 2.7 accordingly. Add to contract 1.2
(iii) the condition ||phi_1(eta_hat) - phi_1(eta)|| = o_P(1) (consistency of every nuisance) for the
efficiency claim. Record the known-ratio extension in `natural-extension-verdicts.md`.

### 4. Medium. `g_bounds` on partial products: "the conditions are read at the bounded r-hat" is false when a bound binds

Evidence. Bounded partial products W_{t,s} = prod pi / bound(prod_{k=t}^{s} p_k) are not
multiplicative (W_{t,s} != W_{t,u} W_{u+1,s}) once a bound binds. So no per-node r-hat reproduces
them. Equation (4), Proposition 1, Lemma 3 (C_{t,s} = prod r-hat in the supplement Section 5) and
Lemma 4 are stated for per-node ratios. The plan's own T4 identity fails under binding bounds. The
bound at t = s does imply a per-node floor, so Theorem 4's boundedness condition holds. `lmtp` has no
floor here; it trims per-node ratios at a pooled quantile (`utils.R::trim`).

Required. Keep the partial-product bound (decision Q4: the final estimate reads only W_{1,s}, which
is the shipped cumulative bit for bit). Change step (7) of 1.2 to: "where no bound binds, the weights
are products of per-node ratios and Equation (4), Lemmas 3-4 and Theorem 4 apply. Where a bound
binds, the bounded weight acts as a misspecified ratio on that path and no SDR property is claimed
there; positivity above the floor makes the bound non-binding asymptotically." Diagnostics (2.6)
report the share of (row, t, s) paths where a partial bound binds. The pairing smoke already asserts
that no bound binds.

### 5. Medium. Refusal R1 over-refuses; its stated reason is wrong

Evidence. m_t(a, h) is a conditional mean of the outcome, so it lies in [0, 1]. Under every Lemma 4
pattern m~_t = m_t (Proposition 1), so clipping m_t to [0, 1] cannot increase ||m_t - m~_t||
asymptotically. Off those patterns, the extra error is at most dist(m~_t, [0, 1]) <= |Rem_t|, which
is already second order. A clipped learner is a supported, well-posed variant. CLAUDE.md asks for
refusals of unsupported compositions only, and the user policy is to limit refusals. The R1 text
"projects that regression and moves the estimate" describes a parity difference, not a defect.

Required. Delete R1 and its T8 case. Keep the unclipped default
(`SuperLearner(task="regression", clip=None)`) for `lmtp` parity, and keep T6/M8 as the pin of the
default. Document that a clipping pseudo learner is accepted and moves the estimate away from
`lmtp_sdr`. Keep K5 (a library member that requires [0, 1] targets).

### 6. Medium. MSM with a non-identity link: the projection may have no finite solution

Evidence. `solve_projection` (msm.py lines 1243-1285) runs damped Newton on
U = sum h (dm/deta) phi (q - m) and returns `converged=False` without raising. With SDR, q = phi_{1,c}
can leave [0, 1]. A cell (or design direction) whose phi-mean is <= 0 or >= 1 drives a logit or log
fit toward an infinite beta. MSM-SDR has no published source (Díaz 2023, Luedtke 2017 and Rotnitzky
2017 treat a single regime mean). The steps (conditional Equation (6) at H_1, stacked estimating
equation) are standard, provided V is in the baseline set.

Required. Identity link: supported. Logit or log link: a `CapabilityError` when the projection does
not converge, citing the transform range (page 854), with a test that builds phi outside [0, 1].
[A3] confirm that the shipped MSM restricts V to baseline covariates. Record "MSM-SDR" in the
verdicts as unpublished with its steps. Also fix the 2.5 curve formula, which uses "phi" for both
the design and the transform.

### 7. Medium. R3 and `ParameterSpaceWarning` use the wrong domain for continuous outcomes

Evidence. R3 triggers "outside (0, 1)". A continuous outcome with `q_bounds` reports levels on its
own scale, and a log ratio needs only a level > 0. An odds or logit scale needs (0, 1) on a binary
scale.

Required. Define R3 per functional domain: log scale needs a level > 0, logit or odds scale needs
(0, 1). Fire the warning when a level leaves [q_lo, q_hi] (the outcome's declared range), or
[0, 1] for a binary outcome.

### 8. Medium. The `sequential_double_robustness` positives gate a stronger claim than Lemma 4 makes

Evidence. Page 854 (arXiv lines 957-964): under Lemma 4 patterns "the rate of consistency of the SDR
in this case is unknown". A gate of standardized bias + MC SE < 0.25 at n = 2,000 asserts bias of
smaller order than the SD, which is a root-n bias claim. In P_A, P_B and P_D the ratio error is O(1)
and ||m - m~|| = O_P(n^{-1/2}), so the Lemma 3 product is O_P(n^{-1/2}), not o_P. The orchestrator
decision says consistency-only cases are point estimates without a coverage claim.

Required. The fast-tier exact-law T2 is the gated proof of Lemma 4. In the study, P_A, P_B and P_D
positives are either `reporting`, or gated on absolute bias at two sample sizes (for example 2,000
and 8,000, bias shrinking). both_correct and P_C (ratios exact, so Rem_0 = 0, finding 3) may gate
bias **and** coverage. For the controls, compute the exact-law limit with the denominator that the
harness reads (the misspecified fit's own IC SD, not the efficiency SD). Before the law search,
declare the fallback if no quarter-grid law reaches 3 SE at n = 2,000: raise n for the family
(memory checked), never lower the floor.

### 9. Medium. The few-cluster floor is inherited without an SDR measurement

Evidence. `_inference_status` docstring (estimator.py lines 2159-2165): the threshold of 20
clusters is justified because "the registered few-cluster studies measure LTMLE from 20 clusters".
The plan's `clustered_calibration` cell uses 200 clusters.

Required. Either add a cross-fitted SDR cell at 20 clusters (grouped folds, t reference) to the
clustered family, or state on the page that the SDR floor is inherited and unmeasured, with an
owner row. Under the X25 practice, the cell is preferred.

### 10. Low. F1 replication pairing for SDR: the [A3] exactness item is confirmed algebraically

Evidence. F1 3.4 supplies the same integrated ratio q_t/g_t to every copy. `eif.R` is linear in each
node's shifted prediction, and the node regressions (OLS, shared design rows) see the copy average.
So the copy average of phi_t equals the integrated phi_t with any number of policy nodes. No
joint-allocation condition arises because the ratios are not per-copy indicators.

Required. Record this as resolved. Keep the 1e-6 smoke gate on an all-policy plan (finding 2).

### 11. Low. Notation: p_t "at the plan's arms"

Evidence. At policy and MTP nodes, the denominator is the mechanism at the **observed** arm (the
module docstring; X12 `node_ratios` divides by `mechanism.treatment[t][label]`).

Required. Write "at the observed arm on the plan". [A3] confirm that `plan.arm(t)` returns the
observed arm at policy nodes.

### 12. Low. Budget estimate is likely low by about 3x

Evidence. Property and primary cells total about 45,000 Python fits, including 16,000 fits with fully
grown trees (`crossfit_overfitting`) and about 2,000 X12 binned-density fits. The plan estimates 2-4
CPU-h.

Required. Nothing beyond what the plan already orders (time the smoke per fit set, then declare). Add
the K x n mechanism slabs of finding 1 to the memory check of the MTP cells.

### 13. Low. Prefer a sibling class to a base-class refactor

Evidence. `estimator.py` has 3,681 lines and is touched by X12, X13, X15, X17, X29, X16 and X30
before X4 starts. T10 guards bit identity, but a refactor of `LTMLE` widens the merge surface.

Required (advice). Implement `SDR` as a sibling class that calls the shared module-level functions,
and move code into a base only where duplication exceeds a few lines. Keep the LTMLE call sites of
`fit_mechanism` and `_fit_node_regression` byte-identical. Run T10 plus a local bit-exact A/B; CI
uses rtol (AGENT-BRIEF CI trap).

### 14. Low (optional). Measure the construction choice directly

Evidence. Under the training-fold recursion with interpolating learners, the in-fold residual
Y - m_2 is zero at training followers, so the in-fold transform degenerates toward the plug-in.
Robustness then depends on the high-level rate, which is Rotnitzky's point.

Suggestion. In `crossfit_overfitting`, add a `reporting` cell with the stitched (M7a) construction
on the same draws, and a `reporting` cell with an estimated flexible mechanism. They show the
dependence and the in-sample-ratio effect without gating either.

### 15. Low. In-sample SDR status

Evidence. Theorem 4 is a cross-fitted result. The shipped LTMLE stamps in-sample fits inferential
(Donsker-type conditions, as in Luedtke et al. 2017, condition DC).

Required. The SDR page states that `n_folds = 1` inference rests on Donsker conditions, not on
Theorem 4, as the LTMLE page does.

## Verified as stated (no change)

| item | check |
| --- | --- |
| Transform phi_t, Equation (4) | matches `eif.R` (`compute_weights` cumprod from t; residuals shifted[t+1..] - natural[t..]) and the plan's 2.2 with survival composition Z_s |
| Estimator = mean of phi_1, no fluctuation; SE = empirical variance of phi_1 | arXiv lines 882-884 and 935-938; `theta_dr(is_sdr=TRUE)` weighted mean, `ife` with weights and id |
| Theorem 4 rate uses m~_t (data-dependent), not m_t | arXiv lines 886-900, 928-933; the typeset "<c}1" drops "=" |
| Lemma 4 is consistency only; no multiply robust intervals | arXiv lines 921-926, 940-964 |
| SDR witness P_D | re-run: SDR error <= 1.2e-16; ICE-TMLE -8.929e-3 (`always`), +2.213e-2 (`never`); control -1.79e-2/-1.88e-2 |
| Power 0.970 | delta 0.15625, sigma 2.574884, n 4,000: Phi(1.8779) = 0.9698 |
| MC SE of 95 % coverage at 1,000 reps | 0.0069 |
| `lmtp` SDR predictions unbounded | `predict(fit, ..., NULL)` returns without `bound` (`sl.R`) |
| `lmtp` folds = 1 | `make_folds` and `fold_list`: training = validation = all rows |
| lmtp regressions unweighted, theta weighted | `run_ensemble` passes no weights; `theta_dr` uses `task$weights` |
