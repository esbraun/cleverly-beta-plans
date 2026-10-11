# F1 plan review

Reviewer: plan-review agent, 2026-10-02. Plan reviewed: `F1-plan.md` revision 1 plus its
"Orchestrator decisions (2026-10-02)" section. Worktree read at `6a55f038`
(`C:/Users/erics/Documents/Projects/cleverly-tmle-beta-f1`). The pinned `lmtp` 1.5.4 source was
read from `C:/Users/erics/Documents/Projects/cleverly-tmle/.tmp/lmtp-audit/R/` (`tmle.R`,
`density_ratios.R`, `utils.R`, `eif.R`, `theta.R`, `sl.R`). Díaz et al. (2023) was read from
`_x18_diaz.txt` (lines 28, 610, 658-660, 885).

## Verdict

The theory is right. The integrated recursion, the ratio $\prod q/\prod(gc)$, the observed-arm
offset, and one intercept fluctuation that moves every arm all agree with Díaz et al. (2023)
Theorem 3 after the randomizer is marginalized. They also agree with the `lmtp` `cf_tmle`
placement. Q1, Q2, Q3 and Q5 stand, with the corrections below. The comparator section (3.4)
does not work as written. Three independent defects would stop or invalidate the paired run
(findings 1-3). The exact-law evidence is blind to the two targeting components that vanish at
the truth (finding 5). One silent wrong-answer path needs a refusal (finding 6).

Severity counts: 6 Major, 3 Medium, 12 Minor.

---

## A. Comparator and study

### 1. The shared `lmtp` adapter refuses this run, and it cannot be edited. Major.

**Evidence.**
- `tests/canonical/lmtp_crossfit_adapter.R` calls
  `cf_density_ratios(task, learners_trt, FALSE, control, progress)`, so `mtp = FALSE` is fixed.
  With `mtp = FALSE`, `estimate_density_ratios` (`R/density_ratios.R`) multiplies by
  `followed_rule(natural, shifted, A_t, FALSE)`. That is `natural A_t == shifted A_t`
  (`R/utils.R` line 24). So lmtp's own ratio is **zero** on every copy whose shifted arm differs
  from the natural arm.
- `check_supplied_density_ratios` then stops when the supplied and estimated zero patterns
  disagree (`xor(density_ratios == 0, estimated == 0)`). The supplied ratio $q/g$ is positive on
  every row of a full-support policy. So the check stops `mix` on the first replicate. For `taper`
  no value of `mtp` passes, because node 1 needs the indicator zeros and node 2 must not have them.
- The first-node screen `|mean - 1| > 5 * sd / sqrt(nrow)` counts rows. Copies of one unit carry
  the same ratio, so with $R$ copies the spread is understated by $\sqrt{R}$. At 16 copies the
  threshold is 1.25 true standard errors, and a correct run stops in about 21 % of replicates
  ($2(1-\Phi(1.25))$).
- The adapter's sha256 is in `reference_sha256` of at least `categorical_ltmle`,
  `categorical_ltmle_crossfit`, `lmtp_clustered_tmle`, `lmtp_ltmle` and `lmtp_ltmle_competing`.
  `test_method_evidence.py::test_the_manifest_hashes_every_published_result` gates those hashes
  (`tests/unit/test_canonical_runner_parity.py` docstring). An edit is a regeneration of every one
  of those studies.

**Required plan change.** Add a new reference file, for example
`tests/canonical/lmtp_policy_adapter.R`. It may `source()` the shared adapter for
`lmtp_internal` and `fold_list`, which leaves that file's bytes unchanged. It builds `LmtpTask`,
calls `cf_tmle(task, supplied_ratios, ...)` and `theta_dr(..., fits_r = NULL, ...)` directly, and
does **not** call `cf_density_ratios`. That also removes the stacked $2Rn$-row classifier fits,
which are the largest R cost. It replaces the screen with a policy-aware one that runs on one row
per unit:
(i) the supplied ratio is zero exactly where $\pi_t(A_t \mid H_t) = 0$, from the transcribed
tables; (ii) the first-node mean is within 5 unit-level standard errors of one; (iii) every copy
of a unit carries the same ratio row. Keep the internal-locator checks. Add the new file and the
new runner to the study's module list and `reference_sha256`. State in 3.6 that no existing
reference file changes.

