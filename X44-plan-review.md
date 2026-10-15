# X44 plan review (plan rev 1.1, 2026-10-15)

Reviewer: plan-review subagent (Opus). Inputs read: `X44-plan.md` rev 1.1, `AGENT-BRIEF.md`,
cleverly-tmle `CLAUDE.md` at 1dd77126, `docs/roadmap.md` (X44, Eligibility),
`docs/architecture-invariants.md` (Theory and comparators),
`docs/technical-reference/sequential-baselines.md`, the conventions sections of
`longitudinal-tmle.md`, `src/cleverly/_refusal.py`, `src/cleverly/_inference_status.py`,
`src/cleverly/longitudinal/estimator.py` (refusal records), `tests/studies/fold_targeted_cvtmle.py`
(the zEpid Python-comparator precedent), and EconML 0.17.0 `econml/panel/dml/_dml.py` and
`inference/_inference.py`. The paper was not read here; every paper locator below is the plan's
section 7.

Review probes (EconML 0.17.0 venv, all under 4 GB, each under 2 minutes), saved in
`reviews/x44/`:

| file | what it shows |
| --- | --- |
| `review-econml-jacobian.py` | EconML 0.17.0 transposes the off-diagonal blocks of J when a node's coding is a vector (three-level node, two periods). Coefficient SEs differ from the correct sandwich by 0.27% and 0.44% on node 1. Scalar nodes (binary, continuous, any phi) agree to 4e-15 (`jprobe.py` variant in the scratchpad) |
| `review-m2-mutation.py` | law M, oracle q: mutation M2 (treatment nuisance on the period state) biases theta_2 by -0.089 (0.411 vs 0.5). A q-only Markov restriction with oracle e is not detected (0.5085) |
| `review-past-treatment-blip.py` | law V, n = 200,000, cross-fitted boosting: a full-history fit with phi_2 = (1, A1) recovers 1.557 / 0.508 / 3.553 (truth 1.56 / 0.50 / 3.56). A full-history fit with baseline-only phi reproduces DynamicDML's bias: 2.303 / 1.252 / 3.555 |

Counts: **0 BLOCKER, 8 MAJOR, 12 MINOR.** Verdict at the end.

## What is right

- The code audit of section 1 matches the source. The nuisances read the period-t row only
  (`train`, lines 43-97). Y is the last-period outcome. The final stage is the backward
  per-period OLS of `Y_adj` on `T_res ⊗ phi(X_0)` (lines 193-210). Weights are dropped with a
  warning (`fit`, line ~316). Folds: `cv` may be an iterable of (train, test) splits, so cleverly's
  folds can be passed to EconML exactly (docstring of `cv`; `GroupKFold` only for an integer).
- The static-sequence identity under blips that read only X_0 and that are linear in the treatment
  coding is correct (derivation in MAJOR-2). The blip-down identity E[Y(0)] = E[Y - sum_t
  gamma_t(H_t, A_t)] is correct under the SNMM and sequential exchangeability given H_t.
  Check on law S: E[Y] - 1.56 E[A1] - 0.5 E[A2] = 0 = E[Y(0,0)].
- MTPs, additive shifts and IPSI are not identified from the blips alone. The natural value of A_t
  under the policy depends on the policy's past (sum_t E[theta_t(X_0)'(A_t^d - A_t)] needs the law
  of A_t^d). That is right.
- The linear-remainder screen conclusion is right (MINOR-2 asks for the terms to be written).
- Native over wrapper is chosen on statistical merit (full-history conditioning, IC, folds, weights).
  That respects "best theoretical option".
- Section 3 rows are right. The Markov row is confirmed by the probe and by MAJOR-6's
  mechanism (the e-error enters at second order times theta_t, and the q-error times the e-error).

## MAJOR

### MAJOR-1. Decide 7.1 on merit: blip features of baseline *and past treatments* ship in this row

The plan restricts phi to X_0. That is a stronger structural assumption than the published theory
needs, and it is the assumption that fails on law V. Let phi_t(X_0, A_bar_{t-1}) be a declared
finite feature map of the baseline and the past treatments.