### 2. The 1e-6 pairing gate fails for a learner reason, and the fallback answers the wrong failure. Major.

**Evidence.**
- `R/tmle.R` `estimate_tmle` passes `ifelse(time != task$time_horizon, "continuous", ...)` to
  `run_ensemble`. `R/sl.R` maps `"continuous"` to `gaussian()`. So with `SL.glm`, lmtp fits
  **ordinary least squares** at every node before the last. Only the last node is a binomial GLM.
- The plan's cleverly learner is `LogisticRegression(C=1e6)`. Scikit-learn's logistic classifier
  refuses fractional targets (`tests/studies/fractional_glm.py` docstring), so it cannot be the
  pseudo-outcome learner at all. The categorical precedent uses `QuasiBinomialGLM` for both
  (`categorical_longitudinal_common._learners("primary")`). A logistic fit and an OLS fit at node 1
  do not agree at optimizer tolerance even when the column spans agree.
- The committed categorical study shows what the precedent pairing achieves: the mean absolute
  paired difference in `estimate` is 0.006 to 0.015 by estimand
  (`tests/canonical/categorical_ltmle/replicates.csv.gz`, read with `float_precision="round_trip"`).
- The plan's fallback (switch to a one-draw reference) is decided for "a reason that cannot be
  repaired" in the replication. A learner mismatch would trip the gate, and the fallback would
  then discard a valid pairing.

**Required plan change.** For the primary cells and the smoke gate, set
`outcome_learner=QuasiBinomialGLM()` (matches the binomial `SL.glm` at the last node) and
`pseudo_learner=LinearRegression()` (matches the gaussian `SL.glm`). Cleverly clips to
`[0, 1]` and lmtp bounds at `1e-5`. The law's outcome probabilities lie in `[0.25, 0.75]`, so
state that neither bound binds and assert it in the smoke run. With these learners the `mix` paired
difference is a real exactness witness, and the 1e-6 gate is meaningful. Keep `taper` read
under the default margins (stratified versus pooled at node 2, as the plan says). Rewrite the
fallback trigger: the gate failure must first be diagnosed against learner, bound and
convergence differences. The fallback applies only if the replication identity itself is shown
false.

### 3. "One draw plus the $q/g$ ratio" is not Theorem 3 verbatim. Major.

**Evidence.** With $\varepsilon_t$ in $L_t$ (Díaz et al. 2023, p. 849, `_x18_diaz.txt` line 610),
the recorded regime is the deterministic rule $d(h_t, \varepsilon_t)$. Its Theorem 3 ratio is
$g^d/g = 1\{A_t = d(H_t,\varepsilon_t)\}/g_t(A_t \mid H_t)$. Section 3.4 pairs one shifted draw
with the integrated ratio $q_t/g_t$. That hybrid is consistent, because its curve has conditional
mean $E[D_{aug}\mid O]$, but it is neither estimator. The plan uses the label "recorded randomizer"
for it in 3.4 and in the fallback.

**Required plan change.** Correct the text in 3.4. Redefine the fallback as the native `lmtp`
recorded-randomizer run: one shifted draw per unit, `mtp = FALSE`, and the supplied exact ratio
$1\{A_t = A^*_t\}/g_t$. That run goes through the **existing** adapter unchanged. Its zero pattern
equals lmtp's own `followed_rule` pattern, so `check_supplied_density_ratios` passes. Name it
"recorded randomizer (Theorem 3 as stated)" in `REFERENCE_METADATA` if it is used. The
`randomizer_projection` property cell already uses the correct recorded form (a cleverly rule
regimen that reads $\varepsilon$), so the cell stays as planned.

### 4. Four copies suffice. Sixteen is not needed. Minor.

**Evidence.** `R/tmle.R` builds `under_shift_*` from the natural history and replaces **only**
the current arm. So node $t$'s shifted prediction never reads $A^*_{s<t}$. The integrated identity
needs only the per-node marginal: across the copies of a unit, node $t$'s arms must occur in
proportion $q_t(\cdot \mid H_t)$, where $H_t$ holds the natural earlier arms. With $R = 4$ copies
and arm$_t$(copy $c$) taken from row $c$ of a per-node allocation table, the node $t-1$
regression (GLM score linear in the outcome, identical design rows across copies) sees
$\tfrac14\sum_c m^*_t(A^*_t(c)) = \sum_j q_t(j)\,m^*_t(j)$. The joint law of the copies across
nodes never enters. The same argument covers the final mean and the unit average of `eif`
(`R/eif.R`: $\sum_t r_t(\text{shifted}_{t+1} - \text{natural}_t) + \text{shifted}_1$).

**Required plan change.** Use $R$ = the least common denominator of the policy tables (4 here),
independent of $T$. Keep the transcription gate's check that each node's allocation reproduces
$4q$ exactly for every history cell. Reduce the R runtime estimate accordingly. Passing `id` =
unit is harmless (single `SL.glm`, NNLS weight one) and keeps the clustered `ife` standard error
equal to the unit-level one. Keep it.

### 5. The exact-law tests cannot see the per-arm update or the loss-weight numerator. Major.

**Evidence.** T1-T7 use the saturated `CellProbabilities` learner on the exact law. There the
initial regression is the truth. Each node's score
$\sum w R_t (Z_t - m_t(A_t))$ is already zero, so the solved $\epsilon_t$ is zero for **any** loss
weight. Two components then vanish:
- whether the carried marginal uses the targeted per-arm predictions $m^*_t(j)$ or the
  initial $m_t(j)$;
- whether the fluctuation's loss weight carries the policy numerator ($wR_t$) or only $1/g$.