- Theory: supplement App A Assumption 2 allows phi of the full history, and Thm 8 gives inference
  for constant psi (plan section 7, Q1 and 7.1). Nothing new is needed for psi.
- Static contrasts: under a static regimen a the past treatments are fixed at a_bar_{t-1}, so
  E[gamma_t(H_t(a), a_t)] = E[phi_t(X_0, a_bar_{t-1})]' psi_t a_t. The counterfactual covariate
  law never enters. The contrast is a fixed linear functional of psi and E_n[phi_t(X_0, a_bar)]
  (linearity plus a fixed-dimension stack).
- Evidence: `review-past-treatment-blip.py` recovers every law-V contrast. The baseline-only
  full-history fit keeps DynamicDML's +0.74 bias, so full-history conditioning alone does not
  repair law V.
- Changed nuisances: for j > t the residualized regressor is Z_{j,t} = phi_j(H_j) ⊗ A_j -
  E[phi_j(H_j) ⊗ A_j | H_t], because phi_j reads A_t..A_{j-1}, which H_t does not hold. Each
  component is a regression of an observed variable on H_t (in the probe, E[A1 A2 | W, S1]).
  Section 5.2 step 1 and the IC must use these product nuisances. EconML cannot fit them, so W2
  parity covers baseline-only phi only.

Time-varying covariates L_t in phi: psi keeps Thm 8 inference, and E[Y(0)] (blip-down) is still
available. A static level or contrast then needs E[phi_t(H_t(a))], which reads the counterfactual
law of L_t. Two routes exist: Lemma 6 (inference only in arXiv Corollary 9), or a stack of psi with
`LTMLE` intermediate-outcome means E[phi_t(H_t(a))]. Neither belongs in this row.

Remediation. Scope row "heterogeneity" becomes: phi_t of declared baseline columns and past
treatments ships with blips, levels and contrasts. phi_t that reads time-varying covariates ships
the blips and the reference level E[Y(0)] only, if Eric wants that scope here. Otherwise refuse it
as in MAJOR-3. A nonparametric psi(x_0) is not offered. Law V then becomes a correctly specified
law when phi_2 = (1, A1) is declared. The expected-red negative control moves to a new law L whose
node-2 blip reads S_2 (an undeclared time-varying covariate). Keep law V with baseline-only phi as
a second negative control: it shows the declared-feature dependence.

### MAJOR-2. Section 2 contradicts 7.1, and the two headline identities need a written derivation

(a) Section 2 says the dynamic regimen value is "not identified from theta alone". Section 7.1 says
Lemma 6 identifies it. Both are true, but the table reads as a non-identification claim. Rewrite
the row: identified from the blips plus the observed-data law of the history under d (Lemma 6),
which this row does not estimate. Apply the same wording to MTP and IPSI rows.

(b) The read sources do not state the static-contrast identity for the SNMM: Lemma 1 is the linear
Markov model, and 7.1 notes "follow by linearity (not stated)". The blip-down level is stated
nowhere in section 7. Eligibility needs "a written record ... each step". Add this derivation to
the plan and to the technical reference, citing the App A blip definition and Assumption 1:

1. Blip: gamma_t(h_t, a_t) = E[Y(a_bar_{t-1}, a_t, 0) - Y(a_bar_{t-1}, 0, 0) | H_t = h_t,
   A_t = a_t] (later treatments at the reference).
2. Telescoping: Y(a) - Y(0) = sum_t [Y(a_bar_t, 0) - Y(a_bar_{t-1}, 0)].
3. Sequential exchangeability given H_t drops the conditioning on A_t, and iterated expectation
   over H_t(a_bar_{t-1}) gives E[Y(a)] - E[Y(0)] = sum_t E[gamma_t(H_t(a), a_t)].
4. When gamma_t reads only X_0 and a_bar_{t-1}, the expectation in step 3 is over X_0 only.
5. Blip-down: E[Y - sum_{j>=t} gamma_j(H_j, A_j) | H_t, A_t] = E[Y(A_bar_{t-1}, 0) | H_t, A_t].
   At t = 0 this gives E[Y(0)] = E[Y - sum_t gamma_t(H_t, A_t)].

State in the conditions that "linear in the coding" is an assumption only for continuous nodes,
and that a blip that reads past treatment is now allowed (MAJOR-1).

### MAJOR-3. Refusal reason codes per scope row

`DIFFERENT_ESTIMAND` means "the requested option changes the causal question" (`_refusal.py`). A
dynamic regimen asked of the structural estimator is the same question that `LTMLE` answers.
`INFERENCE_GAP` means "the estimate exists" (not true for a static contrast under a time-varying
covariate phi, because no point estimate is computed). `NO_ALTERNATIVE` is an alternative text, not
a reason code. Precedent: `IPW_MTP_REFUSAL` and `BASELINE_TILT_REFUSAL` in
`longitudinal/estimator.py` use `API_REDIRECTION` to the estimator that answers.

| request | code | alternative / roadmap |
| --- | --- | --- |
| dynamic rule, known stochastic plan, MTP / `Shift` | `API_REDIRECTION` | `LTMLE` or `SDR` with the regimen. If Eric wants the Lemma 6 structural route tracked, use `IMPLEMENTATION_GAP` with a new id instead |
| IPSI tilt | `API_REDIRECTION` | `IPSI` |
| static level or contrast with phi that reads time-varying covariates | `IMPLEMENTATION_GAP`, new id (Lemma 6 / Corollary 9, or the LTMLE intermediate-mean stack) | `LTMLE` or `SDR` for the regimen contrast |
| censoring (end-of-study outcome) | `API_REDIRECTION` to `LTMLE`/`SDR`. An IPCW g-estimator has estimated-weight derivative terms and needs its own theory, so open an id only if Eric wants it | |
| survival, competing risks, repeated outcomes | `API_REDIRECTION` to `LTMLE` survival / competing paths. Structural nested failure-time or cumulative models are different models, not extensions | |
| vector node with a continuous component | `IMPLEMENTATION_GAP`, roadmap X31 (as `LTMLE`) | |
| vector categorical node | in scope: joint-level one-hot, as `LTMLE` | |
| singular J block (no treatment variation given H_t) | `INVALID_DECLARATION` | |

### MAJOR-4. Write the influence curve and the status rule in full

Step 4 says "plus the mean terms". Write them, because two terms can vanish at special laws.
Let blip_t = a_t' Psi_t phi_t, psi = vec(Psi), the stacked score s_i(psi), and J = E_n[ds/dpsi].
The IC of psi is IC_psi,i = -J^-1 s_i.