M1 changes the curve and so T2 sees it. But a mutation of the *loss weight alone* (clever kept
correct in the curve) is invisible to T1 and T2. CLAUDE.md ("Exact-law checks are blind to
terms that vanish at the truth") requires a nonzero witness for each.

**Required plan change.** Add T5b. Fit the exact law with a misspecified initial regression
(`DummyRegressor` or main effects `QuasiBinomialGLM`) and the exact mechanism. Assert
$|\epsilon_t| > 0.05$ at each node (the nonzero witness). Assert that a longhand solve of the
weighted logistic score with weight $wR_t$ and offset $m_t(A_t)$ reproduces $\epsilon_t$ to 1e-10.
Assert that `step.value` equals $\sum_j q_t(j)\,\mathrm{expit}(\mathrm{logit}\,m_t(j) + \epsilon_t)$
and that $P_n D^* = 0$ to 1e-10. Add mutations M8 (carried marginal from the initial per-arm
predictions) and M9 (loss weight $w/g$, curve unchanged), each shown to fail T5b. Extend M2 to
node 1, so that a plug-in from the observed-arm prediction also fails.

### 6. An arm with policy mass but no fitted rows is extrapolated without a warning. Major.

**Evidence.** At a policy node the pooled regression predicts every level $j$ with
$q_t(j \mid h) > 0$ (2.3). `_require_regimen_followers` refuses only an empty fit set. The
mechanism preflight (`_check_categorical_fold_support`) checks the mechanism's training rows, not
the outcome regression's rows. Under the support mask, a level can be absent from `fitted_on`
(for example, after earlier rows leave the support, or in one outer fold's training complement).
The design column of that level is then all zero. A GLM returns the reference-level
prediction, and `CellProbabilities` returns its global default. The residual terms of $D^*$ read
only observed arms, so the curve cannot see the bias. The deterministic path has no such case,
because it predicts only the arm its fit rows hold.

**Required plan change.** Add refusal R11, raised before any outcome learner (in
`preflight_terminal_outcomes` and at each node in `_fit_node_regression`, per outer training
fold). Trigger: a level $j$ with $q_t(j \mid H_t) > 0$ on some `at_risk` row and no row of
`fitted_on` at $A_t = j$. Class: `LongitudinalError`. Its message names the regimen, node, level,
fold and the cross-fit remedy (`_CROSS_FIT_NODE_REMEDY`). Add a pinned pre-fit test with a learner
that raises when fitted.

### 7. The study learners, controls and truths need four corrections. Minor.

- The `double_robustness` wrong mechanism in the categorical precedent is
  `DummyClassifier(strategy="prior")` (`_learners`, `g_correct` false), not
  `BinaryComplementMechanism`. Follow the precedent, or justify the change in the record.
- Before declaration, add exact-law separation tests in the pattern of
  `test_each_rule_mutation_has_large_exact_law_separation`. One covers the `policy_necessity`
  uniform control. One covers the `both_wrong` cell. Each must clear its margin on the exact law,
  so that a green control is evidence and not luck.
- `survival_calibration` needs a truth. `tests/discrete_law_survival.py` has no policy functional.
  Add `functional_policy` for that law in the new law module and use it for the truth. Then T9 and
  the cell read one definition.
- The primary learners follow finding 2. State that `learner_folds=2` has no effect for these
  learners.

---

## B. Theory and design decisions

### 8. Theory check: the estimator is Theorem 3 integrated. No defect.

Checked against Díaz et al. (2023) p. 849 (randomizer conditions (i)-(ii), $\varepsilon_t$ in
$L_t$), p. 850 (P-dependent $d$ excluded), Assumption 2 (`_x18_diaz.txt` line 658), and the lmtp
code above.
- **Recursion.** Averaging $m_{t+1}(d(\cdot,\varepsilon_{t+1}),h)$ over a known law of
  $\varepsilon_{t+1}$ gives $\sum_j q_{t+1}(j\mid h)\,m_{t+1}(j,h)$, which is plan 1.2.
- **Ratio.** $E_\varepsilon[1\{a = d(h,\varepsilon)\}] = q(a\mid h)$, which gives
  $R_t = \prod_{s\le t} q_s/(g_s c_s)$.
- **Curve.** It is $E[D_{aug} \mid O]$, and its sum matches `R/eif.R` with integrated
  pseudo-outcomes.
- **Targeting.** The offset is $m_t(A_t,H_t)$, the loss weight is $wR_t$, and one intercept moves
  every arm. This matches `fluc`/`update` in `R/tmle.R`, and `apply_logistic` moves `observed` and
  every `arms[j]` along one step. So `targeted.observed` equals `targeted.arms[A_t]` bit for bit.
- **Score.** Each node solves $\sum wR_t(Z_t - m^*_t(A_t)) = 0$. With the plug-in
  $\bar m^*_1$, that gives $P_n D^* = 0$.
- **Cross-fitting.** Fold recursions carry the untargeted marginal, and the parent stitches
  per-arm predictions. That is Section 5.2 Steps 1-4 with the integrated functional.

**Q2 (the policy reads earlier treatments).** It is correct. $H_t$ contains $\bar A_{t-1}$. In the
sequential regression formula, node $t-1$ conditions on $A_{t-1} = a$ and then integrates $a$
over $q_{t-1}$. So evaluating $q_t$ at the observed earlier arm evaluates it at the drawn arm.
This is also what lmtp does (`stack_data` and `under_shift` keep natural past arms).
Identification needs Assumption 2, not Assumption 3, because the frame never holds $A_t$.
Positivity needs $g_t(a\mid h)c_t(h,a) > 0$ wherever $q_t(a\mid h) > 0$ on reachable histories.
That condition is as the plan states. Decision: accepted.

**Q1 (pooled regression).** Accepted. On a saturated learner pooled and stratified designs give
the same fit (the partition is by distinct design row). Under a main-effects GLM the pooled form
is additive in the arm, as lmtp is. The design adds earlier **policy** arms only. That is correct,
because label and rule arms are functions of the design columns on the support rows (the
`history_design` docstring argument).

**Q5 (drop rows outside the policy support).** Accepted. The rows dropped at node $t$ have
$R_t = 0$, and no later recursion needs their histories. Keeping them, as lmtp does, is also
valid. See finding 9 for the consequence for M7.

**Q3 (point-mass collapse).** Accepted with the corrections in finding 10.

### 9. M7 is not a mutation control, and T1/T2 have no partial-support plan. Medium.

**Evidence.** Plan Q5 says both mask choices are valid. On the saturated exact law, keeping
$q=0$ rows in later regressions does not change any prediction at an arm with $q>0$. Their
curve terms are zero because $R_t = 0$. So "support mask ignored" passes T1 and T2. Only the
"wrong filler" variant fails, and that variant is a constructed defect, not the alternative a
reader would choose. Also, every T1/T2 plan uses a full-support policy (`max(q) <= 0.5` on every
cell). So the zero-cell branch of `intervention_density`, the masks and the ratio has no
exact-law check.

**Required plan change.** Drop M7. Add plan `partial` to T1 and T2. Its node-2 policy has zero
cells that are not one-hot (for example $(\tfrac12,\tfrac12,0)$ in some cells), so that the support
mask removes rows at node 2 and the node-1 regression is unchanged. Add structural assertions:
`trained_on` excludes exactly the rows with $\pi_t(A_t)=0$; `clever` is zero there; the next
node's `at_risk` excludes them. Add one mutation that *is* a defect: the ratio numerator uses
$q_t$ at the wrong arm (the arm of the support mask, not of the residual). T2 must fail on
`partial`.

### 10. T6b's GLM tolerance is false for a non-constant point mass. Medium.

**Evidence.** On the stochastic path, the outcome design at node $t$ holds the current-arm block
and earlier policy blocks. The collapsed rule path omits them. For a point mass that follows a
covariate rule, such as $1\{L_2 = 1\}$, the block is a nonlinear function of the design. A GLM
fit then changes, which the `history_design` docstring states ("A genuinely dynamic rule would see
a difference"). `LogisticRegression` also cannot fit the fractional pseudo-outcome (finding 2).

**Required plan change.** T6b keeps the 1e-12 saturated-learner identity for both a constant and
a covariate-dependent point mass. Its GLM arm uses a point mass at a constant label and
`QuasiBinomialGLM`, and states why only that case is equal. Under collapse, the plan fingerprint
must stay exactly `fingerprint_array(plan.values)` when no policy entry remains (T6a). Finding 17
covers fingerprints for plans that keep a policy. Collapse is decided by exact equality (every
reachable row has one entry `== 1.0` and the others `== 0.0`), not by a tolerance.

### 11. Q4: MSM over policy cells costs little and uses only standard steps. Implement it in F1. Medium (decision).

**Evidence.** The public `msm=` path is single-fold. `LTMLE` refuses `msm=` above one fold, so
`_crossfit_msm` is engine-only. In `fit_regimens_msm.one_pass`, each cell's node inputs come from
`prepare_node`. Then one stacked `solve_fluctuation` runs, and each cell carries
`targeted[position]`. A policy cell needs three things:
1. `prepare_node` returns the per-arm predictions and the numerator-bearing loss weight. F1
   builds both anyway, because the single-fold path calls `prepare_node`.
2. The per-arm predictions travel with the stacked step through the existing `carry=` argument
   of `solve_fluctuation`. Each policy cell passes `(InitialFit(m_obs, {j: m_j}),
   Submodel(fluctuation_design[:, k, :], {j: same}))`, and `fluctuation.carried` returns them
   moved by the same steps.
3. `_raw_first`, `_cell_fit` and `_influence` read `step.value` for the plug-in and keep
   `step.targeted` for the residual.

The MSM design and weights are functions of `(label, horizon, frame)` (`_call`). They do not read
the plan. The projection is a fixed-dimension stacked estimating equation, and the curve is
$M^{-1}\sum_c h\varphi[\ldots]$ with the policy cell's own bracket. Each step is on the Eligibility
list. No new limit theorem is needed.

**Decision (recommended).** Implement MSM with policy cells in F1 on the public single-fold path.
`_crossfit_msm` raises an internal `CapabilityError` for a policy cell. That function is not
publicly reachable, so no user refusal is added and nothing goes to X27. R1 is deleted. Evidence:
- an exact-law Gateaux test with a non-saturated projection over `low`, `mix` and `taper`
  (extend `tests/unit/test_influence_gateaux_longitudinal_msm.py`);
- a saturated-projection reduction to the per-policy fits at 1e-12;
- the M8 mutation applied to the MSM carry, which must fail;
- one `msm_policy__interval_calibration` property cell in the F1 study.

The cell goes in the F1 study and not in `canonical_longitudinal_msm`, so that no registered
study moves. Cost estimate: under 100 lines in `msm.py`, plus tests. If the implementer finds a
step that is not covered above, fall back to the orchestrator's X27 decision, with R1 naming X27.

### 12. Rules after a policy node cannot read the drawn arm. Minor.

Rule frames exclude earlier treatments (`regimen.py` module docstring). Under a policy plan the
earlier arm is random, so "draw at node 1, then continue the drawn arm" is a natural
deterministic rule at node 2. It is expressible today only as a one-hot `Stochastic` node that
reads the policy frame and collapses to a rule (Q3). **Required:** document this route in
`user-guide/longitudinal.md` and in the `DynamicRegimen` docstring. T13 asserts that a one-hot
"continue" policy collapses and equals the fit of a hand-written equivalent rule on a law where
the earlier arm is recomputable. Rule frames stay unchanged.

### 13. Q6: bounding the denominator alone shrinks benign ratios. Minor.

With $\prod q$ small and $\prod gc$ below `lower`, the bound divides by `lower` although
$R_t$ is moderate. For example, $\prod q = \prod gc = 0.001$ gives $R_t = 1$ unbounded and $0.1$
bounded. The decision keeps the `CalcCumG` meaning and the point-treatment practice, so it
stands. **Required:** the "Known stochastic policies" section states that `g_bounds` bounds the
denominator, that a truncated cell does not imply a large ratio, and that `share_truncated`
counts denominator truncation. T15 includes one cell where the bound binds and the ratio is below
one.

### 14. The policy frame should not hand `None` to user code on unreachable rows. Minor.

2.1 evaluates the policy on every row with `None` for a missing earlier treatment. Code such as
`h["A1"].str.startswith(...)` or a dictionary lookup raises on `None`, and R4 then reports an error
for rows that are never read. `history_frame` zero-fills unreachable covariates for the same
reason. **Required:** fill a missing earlier treatment with the node's first sorted level on
unreachable rows, document it beside the zero fill, and keep overwriting those rows' densities
with zero.

---

## C. Implementation completeness

### 15. `prepare_node` and `NodeInputs` are missing from the change list. Minor.

`fit_regimen` reaches `_clever_covariate` through `prepare_node`, and so does the MSM path.
**Required:** C1 lists `prepare_node` (computes the numerator from `plan.intervention_density`
and passes it), `NodeInputs` (gains `initial_by_arm`, `marginal`), and `fit_mechanism` docstrings
(`Mechanism.treatment` "earlier treatments set to what the regimen would have assigned" is false
at policy nodes). Also list `RegimenFit.cumulative` and `_longitudinal_stagewise` docstrings, which
state that `step.clever` is `1 / cumulative` on the followers. Correct one inaccuracy:
`_consumed_prefixes` does not call `regimen_masks` (`estimator.py` 2751-2787). The replay sites
that need `plan.masks` are `_risk_set_hint` (`followed_through(plan.values, ...)`) and `msm.py`
line 655 (finding 11).

### 16. The new law module reuses the name `Q`. Minor.

`tests/discrete_law_longitudinal_multivalue.py` already defines `Q` as the outcome regression
$P(Y=1\mid\ldots)$. **Required:** name the policy tables `POLICY1` and `POLICY2`, in
`ARM_LABELS` order, with a docstring that names the order. The transcription gate compares them
with the R tables by label.

### 17. The fingerprint should record which node holds the policy. Minor.

`fingerprint_array(plan.values, *(p for p in plan.policy if p is not None))` drops the node
position. **Required:** with a policy present, pass `fingerprint_array(plan.values, *plan.policy)`.
`fingerprint_array` hashes `None` as a marker (`provenance.py` line 60). With no policy, keep
`fingerprint_array(plan.values)` exactly (finding 10).

### 18. T7 needs two details. Minor.

The recorded rule at node 2 cannot read $A_1$, because rule frames exclude earlier treatments.
On the followers $A_1 = d_1(W, E_1)$, so the rule recomputes it from `W` and `E1`. State this.
Put `E1` in $L_1$ (`time_varying=[["E1"], ["L2", "E2"]]`). Fit the integrated estimator on the
512-row base law and the recorded estimator on the 8,192-row augmented law. Then compare the
curves cell by cell.

### 19. The reuse hook for X12 and X19 is shaped wrong. Do not build it now. Minor.

The `_NodeIntervention` protocol (2.10) gives a node a known
`density_at_observed`. For an X12(b) categorical MTP, the numerator
$g^d(a\mid h) = \sum_{a': d(a',h)=a} g(a'\mid h)$ reads the fitted mechanism. Its carried value
reads the natural $A_t$, which the F1 frame excludes by design. For X19, $q$ is a function of $g$.
A protocol fixed now would be rewritten by both items. **Required:** keep the F1 helpers factored
as private functions: the numerator at the observed arm, the per-arm design, the carried
functional, and the support mask. Do not add the protocol. In the X12 and X19 roadmap sentences,
name the helpers and say that the numerator must accept `Mechanism.treatment_observed` (the
`(n, K)` matrix that already exists).

### 20. T16 replay witness: keep it, and add a fallback. Minor.

RM36 reached `max abs diff 0.0` on committed rows (`RM36-progress.md` line 19), so the test is
feasible in this environment. **Required:** run it after the merge of X25 and every study X25
regenerates. If a committed-row replay is nonzero for a reason that predates F1, run an A/B
replay of `origin/main` against the branch in the same venv, and record both. Also cover
`canonical_longitudinal_msm` and its properties if finding 11 is adopted.

### 21. Docs and roadmap. Minor.

- If finding 11 is adopted, F9 drops X28 and the R1 text. X27 is unchanged. The evidence row and
  `longitudinal-tmle.md` list MSM over policy cells as supported, with its evidence.
- F9 also removes the requests-table row at `docs/roadmap.md` line 113, and rewrites the link in
  the X18 table at line 317.
- The `Stochastic` class docstring states columns "in `arm_codes` order" and a covariate frame.
  The node use needs the `treatment_levels[t - 1]` order and the policy frame. F6 lists it.
  Say both in one Parameters entry, not in a second class.
- Correct the acceptance text inherited from X18 ("`lmtp` has no direct comparator") in the
  delivered docs, citing the replication pairing and its gate.

---

## Decisions summary

| question | decision |
| --- | --- |
| Q1 pooled regression | accepted |
| Q2 earlier treatments in the policy frame | accepted; Assumption 2 suffices; finding 12 documents the one-hot route for rules |
| Q3 point-mass collapse | accepted with exact-equality trigger and the T6b restriction (finding 10) |
| Q4 MSM | implement in F1, single-fold path (finding 11); otherwise X27 as the orchestrator decided |
| Q5 drop rows outside the support | accepted; M7 replaced (finding 9) |
| Q6 denominator bound | accepted; document the distortion (finding 13) |
| Q7 comparator | new adapter file, 4 copies, matched learners, policy-aware unit-level screen (findings 1, 2, 4); fallback is native recorded-randomizer lmtp through the existing adapter (finding 3) |
| new refusal | R11, an arm with policy mass and no fitted rows (finding 6) |
| new evidence | T5b misspecified-initial witness with M8 and M9 (finding 5); `partial` plan (finding 9) |