| functional | IC_i |
| --- | --- |
| contrast C = sum_t (a_t - a'_t)' Psi_t phi_bar_t | sum_t (a_t - a'_t)' Psi_t (phi_t,i - phi_bar_t) + sum_t (phi_bar_t ⊗ (a_t - a'_t))' IC_psi_t,i |
| level L(a) = E_n[Y - sum_t A_t' Psi_t phi_t] + sum_t a_t' Psi_t phi_bar_t | (Y_i - sum_t A_t,i' Psi_t phi_t,i - mu_0) + sum_t a_t' Psi_t (phi_t,i - phi_bar_t) + sum_t (phi_bar_t ⊗ a_t - E_n[phi_t ⊗ A_t])' IC_psi_t,i |

Here phi_bar_t means E_n[phi_t(X_0, a_bar_{t-1})] at the regimen's past (MAJOR-1). With weights,
every E_n is the weighted mean, and the chain rule carries the known weight.

Status rule (missing from the plan):

| fit | status |
| --- | --- |
| cross-fitted (default), any learner | `influence_curve` under the structural model and Thm 8 rate conditions (o_p(n^-1/4) per nuisance, NeurIPS supplement; product rates in arXiv v5) |
| `n_folds=1`, every nuisance a `GLM` | `influence_curve` only if every GLM is correct, as in `sequential-baselines.md`. Doc note: the moment is consistent when every treatment nuisance is correct even if q is wrong, but the interval then needs the mechanism-score stack, which this row does not build. The bias with a wrong e_tt is theta_t E[(e - e_hat)^2] / E[T~^2] (probe: -0.089) |
| `n_folds=1`, data-adaptive learner | `adaptive_baseline_plugin`, or refuse with `IMPLEMENTATION_GAP` F35 as the baselines do. Pick one and state it |
| `weights_estimated=True` | `estimated_weight_plugin` |
| fewer than `MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS` | `few_cluster_plugin`. No study measures this estimator there, so say the floor is inherited from LTMLE and not measured |

Labelling: `influence_curve` with the structural label in the summary, the tables and each
contrast row, and the label must survive `save()`/`load()`. Do not take RM42b's `experimental`
status: the roadmap reserves it for unresolved evidence, and this method has published theory
(Thm 8) and a registered study. A model-conditional interval with `influence_curve` has a
precedent in the GLM baselines.

### MAJOR-5. The model check (5.3) needs scope, a rank rule and its own evidence

The stack is sound: both estimators are asymptotically linear on the same rows, and Cramér-Wold
gives the joint law (fixed-dimension stack). The difference has mean zero under the model. Missing:

- Scope: only discrete static regimens, and only when the `LTMLE` fit has `influence_curve`
  status. A continuous static dose has no LTMLE counterpart (not pathwise differentiable in the
  nonparametric model), so refuse the check for continuous nodes with `API_REDIRECTION`. That
  refusal should say the structural model is what makes the static dose regular.
- Joint Wald over the declared contrast vector, K - 1 degrees of freedom, with a rank check on the
  difference covariance (a saturated phi can make the two curves nearly equal). Use a declared
  eigenvalue floor; below it, report no test.
- Shared folds: one `Folds` object for both fits, and the same weights and clusters.
- Evidence: a type I error cell on laws S and H, and a power cell on law L whose exact-law power is
  computed in the design test from the declared contrast and SD (AGENT-BRIEF power-cell rule). W4 as
  a fast test asserts the population difference on law L (closed form), not a rejection.

### MAJOR-6. W2 parity: EconML 0.17.0 has a Jacobian block transpose for vector codings

`_fit_single_output_cov` fills block (t, j) of J with E[Z_{j,t} Z_{t,t}'], where the derivative of
equation t in theta_j is E[Z_{t,t} Z_{j,t}']. For a scalar node Z_{j,t} Z_{t,t}' = phi phi'
T~_{j,t} T~_{t,t} is symmetric, so the two agree. For a node coded as a vector (three or more
levels, or a vector treatment) they differ. `review-econml-jacobian.py` shows SE differences of
0.27% and 0.44%. The points agree because the final stage is per-period OLS.

Remediation:
- W2 asserts point parity on every node type. It asserts SE parity only where every node is scalar.
  On a three-level two-node law it asserts that cleverly's SE equals the correct sandwich, and that
  it differs from EconML's by the transposed-block amount (a documented difference). Recheck the
  orientation on the pinned wheel before this goes into a document.
- Add mutation M4: transpose the off-diagonal J blocks. W3 on a three-level two-node law must fail.
  A scalar-node law is blind to it.
- Contrast SE parity only with phi = 1: EconML's `effect_inference`/`ate_inference` treats X as
  fixed (`PopulationSummaryResults.stderr_mean`), so it omits the (phi_i - phi_bar) term.
- Make the folds and fits identical: pass cleverly's unit folds as EconML's `cv` iterable over the
  long rows. Repeat X_0 on every period row (EconML's nuisances read X_t too). Pad W with zero
  columns, and remove them on both sides with a `VarianceThreshold` step. Unpenalized logistic with
  an all-zero column has a singular Hessian. Use closed-form or tight-tolerance solvers
  (`LinearRegression`; logistic with `tol` near 1e-12). Otherwise 1e-8 is out of reach.
- Optional: report the transpose upstream (Eric's call).

### MAJOR-7. The EconML dependency cannot go in a pyproject extra used by CI; follow the zEpid precedent

EconML 0.17.0 requires numpy>=2.0.2, scikit-learn>=1.6,<1.10, numba, shap, lightgbm, sparse and
statsmodels. cleverly's floors are numpy>=1.24 and scikit-learn>=1.3, and CI runs 3.11 to 3.13 from
the `dev` extra and `uv.lock`. A "study extra" in `pyproject.toml` either enters the lock and CI or
is dead. The precedent for a Python comparator is `tests/studies/fold_targeted_cvtmle.py`:
`tests/canonical/zepid_cvtmle/` holds a `Dockerfile`, a pinned `requirements.txt` and a gated
container hash, and the study declares `reference=` with `comparison="matching implementation"`.

Remediation: put EconML in a pinned container under `tests/canonical/<x44 dir>/` (wheel sha256 as
in section 0). W2 becomes a fast test against committed EconML outputs (a fixture generated in that
container), not an `import econml`. The comparator phase is a Docker phase, so file it in TRACKER's
study queue for the local thread. Until it runs, declare `pending_reference`; per Eric's
2026-10-14 rule it does not block the merge. Replace "run in the Python phase" and "study extra" in
5.5.

### MAJOR-8. The study must cover each configuration the status claims, not only linear laws

5.5 runs linear learners on linear laws "so it runs in the cloud". Under "Theory and comparators",
each shipped repeated-sampling claim needs its own evidence, and study cost is not a reason to drop
a cell. Add:

| cell | why |
| --- | --- |
| cross-fitted data-adaptive nuisances on a law with nonlinear q and e (a shallow regularized booster or degree-2 logistic, per the brief's coverage note) | the default status claims Thm 8 with adaptive learners |
| a three-level node in a two-or-more-node law (calibration) | the only law where J's off-diagonal orientation matters (MAJOR-6) |
| past-treatment phi (law V with phi_2 = (1, A1)) | MAJOR-1 |
| law L (time-varying covariate modifier, undeclared): expected-red truth row owned by the structural label | negative control, replaces V |
| weighted and clustered calibration cells, if weights and clusters ship | each is a repeated-sampling claim (Eligibility "its own evidence"). Otherwise refuse them in this row |
| model-check size (S, H) and power (L) | MAJOR-5 |
| continuous dose (law C) with a static level at an interior dose | the semiparametric-only regularity claim |

The budget may then exceed the cloud VM. That is a scheduling fact, not a design input.

## MINOR

1. **Efficiency claim (5, "Why ship").** No theorem makes the unweighted g-estimator beat `LTMLE`.
   It is not the semiparametric efficient estimator in the SNMM (that needs variance-weighted
   instruments), and an inefficient estimator in a smaller model can exceed the nonparametric bound.
   Say "in probe law S, SD ratio 0.64 to 0.96". Optionally file locally efficient weighting as a
   future-investigations row.
2. **Linear-remainder screen (section 3).** Q4 is answered, so remove "to confirm". Write the
   remainder terms: (q_hat_t - q_t)(e_hat_tt - e_tt); theta_j (e_hat_jt - e_jt)(e_hat_tt - e_tt);
   theta_t (e_hat_tt - e_tt)^2. Every nuisance, including the product nuisances of MAJOR-1, is a
   regression of an observed variable on H_t, with no estimated index. The pattern does not apply,
   so no non-H1 cell is required. State that sentence in the technical reference as the brief
   requires.
3. **M1 needs a nonzero witness.** Dropping the sum_{j>t} adjustment matters only when theta_j != 0
   and Cov(A_j, A_t | H_t) != 0. The W1 law must have an A_t -> A_j path (directly or through L) and
   theta_j bounded away from zero. Compute the mutated limit in the test.
4. **M3 fails on blip and level rows only.** Static contrasts are invariant to the reference
   coding under baseline-only blips. W1 must assert the per-level blips and `ey_regimen` on the
   three-level node, or M3 passes.
5. **M2 is valid; do not add a q-only Markov mutation.** The e-only restriction gives bias
   theta_t E[(e - e_hat)^2]/E[T~^2] (probe -0.089, about 18 times the n = 400k noise). A q-only
   restriction is masked when e is correct (probe 0.5085). Size W5 so that the M2 limit exceeds the
   tolerance, and compute that limit in the test.
6. **Mean-term and level-term mutations.** Add controls that drop (phi_i - phi_bar) from the
   contrast IC (W3 fails on law H only) and drop the E_n[phi ⊗ A_t] derivative from the level IC
   (W3 fails when E_n[phi ⊗ A_t] != phi_bar ⊗ a_t). W3 must run on law H, where both terms are
   nonzero.
7. **Continuous doses.** A static dose outside the observed range at a node is pure model
   extrapolation. Refuse it with `INVALID_DECLARATION`, or warn and name the range. The page must
   say that the static dose level is regular only under the structural model (roadmap Eligibility,
   last "fails" example).
8. **Positivity diagnostics.** Thm 8 needs average positivity (E[T~ T~'] >= lambda I). Report the
   smallest eigenvalue of each diagonal J block and the share of rows with e_hat within a declared
   distance of 0 or 1. Refuse a singular block (MAJOR-3 table).
9. **Weights and clusters** qualify as natural extensions (chain rule for a known weight; a cluster
   as the unit). Fit each nuisance with the weights. Use whole-cluster folds. Use cluster-summed
   curves. Write the derivation lines in the contract.
10. **Calibration R.** "R = 2,400" must come from the design test, computed for each positive
    calibration cell (pass probability >= 0.90), not quoted from the brief.
11. **Name.** Prefer `StructuralNestedMean` (names the model the label states) with a one-call
    `snmm()` beside `gcomp()` and `ipw()`. This is a minor point; settle it before the docs.
12. **Section 6 ("map only") is adequate for the acceptance, with three fixes.** (a) Do not cite
    the plans probe in a reader-facing page: plans never enter cleverly-tmle, and readers cannot
    reach it. Use the closed-form law-V limit and a fast test with cleverly alone. Cite the Markov
    restriction to NeurIPS Thm 2 (plan section 7). (b) Record the native estimator in the future
    investigations grid with this review's design notes (MAJOR-1, MAJOR-6), so the reason not to
    ship stays findable. (c) Add the prose-ledger steps (`python -m tests.prose`, `--update`, judged
    rows) and `nox -s docs`.

## Answers to the five review questions

1. Target map: correct in substance. Fix the dynamic-regimen wording (MAJOR-2a) and add the
   derivation (MAJOR-2b). Time-varying features: past treatments are free (MAJOR-1). Time-varying
   covariates identify psi and E[Y(0)], but not the static contrasts without the counterfactual
   covariate law.
2. Assumption map: correct. Add the robustness note (point consistent when every treatment
   mechanism is correct; interval needs every nuisance at rate) and the remainder terms (MINOR-2).
   The linear-remainder pattern does not apply.
3. Design: native full-history g-estimator, yes. Phi of baseline and past treatments (MAJOR-1).
   Write the IC in full (MAJOR-4). The model-check stack is valid with the scope and rank rule of
   MAJOR-5. Weights and clusters are natural extensions, with their own cells (MAJOR-8). Codes per
   MAJOR-3. Status `influence_curve` with the structural label, not `experimental`. The choice is
   made on merit, except the study's cost-driven learner choice (MAJOR-8).
4. Witnesses: W1, W3 and M2 work with the nonzero conditions of MINOR-3 to 6. W2 needs the
   corrections of MAJOR-6. Add M4. EconML can condition on full history by zero-padded W, and its
   folds are reproducible through the `cv` iterable. EconML cannot sit in a CI extra (MAJOR-7).
   R comes from the design test.
5. Map only: adequate after MINOR-12.

## Verdict

**Implement after remediation** (if Eric picks "ship, restricted"). No finding needs a replan:
every MAJOR is a scope, specification or evidence change inside the recommended design. Settle
MAJOR-1 (phi scope) with Eric first, because it changes the nuisance set, the laws and the
negative control. If Eric picks "map only", section 6 is ready after MINOR-12.
