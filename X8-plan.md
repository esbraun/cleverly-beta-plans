# X8 plan: stratified incremental, MSM, natural-course and DR-TMLE targeting (rev 2)

Row: `docs/roadmap.md#x8-stratified-incremental-and-msm-targeting` (priority 3.4 on main; X18
moves it into priority 1 with readiness "published support; finite-partition extension"; derive
the final number from the merged file). Verdict: X18 part (i), `X18-plan.md` Section 1 (i),
"qualifies, high", with `DRTMLE` strata folded in. X18 review finding 7: the contract states the
inherited conditions.

Rev 2 adopts all 22 findings of `X8-plan-review.md` and the orchestrator's decisions: R1 not an
objection; R2 blocks-only stratum fluctuation plus the shipped marginal solve; D3 every DR route
through a stratified `_reduced_column`; the stratum rank check reuses `check_projection_rank`; the
in-sample `ey_obs` strata refusal is lifted here (F5). See "Review disposition" at the end.

Worktree: `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x8`, branch `agent/beta-x8`, at
origin/main `6a55f038`. Venv: `<wt>/.venv/Scripts/python.exe` (`PYTHONPATH=` empty; probe confirmed
`cleverly.__file__` under the worktree).

Merge order: RM36 -> X20 -> X18 -> F4 -> X23 -> F20 -> **X8**. Implementation starts with
`git merge origin/main` after F20 lands. Line numbers below are at `6a55f038`; re-grep after the
merge (checklist A2).

---

## 1. Scope, contract, Definition of done

### 1.1 What ships

| request today | refusal today (`6a55f038`) | after X8 |
| --- | --- | --- |
| `TMLE(incremental=...)` with `strata=` | `_stratified_alternation_refusal("ipsi")`, `tmle.py:351-370`, via `refuse_stratified_targeting` (`tmle.py:373-426`) | fits; stratum means and contrasts per tilt |
| `TMLE(msm=MSM(..., link="log" or "logit"))` with `strata=`, discrete arms | `_stratified_alternation_refusal("msm")` | fits; stratum coefficients (blocks-only fluctuation) and marginal coefficients (shipped marginal solve) |
| `TMLE(msm=MSM(..., doses=...))` with `strata=`, any built-in link | `tmle.py:416-420` | fits (identity: pooled blocks; link: as the discrete link case) |
| `DRTMLE(guard=non-empty)` with `strata=`, on every DR route: complete data (binary, multi-arm), D&vdL missing outcome (binary, F4 K-arm), X23 composite (missing outcome, missing treatment) | `_stratified_alternation_refusal("mean")` via `DRTMLE._check_drtmle` (`drtmle.py:1214`); after F4/X23, their own strata sentences citing X8 | fits; reduced regressions fitted inside each stratum by `_reduced_column` |
| in-sample `TMLE` `ey_obs` (natural-course mean with missing outcomes) with `strata=` | `_resolve_natural_course_contract`, `tmle.py:1967-1968` ("baseline strata are not implemented"); F20 rewrites it to cite X8 (`F20-plan.md:135,176,349`) | fits; also F20's joint in-sample PAR/PAF route if its "no index slicing" assertion lifts with `_stratum_estimates` (B6) |
| `CausalStudy.identify` for `IncrementalMean`, `IncrementalEffect`, `MSMProjection` (link or dose), `NaturalCourseMean` with missing outcomes, and `DRTMLEMethod()` on a stratified design | `study.py:2283-2290` | admitted |
| `simulated_confounding` on a stratum alias of a stratified incremental, MSM (link or dose) or `DRTMLE` (any guard) fit | `_simulated_confounding_incremental.py:28-31,75`; `_simulated_confounding_request.py:474-484, 494-507` | replays (a full refit). This is the replay audit that the X8 section names |
| already shipped, no registered evidence: stratified identity-link discrete MSM | accepted | first registered cells, paired with tmle3 `Param_MSM` per stratum (Section 3) |

Out of scope, each with an accurate reason and an owner (Section 2.9):

- `targeting_scheme="fold"` with strata: a fold-local update (Eligibility objection; `lmtp`
  `9996b04`).
- `cv_evaluation=True` with strata (`tmle.py:1316-1322`): a pooled update with fold evaluation,
  **not** a fold-local update. It applies to every stratified target, arm targets included, so it
  is not X8-specific. It needs per-fold stratum shares and a stratum-indexed fold average, which
  are unwritten. New owner row (Section 2.9).
- Cross-fitted `ey_obs` with strata: its second-moment variance term needs a stratum form; F21
  takes it (F21 row text gains this case, E4).
- Learned rules (F27); `LTMLE` (no stratum container).

### 1.2 Contract (five-part order of X18 finding 16)

1. **Base results and locators.**
   - Incremental: Kennedy (2019), *JASA* 114(526):645-656. arXiv v3 locators: Section 3.1,
     Equation (1); Theorem 1 (identification without positivity, Section 3.2); Theorem 2 (the
     efficient influence function, Section 3.3); Theorem 3 (conditions, Section 4.3). The package
     inherits **Theorem 2's influence function** and Theorem 3's conditions. Its `ipsi` estimator
     is the shipped TMLE construction (`fluctuation/mechanism.py`), not Kennedy's
     estimating-equation estimator. Record the published JASA locators at A5.
   - MSM: the parameter is the package's least-squares projection
     (`docs/technical-reference/msm-projections.md`; `msm_coefficients`,
     `inference/influence.py:1507`). Rosenblum and van der Laan (2010), *Int. J. Biostat.* 6(2),
     Article 19, supply the TMLE argument for an MSM with baseline `V` only. Their projection uses
     the binomial deviance (canonical score), so they are not cited for the parameter.
   - Natural-course mean with missing outcomes: Díaz, Carone and van der Laan (2016), as the
     shipped scalar `ey_obs` contract cites it.
   - DR-TMLE: Benkeser, Carone, van der Laan and Gilbert (2017), *Biometrika* 104(4), Section 3.2,
     Theorem 1; Díaz and van der Laan (2017), Theorem 2 (F4 route); X23's composite-indicator
     contract.
2. **Steps.**
   - A finite partition (Eligibility table). For a fixed partition `S` of adjustment columns
     with `P(S=s) > 0`, the stratum parameter is the marginal parameter of the law of `O` given
     `S = s`. Its full-model gradient is `1{S=s}(phi_s - psi_s)/P(S=s)` for a mean-type target
     (`_stratum_estimates`, including the mass term), and `1{S=s} D_s / P(S=s)` in general.
   - A fixed-dimension stack of the stratum and marginal estimates on the same rows. Each is
     asymptotically linear with its own curve, so the stacked-curve covariance holds even when the
     marginal and stratum estimates come from different targeted `Q*` (link MSMs).
   - Stratified MSM coefficients are the coefficients of one shipped MSM with the expanded design
     `phi_S(a, W) = (1{S=s} phi(a, V))_s`, because the projection loss separates by stratum. This
     identity is the exact-law oracle (W-M1).
   - Linearity for marginal incremental, natural-course and DR means: `psi = sum_s P(S=s) psi_s`.
   - **DR-TMLE marginal under strata.** The marginal estimate of a stratified DR fit uses
     reductions conditional on `(g_n(W), S)`, a finer sigma-field than Theorem 1's `g_n(W)`.
     Theorem 1's iterated-expectation argument needs only that the weights in (9) and (10) are
     measurable in the conditioning sigma-field, and the univariate rate conditions hold per
     stratum for a fixed number of strata. So the marginal of a stratified DR fit is valid and is
     **not** equal to the unstratified DR estimate. This is the convention of the shipped arm
     strata. `dr-tmle/supported-estimands.md` states it.
3. **Objection search.**
   - X8's "dose-indexed strata semantics" note: a design note. The continuous covariate divides by
     `g(a | W)`, and `S` is in `W`.
   - Kennedy (2019), arXiv v3 Section 6, page 20: "In future work we plan to pursue various
     extensions ... (ii) estimation of how mean outcomes under different interventions vary with
     covariates (effect modification)". Reading: an unaddressed conditional curve in covariates,
     not a recorded defect of a fixed finite partition. **Not an objection** (R1, confirmed by the
     review). Record the published locator at A5, and the quote on the verdict page.
   - No other source read records the step as open.
4. **Inherited conditions.** Inside each stratum, the base result's conditions: Kennedy Theorem 3
   (bounded multiplier set; bounded outcome; consistent variance; the product rate
   `(||m_hat - m|| + ||pi_hat - pi||) ||pi_hat - pi|| = o_P(n^-1/2)`); for MSMs a full-rank stratum
   Gram (or Jacobian) and positivity of `g` (or the density) where `h > 0`; for DR-TMLE the
   Theorem 1 conditions with reduced regressions consistent inside the stratum; for `ey_obs` the
   shipped MAR and observation-positivity conditions inside the stratum. A fixed number of strata,
   each with `P(S=s) > 0`. Empirically, each stratum's score equations must have finite roots
   (Section 2.3: an arm absent from a stratum refuses).
5. **Acceptance.** Section 3 and the items below.

### 1.3 Definition-of-done items

- [ ] DoD-1 registry: stratum aliases come from `stratum_alias` (`targets/base.py:136`); no new
      stem. `tests/unit/test_registry.py` passes unchanged. Extend `evidence.md` rows (`ipsi`,
      `msm`, the natural-course row, the DR-TMLE row, and the strata variant row RM36 adds) with
      the new exact-law tests and what none can see.
- [ ] DoD-2 every well-posed composition still refused has a pre-fit test pinning the refusal and
      message (Section 2.9; `tests/unit/test_refusals_before_the_nuisance_fit.py` rewritten).
- [ ] DoD-3 a failing nonzero witness or replacement mutation for every stratum mask, block,
      `beta_s`, mechanism block, `p_s` un-scaling, embedding and stratum reduction (Section 3.1).
- [ ] DoD-4 architecture invariants: influence curves in the shared inference layer; no axis
      mixing; nested fluctuation sub-records as `projection=` and `mechanism=` already do.
- [ ] DoD-5 reader-facing docs, references, evidence and the verdict page updated; no proposal
      presented as a release claim.
- [ ] DoD-6 ruff, mypy, fast suite, prose ledger, `nox -s docs`, green CI.
- [ ] DoD-7 the registered studies of Section 3.3, regenerated once, last.
- [ ] DoD-8 bit identity: every unstratified path, and every shipped stratified arm, regime, shift
      and identity-MSM path, unchanged to the bit (W-B). No existing study regenerates.
- [ ] DoD-9 zero links to `#x8-...` and zero "X8" citations in `docs src tests` after E2, except
      the history sentence and code comments naming a delivered row.

---

## 2. Design

### 2.1 How strata work today

- `CausalData`: `strata` (int codes), `n_strata`, `strata_levels`, `stratum_label`.
- `TMLE._retarget_detailed` (`tmle.py:3075-3300`): alternating groups (`needs_mechanism` ->
  `ipsi`; `needs_reduction` -> DR; `needs_projection` -> link MSM) go to their solvers. Otherwise
  `_submodel` and, with strata, `_stratified_submodel` (`tmle.py:3504-3570`): one block
  `1{S=s} H_s / P_n(S=s)` per stratum, within-stratum arm shares, no marginal column, one pooled
  `_solve`.
- The backstop (`tmle.py:3151-3158`) refuses alternating groups with strata after the learners.
- `_stratum_estimates` (`tmle.py:4069-4135`) un-scales each block by `p_s`, calls
  `_estimates_for(index=stratum rows)` (slices `incremental`, `msm`, `regimes`, `shifts`, DR
  `corrections`, `tmle.py:3990-4008`), and embeds by `n/n_s`.
- `NuisanceEstimates.arms` returns `msm.arms` (grid codes) on a continuous MSM
  (`_nuisance.py:569-572`), so today's `_stratified_submodel` would raise its absent-arm
  `DataError` there (`arm_share` over grid codes is about 0).

### 2.2 Per-stratum versus pooled fluctuation (decision)

Keep the shipped pooled fluctuation with stratum-indexed blocks for every group except link MSMs.
The review confirms the theory: the logistic (and linear) loss with disjoint-support columns is a
sum of per-stratum losses, so the pooled root equals S separate roots. `_newton_logistic`'s single
line search and stop rule couple the path, not the root. Scaling a block by `1/p_s` rescales
`epsilon_s` and leaves `Q*` unchanged. One record per group stays, and the shipped arm, regime and
shift paths stay bit-identical.

Link MSMs (2.4) get a blocks-only stratum fluctuation nested on the shipped marginal record.

### 2.3 Incremental (`ipsi`) with strata

- Outcome blocks: `_stratified_submodel(group="ipsi")`, unchanged math.
- **Absent arm in a stratum: refuse** (review finding 1). In a stratum with every `A = 0`, the
  mechanism equation `P_n[1{S=s} H_g (0 - g*)] = 0` has no finite root when the blip keeps one sign;
  the logistic MLE separates. Keep the absent-arm check for `ipsi`, with a group-aware sentence:
  `"baseline stratum {label} has no positive-weight rows of arm {arm}, so the stratum's
  treatment-mechanism score equation has no finite root"`. It reads the data only, so it moves into
  the preflight (before any learner) for `ipsi`; the shipped sentence stays for the other groups.
- Mechanism blocks: `1{S=s} H_g / P_n(S=s)`, `R x S` columns; the marginal mechanism score is the
  `p_s`-weighted sum (review confirmation).
- Implementation: inject two builders into `solve_with_mechanism` (`targeting.py:678-786`):
  `outcome_submodel(current)` and `mechanism_covariate(targeted, tilt)`. The unstratified call
  passes today's functions (bit identity). A shared helper `stratify_columns(matrix, strata,
  probabilities)` in `fluctuation/submodel.py` reproduces `values * multiplier[:, None]` in the
  shipped order; `_stratified_submodel` calls it.
- Estimates: `_stratum_estimates` slices the targeted tilt; the curve reads `ipsi_means`.
  Marginal `psi = sum_s P_n(S=s) psi_s` (asserted).

### 2.4 MSM with strata

- **Identity link, discrete (shipped) and continuous (new):** pooled blocks; the marginal score is
  the weighted block sum. B1 fixes `_stratified_submodel` to skip `fractions` when
  `data.is_continuous_treatment` (finding 20).
- **Non-identity link, discrete or continuous (decision R2):** the target is both the stratum
  vectors `beta_s` and the marginal `beta`.
  - Strata: a blocks-only fluctuation `[1{S=s} H(beta_s) / p_s]_s` with the vector-projection
    alternation over `(beta_1..beta_S)`: project `Q^0` on each stratum's rows (`msm.subset`),
    build the blocks, fluctuate `Q^0`, re-project, repeat until the largest relative shift is at
    most `spec.tol`, with the shipped restart-from-`Q^0` and stall rules. This is exactly the
    expanded-design MSM, so the X18 condition ("each stratum's fluctuation is the marginal one
    restricted to the stratum") holds literally. Implement by generalizing `solve_with_projection`
    with an injected `submodel_at(betas)` and `project(Q)` pair.
  - Marginal: the shipped unstratified `solve_with_projection`, unchanged. The marginal estimate
    is bit-identical to an unstratified fit.
  - Record: the group keeps one `Fluctuation` (the marginal). Add a nested field
    `stratified: Fluctuation | None` beside `projection` (serialize it). `score_check`,
    `retarget`, the truncation curve and `result.fluctuations` read both. `_stratum_estimates`
    reads the nested record's `targeted` and blocks. Applies to link MSMs only.
  - No rank rule, no QR tolerance (removed with R3).
  - `msm-projections.md` states that the marginal estimate comes from the block fluctuation under
    the identity link and from its own fluctuation under a link, and why.
- **Stratum rank check (pre-fit, finding 13).** `check_stratified_msm_design(msm, data)`: for each
  stratum, `MSMSet.evaluate(msm, data).subset(rows_s)`, which reruns `check_projection_rank`
  (`msm.py:905`) with the shipped `_MIN_RCOND`. Re-raise the shipped `DataError` with the prefix
  `"inside baseline stratum {label}: "`. It covers constant terms (`S`) and collinear ones (`a:S`
  equals `a` in stratum `S = 1`). A link does not change the rank (`dm/deta > 0`). Runs before any
  learner for every MSM with strata, identity included; the shipped identity path changes only in
  timing.

### 2.5 DR-TMLE with strata (every route)

- Equation blocks for (8), (9), (10), and for the D&vdL tilts (`g_A`, `g_Delta`, `m`), all
  row-wise covariates, via `stratify_columns`. Arm columns stay per arm
  (`sensitivity/omitted_variable.py` reads them).
- **Reduced regressions per stratum inside `_reduced_column`** (`reduced.py:817`) and
  `_nested_column` (`reduced.py:881`) (finding 3). Add `strata: IntArray | None`. For each
  stratum, fit on `fit_mask & (strata == s)` with the shipped folds; predict at stratum-`s` rows
  and at stratum-`s` companion rows; stitch. Folds, nested designs (`nuisance.inner`), companions
  and partial-family carry are untouched. `fit_reduced` and `fit_missing_outcome_reduced` (and the
  X23 composite view) all reach `_reduced_column`, so every route inherits the change. `strata=None`
  on unstratified fits keeps the path bit-identical.
- Companion (`evaluation=`): prepare it with `strata=data.strata_names` instead of `None`
  (`drtmle.py:991`), so `_reduced_column` can slice it. Routes that X23 refuses (`evaluation=` and
  nested on the composite) stay refused for their own reasons.
- **Fold preflight (finding 21):** after the fold draw and before any learner, read each family's
  fit mask (complete: `A = a`; D&vdL: `A = a` and `Delta = 1`; composite: the composite indicator)
  per stratum and outer fold. Trigger: no trainable rows (the shipped `_nested_column` error,
  reused with a stratum prefix), plus the reduced learner's own minimum. No arbitrary row count.
- Fallback (D3): only if, on the merged tree, a route's reductions bypass `_reduced_column`.
  Record which route and why in the PR, and keep a refusal with an owner row for that route.
- Marginal: stitched corrections give the row-wise curve `sum_s 1{S=s}(D_s + psi_s) - psi`
  (asserted).

### 2.6 Natural-course mean (`ey_obs`) with strata (F5 decision)

- In-sample scalar `ey_obs` with missing outcomes: the `natural_course` covariate is fixed (no
  alternation), so the shipped block construction applies. Lift `tmle.py:1967-1968` for
  `cross_fit=False`. `_stratified_submodel` must pass the natural-course builder its inert
  propensity (as `build_submodel` does, `targeting.py:358-368`) and skip arm shares (the group
  fits no treatment model).
- Cross-fitted `ey_obs` with strata: keep refused; new sentence `"baseline strata are not
  implemented for the cross-fitted natural-course mean; its second-moment variance term has no
  stratum form. docs/roadmap.md F21 tracks it."` F21's row and section gain this case (E4).
- F20's joint in-sample PAR/PAF route: lift its strata refusal in B6 if `_stratum_estimates` can
  slice its stacked curves (its "no index slicing" assertion). If not, rewrite F20's sentence to
  cite a new row, so no X8 citation remains (DoD-9).

### 2.7 Influence curves, joint covariance, bands

- Each stratum curve is embedded on all `n` rows (`_stratum_estimates`); the marginal curve is the
  ordinary one. Any set of marginal and stratum parameters takes the stacked-curve covariance,
  cluster-summed under `cluster=`. This holds when the marginal and stratum estimates come from
  different `Q*` (link MSMs).
- Bands: the shipped multiplier band over every reported parameter. The studies measure joint
  coverage.

### 2.8 Refusal and message edits

- Delete `_stratified_alternation_refusal`, `_FIXED_FLUCTUATION_REMEDY`, `_EMPTY_GUARD_REMEDY`.
  Replace the backstop (`tmle.py:3151-3158`) with a `RuntimeError` for a group that arrives with
  strata and no stratified solver (internal invariant).
- Replace `refuse_stratified_targeting` with `check_stratified_msm_design` (2.4), the `ipsi`
  absent-arm preflight (2.3) and the DR fold preflight (2.5). Callers: `tmle.py:1634`,
  `drtmle.py:1214`, `study.py:2285`.
- Replay: remove `_STRATA_REFUSAL` (`_simulated_confounding_incremental.py`), the two MSM strata
  branches (`_simulated_confounding_request.py:474-484`) and both DR stratum branches
  (`:494-507`). Slice by stratum as the arm path does (`:545-559`).
- Docstrings and comments that cite X8 or the old refusals: `drtmle.py:421-424`, `methods.py:54`,
  `tmle.py:373-426,1613-1615`, `study.py:390,2585`, `simulated_confounding.py:777,858`,
  `_simulated_confounding_request.py:433-452`, `tests/unit/test_documentation_links.py:305`, and
  the F4, X23 and F20 sentences that the merge brings (A2 grep).

### 2.9 Refusals that remain (each pinned before any learner)

| request | message | owner |
| --- | --- | --- |
| strata with `targeting_scheme="fold"` | shipped, `tmle.py:1317-1321`, reworded to name the fold-local update | Eligibility objection |
| strata with `cv_evaluation=True` | `"baseline strata are not implemented with cv_evaluation=True: the fold-evaluated estimate needs stratum shares and a stratum-indexed fold average inside every validation fold. docs/roadmap.md <new id> tracks it."` | new roadmap row (no theory gap; propose the main grid after beta) |
| `ipsi` with an arm absent from a stratum | 2.3 | data |
| a stratified MSM design singular in a stratum | stratum prefix + `check_projection_rank` message | data |
| a DR stratum fold with no trainable rows | stratum prefix + the shipped `_nested_column` message | data |
| cross-fitted `ey_obs` with strata | 2.6 | F21 |
| a DR route that bypasses `_reduced_column` (only if found) | named in the PR | new row |
| learned rule with strata | unchanged | F27 |

---

## 3. Evidence

### 3.1 Exact-law unit tests (fast suite)

Pattern: RM36's `tests/unit/test_stratified_influence_exact.py` (known propensity learner,
deliberately wrong initial `Q`, analytic curve at the targeted predictions). Law: RM36's
`tests/studies/stratified_law.py`; new oracle code goes in
`tests/studies/stratified_alternating_law.py` (never `tests/discrete_law.py`, which
`point_msm_properties` reads; finding 18). Every mutation is a **replacement**, and
`assert_every_witness_fails` asserts that each fails (finding 11). Tolerances: score blocks at
1e-10 relative; pooled-versus-separate identities to the `spec.tol` residual (about 1e-10
relative), not to the bit (finding 12).

| id | file | assertion | witness / replacement mutation |
| --- | --- | --- | --- |
| W-I1 | `test_stratified_incremental_exact.py` | per stratum and tilt, outcome and mechanism blocks are zero; stratum estimates and curves equal Kennedy's Theorem 2 curve at `(Q*, g*)` embedded as `1{S=s}(phi_s - psi_s)/p_s` | initial `Q` omits `V`, `g` perturbed. Replacements: one marginal mechanism column **instead of** the blocks (stratum mechanism scores nonzero); one marginal outcome column instead of the blocks; `p_s` replaced by 1 in the un-scaling (`* probability`) and in the `n/n_s` embedding |
| W-ID | same | the pooled solve equals S separate marginal solves on the stratum subsets with injected fixed-function learners (`KnownTreatment`/`PerturbedOutcome` pattern), to `spec.tol` | fails under the marginal-column replacement |
| W-I2 | same | marginal `psi = sum p_s psi_s`; marginal curve equals the linearity curve | |
| W-I3 | same | `delta = 1` per stratum: mechanism epsilon 0; estimate equals the stratum outcome mean | |
| W-I4a | same | an all-control stratum refuses with the 2.3 message, zero learner calls | |
| W-I4b | same | a stratum with exactly one treated row fits, and its mechanism block is zero | |
| W-M1 | `test_stratified_msm_exact.py` | logit and log links: blocks zero at `beta_s`; stratum coefficients and curves equal the expanded-design MSM `(1{S=s} phi)_s` fitted through the shipped unstratified path (independent oracle); the marginal coefficients and record are bit-identical to an unstratified fit | `beta_s` differ across strata. Replacements: blocks at `beta_marg` instead of `beta_s` (stratum scores nonzero); the marginal record's `Q*` instead of the nested one in `_stratum_estimates` |
| W-M2 | same | no effect modification by `S` (population `beta_s = beta_marg`) at n = 2,000: the nested and marginal fits converge, and every score is zero | |
| W-M3 | same | complex-step Gateaux derivative of `beta_s` on a finite-support law with a stratum equals the embedded curve | drop the curvature term (inherits `test_influence_gateaux_msm.py`) |
| W-M4 | same | `check_stratified_msm_design`: `S` as a term and `a:S` each refuse before any learner with the stratum prefix and the shipped rank message; a design full rank in every stratum passes | |
| W-C1 | `test_stratified_continuous_msm_exact.py` | identity and logit links: blocks zero on the observed and grid covariates; coefficients equal the expanded-design continuous MSM; identity on a linear truth, logit on a nonlinear truth (closes the stratum case of the "nonlinear continuous-dose oracle absent" gap, `evidence.md:66`) | replacement: marginal blocks |
| W-N1 | `test_stratified_natural_course_exact.py` | in-sample `ey_obs` with strata: blocks zero; stratum curves equal the analytic natural-course curve inside each stratum, embedded; marginal by linearity | replacement: one marginal column; `p_s` in the embedding |
| W-D1 | `test_stratified_drtmle_exact.py` | per route (complete binary and three-arm; D&vdL binary and F4 K-arm with randomized or known probabilities; X23 composite with and without a missing treatment), per guard (`("Q","g")`, `("Q",)`, `("g",)`), univariate and bivariate, pooled and nested reductions: every stratum's equations are zero; each stratum estimate and corrected curve equal a subset `DRTMLE` with the same injected folds and fixed-function learners, to `spec.tol`; marginal = linearity curve | a cell-mean reduced learner (exact on finite support). Replacement: reductions fitted pooled on `g_n` alone instead of per stratum (stratum equations (9), (10) nonzero) |
| W-R | `test_refusals_before_the_nuisance_fit.py` (rewrite) | former rows fit; each 2.9 refusal pinned with zero learner calls; `identify` admits the new compositions; refit-replay slot | removing each preflight lets a learner fit |
| W-S | `test_simulated_confounding_incremental.py`, `_msm.py`, a DR replay test | at zero confounder strength, a replay's stratum estimate equals the fit's own stratum estimate to 1e-12, for incremental, link MSM, continuous MSM, `ey_obs` (if the surface supports it) and DR fits at every guard and `guard=()` | |
| W-B | `test_stratified_alternating_bit_identity.py` | golden arrays recorded before any source edit: marginal `ipsi`, link MSM (no registered study fits one; this is its only guard), continuous MSM, natural course, DR on each route; stratified arm, regime, shift and identity-MSM fits are bit-identical after the change. Replay the first 5 replications of `npcausal_incremental`, `tmle3_msm`, `drtmle`, `multi_arm_drtmle`, `drtmle_mar`, `tmle_mar_natural_course` and RM36's `tmle3_stratified` properties: max abs difference 0.0 | |
| W-P | e2e | `retarget`, the truncation curve, `score_check` (both records), `dumps`/`loads` (the nested record), `n_bootstrap`, cross-fitted pooled fits and `cluster=` on each new composition | |

### 3.2 Comparator parity

| comparator | stratified capability at its pin | pairing |
| --- | --- | --- |
| `npcausal` `ipsi` at `56a5ac1` | none | **paired, S1**: `ipsi` once per stratum subset and per multiplier (shipped runner pattern, `SL.glm.interaction` over the `W` cells). Also 5 marginal rows of the stratified fit against one all-row `ipsi` call (the marginal of a stratified fit is a new output). Declared difference: `nsplits = 2` cross-fitting. Expected margin utilization in the smallest stratum about 0.7 (finding 15); estimate it from the smoke run and record it before the declaration |
| `tmle3` `Param_MSM` at `ed72f8a` (image `cleverly-tmle3-msm-reference:ed72f8a`) | `Param_stratified` cannot assemble an MSM curve; irrelevant to a literal partition | **paired, S1b** (identity link, Gaussian): run the shipped `tests/canonical/tmle3_msm` runner on each stratum subset, with its arm-indicator coefficient transformation. Logit and log links unpaired: `binomial` `Param_MSM` solves the canonical score, not the package's least-squares projection. Continuous `Param_MSM` integrates over the learner's outcome range, not a declared grid |
| `lmtp` 1.5.4 | `ipsi()` is the risk-ratio-scale shift (Wen et al.), not Kennedy's odds tilt | not paired; declared |
| R `drtmle` 1.1.2 at `538a3a2` | none | **paired, S2**: per stratum, pass R the stratum slice of the subject's pooled nuisance arrays (`Qn`, `gn`) and the stratum rows' fold labels, as `tests/canonical/drtmle` does marginally. R's within-stratum reductions are then the construction of 2.5; near-exact pairing (finding 9) |

### 3.3 Registered studies

No cells in RM36's `canonical-stratified-tmle`: its tmle3 reference pairs none of these targets,
a grid row is one method, and extending it regenerates about 2.3 hours of unchanged evidence. New
studies import RM36's `stratified_law.py` unchanged, with their own record seeds.

Fit sharing (finding 19): all cells of one configuration in one family read one fit per
replicate, seeded `stream_seed(STUDY, "property_sample", family, configuration, r)`. For example
the 15 `ipsi` calibration cells and both band cells share one fit; the logit and identity MSM
calibration cells are two configurations.

If the framework allows one reference per study, S1b is its own small study
`canonical-stratified-msm-identity`; otherwise a second scenario of S1. Decide at C1 by reading
`StudyRecord`.

#### S1 `canonical-stratified-incremental-msm`

- Laws. L1 = RM36's binary law (`V` 0/1/2 at 0.5/0.3/0.2; `W | V`; `g = expit(-0.3 + 0.5w -
  0.4v)`; `Q = expit(-0.8 + 1.0a + 0.6w + 0.9v)`). Exact truths over 18 cells: `ey_ipsi` at
  `delta` in {1, 2, 0.5} and the two contrasts against 1, per stratum and marginal; logit-MSM and
  identity-MSM coefficients for `phi = (1, a, W)`. L2 (continuous dose): `V`, `W | V` as L1;
  `A | W, V ~ N(0.5W - 0.4V, 1)`; logit MSM `Y ~ Bernoulli(expit(-0.5 + 0.6a + 0.4W + 0.5V -
  0.3aV))`; identity MSM `Y = 1 + a + 0.5W + 0.5V + 0.5aV + N(0,1)`; grid
  `(-1.25, -0.625, 0, 0.625, 1.25)` (finding 14: inside the 1st-99th percentile of `A | W, V` in
  every cell; the C1 design test asserts it); `phi = (1, a)`.
- Design conditions, checked before the declaration commit: stratum truths at least 0.03 apart;
  `g` overlap about 0.25-0.75; every necessity control displaced at least 1 SD at n = 2,000 by the
  exact design test.
- Primary paired scenario `stratified_incremental` against npcausal: n = 2,000, R = 1,600 (as the
  marginal study); subject `TMLE(incremental=[1, 2, 0.5], cross_fit=False, simultaneous=False)`
  with saturated logistic learners; 15 stratum + 5 marginal paired estimands; `Margins()`.
- Property cells (subject only, exact truth):

| family | cells (configuration) | n | R | learners | rule |
| --- | --- | ---: | ---: | --- | --- |
| `interval_calibration` | `<s>_<ipsi estimand>__correctly_specified` (15) + controls (one config) | 2,000 | 2,000 | correct GLMs | calibration rule |
| `simultaneous_coverage` | `ipsi_strata__simultaneous_band`, `__pointwise_joint_control` (same fits; 20 parameters) | 2,000 | 2,000 | same | RM36 2.1 rule |
| `mechanism_requirement` | `<s>_ate_ipsi__both_correct` (positive), `__mechanism_wrong` (`g` omits `W`; control) | 2,000 | 1,200 | GLMs | marginal-study rule |
| `stratum_targeting_necessity` | `<s>_ey_ipsi__stratified` vs `__marginal_fluctuation` (longhand marginal outcome and mechanism tilt averaged in the stratum), outer strata | 2,000 | 1,200 | `Q` omits `V`, `g` correct | positive bias in margin; control displaced >= 0.25 empirical SD |
| `interval_calibration` (MSM, L1) | `<s>_msm[<term>]__logit` (9 + 3 marginal), `__identity` (9 + 3 marginal) | 2,000 | 2,000 | correct GLMs | calibration rule |
| `double_robustness` (MSM logit, L1) | `<s>_msm[a]__{both_correct,outcome_correct,treatment_correct}` + `__both_wrong` | 2,000 | 1,200 | GLMs; wrong = intercept only | DR rule |
| `projection_necessity` (MSM logit, L1) | `<s>_msm[a]__stratified` vs `__marginal_fluctuation` | 2,000 | 1,200 | `Q` omits `V` | necessity rule |
| `interval_calibration` (L2) | `<s>_msm[<term>]__continuous_{identity,logit}` (12 + 4 marginal) | 2,000 | 2,000 | correct outcome GLM with `a:V`; package density learner, declared `density_bins` | calibration rule |
| `simultaneous_coverage` (L2) | `continuous_strata__simultaneous_band` + control | 2,000 | 2,000 | same fits | band rule |

- MC error: coverage SE 0.0049 at R = 2,000, 0.0055 at 1,600, 0.0063 at 1,200.
- Budget (probe, unstratified, n = 2,000, one thread: `ipsi` 0.66 s with import, logit MSM 1.6 s,
  DR 1.4 s; x1.5 for three strata; continuous about 4 s; link MSM x2 for the nested plus marginal
  solve): Python about 17 CPU-hours (about 80 minutes on 16 workers); npcausal 1,600 x 10 calls
  at about 1 s, about 35 minutes on 8 R workers. Trim order if the smoke exceeds 1.5x: the L2
  band cell, then `mechanism_requirement`. Trim only before the declaration.
- Registration: `canonical-stratified-incremental-msm`; artifacts
  `tests/canonical/npcausal_stratified_incremental/` (mounted runner reusing the npcausal image);
  `publication_policy="gated"`; exact `efficiency_bounds`; after `CANONICAL_STRATIFIED_TMLE`.
  Method page `method-evidence/stratified-incremental-msm.md`.

#### S1b stratified identity MSM against tmle3

- L1, n = 2,000, R = 1,000, `TMLE(msm=MSM.linear(modifiers=("W",)))`, 9 stratum coefficients
  paired with `Param_MSM` per stratum. The shipped `tmle3_msm` study uses a Gaussian projection;
  if L1's binary `Y` conflicts with the Gaussian `Param_MSM`, reuse that study's law transform,
  and record the choice before the declaration. Properties: the S1 identity calibration cells move
  here if S1b is its own study. Budget under 0.3 CPU-hours plus about 15 minutes of R. `gated`.

#### S2 `canonical-stratified-drtmle`

- Law (finding 8): a stratified version of the `canonical-drtmle` paper law, with continuous `W`
  and a stratum `V` in {0, 1, 2} (P 0.5/0.3/0.2) that shifts the `Q` and `g` coefficients. Write
  it in `stratified_alternating_law.py`, importing the shipped paper-law module unchanged. Truths
  by the shipped numerical integration per stratum. Shipped DR learner settings.
- Primary paired scenario `stratified_drtmle` against R `drtmle` with shared nuisance arrays and
  folds (3.2): n = 2,000, R = 800, `DRTMLE(guard=("Q","g"), estimands=("ey","ate"))`; 9 stratum +
  3 marginal paired estimands.
- Properties: the shipped `double_robust_contraction` design per stratum (outcome-correct and
  treatment-correct at the shipped size ladder, within budget); `interval_calibration`
  `<s>_ate__correctly_specified` + controls, R = 2,000. No pooled-reduction displacement cell: W-D1
  carries that mutation (finding 8). Add a missing-outcome cell only if F4's study law can be
  stratified inside the budget; otherwise W-D1 carries the missing-data routes, and the method
  page lists that limit.
- Budget: about 10 CPU-hours Python (about 50 minutes on 16 workers); R about 1 CPU-hour.
- `publication_policy="reporting"`, declared before the run: the DR instruments already carry
  `RM18-one-sided-bias` and `RM18-boundary` reds. Every red still gets the diagnosis and an owner.

#### Red-cell policy, declared before any run (RM36 section 5 route)

1. Smoke each study (`--replicates 4 --n 200 --skip-properties --allow-failures --output
   build/...`), run the design tests, estimate the npcausal margin utilization, then commit the
   declaration (laws, seeds, budgets, margins, policies). Nothing changes after it.
2. Any red: keep scratch copies; read the cell with an oracle at the exact law on the same rows. A
   stratum-alignment, block, `beta_s`, embedding or reduction-slicing bug is a defect: fix it, add
   its witness, regenerate once.
3. A finite-sample reading with no defect in a gated study: commit `reporting` first, re-run once
   with the same seeds, verify hash-for-hash equality with the refused run except `manifest.json`,
   publish the red, add a ledger row and a Red-cell owners row `X8-<family>` with acceptance "a
   registered cell that passes at the declared budget". No budget, margin, law, learner or size
   change.
4. A paired red attributed to the comparator's cross-fitting: owner `X8-comparator-crossfit`, same
   route.

---

## 4. Ordered checklist

A. Branch and probes
- [ ] A1 After F20 merges: `git merge origin/main`; assert `cleverly.__file__` under the worktree.
- [ ] A2 Re-grep on the merged tree: `X8|x8-strat|refuse_stratified_targeting|
      _stratified_alternation_refusal` in `docs src tests` (includes the F4, X23 and F20
      sentences); `has_strata|strata` in `estimators/drtmle.py`, `estimators/reduced.py`,
      `estimators/targeting.py`, `sensitivity/`; confirm every DR route reaches `_reduced_column`
      (D3); F20's joint natural-course route and its "no index slicing" assertion; X20 code reading
      stratum names; RM36's strata page and D7 pins; the current X8 priority number.
- [ ] A3 Record W-B golden arrays before any source edit (outside the repo first, then fixtures
      written LF).
- [ ] A4 Read Kennedy (2019) JASA, Rosenblum and van der Laan (2010), Benkeser et al. (2017)
      Theorem 1; record the published locators.

B. Implementation (each step with its tests; fast suite green between steps)
- [ ] B1 `stratify_columns`; `_stratified_submodel` uses it; skip arm shares on a continuous
      treatment and for `natural_course`; group-aware absent-arm sentence; W-B green.
- [ ] B2 Incremental: injected builders; `ipsi` absent-arm preflight; W-I1..W-I4b, W-ID.
- [ ] B3 Identity continuous MSM; `check_stratified_msm_design`; W-C1 identity part, W-M4.
- [ ] B4 Link MSM: blocks-only nested alternation, `Fluctuation.stratified` (serialized),
      `_stratum_estimates` and `score_check` read it; W-M1..W-M3, W-C1 logit part.
- [ ] B5 DR: blocked equations and tilts; `strata=` in `_reduced_column`/`_nested_column`;
      companion strata; fold preflight; W-D1 on every route.
- [ ] B6 `ey_obs` in-sample with strata; F20 joint route if liftable (else rewrite its sentence);
      cross-fitted sentence to F21; W-N1.
- [ ] B7 Remove `refuse_stratified_targeting`, the old refusals and the backstop; callers in
      `tmle.py`, `drtmle.py`, `study.py`; `cv_evaluation` and `targeting_scheme="fold"` sentences
      (2.9); rewrite `test_refusals_before_the_nuisance_fit.py` (W-R).
- [ ] B8 Replay for incremental, MSM, `ey_obs` and DR strata; W-S.
- [ ] B9 e2e W-P; mypy; ruff.

C. Studies (once, last, after B is reviewed)
- [ ] C1 `stratified_alternating_law.py` (oracles, the stratified paper law); S1, S1b, S2 runners,
      properties, R runners, `descriptions.py` keys, registry records, design tests
      (`tests/unit/test_stratified_alternating_design.py`), provenance module lists. Decide S1b's
      placement from `StudyRecord`.
- [ ] C2 Smoke all; design tests; margin-utilization estimate; declaration commit.
- [ ] C3 Full runs one at a time, nothing else running: S1, S1b, S2; `--jobs 16`,
      `--reference-jobs 8`; logs via `Tee-Object` outside the repo; verify LF artifacts.
- [ ] C4 Red-cell route if needed.

D. Docs (STE; tables first)
- [ ] D1 `point-treatment-tmle.md` "Weights, strata, and clusters": new compositions, remaining
      refusals; drop the X8 link.
- [ ] D2 `msm-projections.md`: "Baseline strata" subsection (blocks, nested link fluctuation,
      marginal source by link, expanded-design identity, stratum rank check); lines 278-284 if
      W-C1 closes the oracle gap.
- [ ] D3 The incremental section (`grep -rn "IncrementalMean" docs/technical-reference`).
- [ ] D4 `dr-tmle/supported-estimands.md:153`: supported, with the per-stratum reductions and the
      marginal sigma-field sentence (1.2 step).
- [ ] D5 The natural-course contract page: in-sample strata supported; cross-fitted with F21.
- [ ] D6 `scope-and-refusals.md:50`: delete the row; add rows for new 2.9 refusals
      (`cv_evaluation`).
- [ ] D7 `validation-methods.md:1202,1427,1428,1454`: replay rows and the refusal table.
- [ ] D8 `evidence.md` rows (DoD-1).
- [ ] D9 Method pages for S1, S1b (if separate), S2 (generated blocks, `claims.py` values);
      `validation-grid.md` rows; RM36's strata page links them and lists the 2.9 refusals.
- [ ] D10 `natural-extension-verdicts.md`: part (i) owning-row column to the shipped contracts;
      the Kennedy Section 6 quote and reading.
- [ ] D11 `references.md`: published locators; per-stratum runner notes (npcausal, tmle3, drtmle);
      the R&vdL scope note (TMLE argument only).
- [ ] D12 `user-guide/data-design.md`, `results-assessment.md` strata sentences.
- [ ] D13 numpydoc for new or changed public functions (`Fluctuation.stratified` under
      `Parameters` if it is a dataclass field).
- [ ] D14 `python -m tests.prose`, review each finding, `--update`, judge in `tests/prose-report.md`.

E. Roadmap (on main's merged version, last)
- [ ] E1 Delete the X8 grid row and section.
- [ ] E2 Renumber priority 1; remove every X8 link and citation in `docs src tests`, including the
      F4/X23/F20 sentences (DoD-9).
- [ ] E3 Add X8 to the intro's delivered-rows record sentence with the pre-deletion commit.
- [ ] E4 Add the `cv_evaluation` strata row (2.9). Add the cross-fitted `ey_obs` case to F21.
- [ ] E5 Red-cell owners and ledger rows if a red was published; a new row for any DR route that
      fell back (D3).

F. Checks and PR
- [ ] F1 `ruff format .`, `ruff check .`, mypy, `pytest -q -n auto --dist loadgroup` (not beside a
      study run), `python -m tests.prose`, `nox -s docs`.
- [ ] F2 PR body per `docs/development/pull-requests.md`: studies and commands; moved artifacts
      (only the new directories); W-B evidence; declared comparator differences; any D3 fallback.

---

## 5. Risks and open questions

- **R1** Kennedy Section 6: not an objection (confirmed). Record the published locator.
- **R2** Link-MSM marginal: resolved, blocks-only nested stratum fluctuation plus the shipped
  marginal solve.
- **R4 Merge overlaps.** RM36 (strata page, D7 pins, law module), X18 (roadmap, verdict page,
  scope rows), X20 (stratum names), F4/X23 (`drtmle.py`, `reduced.py`, strata sentences citing
  X8), F20 (natural-course strata sentences, `_retarget_detailed`). Mitigation: A2.
- **R5 Bit identity.** B1, B2 and B5 touch solvers that registered studies read. W-B must show 0.0;
  a moved shipped path is result-determining, and its studies regenerate in this PR.
- **R6** Continuous-MSM cells use the binned density learner, and no registered study measures a
  continuous MSM today. Follow the declared route; never swap in a known density after a run.
- **R7** npcausal smallest-stratum margin utilization about 0.7. Estimate before the declaration.
- **R8 Budget** about 3 hours wall in total (S1 about 2 h with R, S1b about 0.3 h, S2 about 1 h).
- **D3** DR routes: all through `_reduced_column`; fallback only on evidence from the merged tree.
- **R9** F20's joint route may not lift in X8; then its sentence moves to a new owner (DoD-9).
- **R10** S1b law: follow the shipped `tmle3_msm` choice for a Gaussian `Param_MSM`; decide before
  the declaration.

---

## Review disposition

All 22 findings of `X8-plan-review.md` are adopted, with the orchestrator's decisions. None is
rejected. Code claims checked during remediation: `NuisanceEstimates.arms` returns `msm.arms` on
a continuous MSM (`_nuisance.py:569-572`); `MSMSet.__post_init__` runs the rank check, so
`subset` reruns it (`msm.py:854-905`); `fit_reduced` and `fit_missing_outcome_reduced` both call
`_reduced_column` (`reduced.py:385,684,817`); the DR replay refusal is at
`_simulated_confounding_request.py:494-507`; the `ey_obs` strata refusal is in
`_resolve_natural_course_contract` and applies in sample (`tmle.py:1914-1968`).

| finding | disposition | where |
| --- | --- | --- |
| 1 absent-arm `ipsi` stratum | adopted: refusal kept, group-aware sentence, preflight; W-I4a/b | 2.3; 3.1 |
| 2 link-MSM joint form | adopted (R2): blocks-only nested stratum record plus shipped marginal; rank rule and R3 removed; DoD-4 reworded | 2.4; 3.1 W-M1, W-M2 |
| 3 DR reductions in `_reduced_column` | adopted; marginal sigma-field step added to the contract | 1.2; 2.5 |
| 4 D3 every DR route | adopted; per-route W-D1; fallback only on evidence | 2.5; 3.1 |
| 5 natural course mislabeled | adopted with the orchestrator's F5 decision: in-sample `ey_obs` lifted here; F20 joint route if liftable; cross-fitted to F21 | 1.1; 2.6; E4 |
| 6 DR stratum replay | adopted; zero-strength replay audit for all new fits | 2.8; W-S |
| 7 `cv_evaluation` reason | adopted: accurate reason and a new owner row; Eligibility objection kept for fold targeting only | 1.1; 2.9; E4 |
| 8 S2 law | adopted: stratified paper law, contraction design; pooled-reduction necessity moved to W-D1 | 3.3 S2 |
| 9 drtmle shared arrays | adopted | 3.2; S2 |
| 10 tmle3 `Param_MSM` per stratum | adopted as S1b (placement decided at C1) | 3.2; S1b |
| 11 null mutations | adopted: replacements, `p_s` in un-scaling and embedding, all asserted to fail | 3.1 |
| 12 tolerances and injected learners | adopted | 3.1 |
| 13 rank check reuse | adopted: `MSMSet.evaluate(...).subset(rows_s)` with a stratum prefix | 2.4; W-M4 |
| 14 L2 grid | adopted: grid `(-1.25, -0.625, 0, 0.625, 1.25)`, asserted by the design test | S1 |
| 15 npcausal margins | adopted: R = 1,600, smoke estimate before declaration, marginal paired rows | 3.2; S1 |
| 16 locators | adopted: R&vdL for the TMLE argument only; Kennedy Theorem 2 inherited; R1 quote | 1.2 |
| 17 missed references and numbering | adopted: `study.py:390,2585`; F4/X23/F20 sentences; number from the merged file | 2.8; A2; E2 |
| 18 `discrete_law.py` | adopted: stratum extension in `stratified_alternating_law.py` | 3.1 |
| 19 fit sharing | adopted: stated per configuration with the seed stream | 3.3 |
| 20 continuous arms | adopted: B1 fix; the old A4 probe dropped | 2.1; 2.4; B1 |
| 21 DR fold preflight | adopted: after the fold draw, family fit masks, shipped error | 2.5 |
| 22 bit identity | adopted: W-B keeps golden arrays for the link-MSM marginal path | 3.1 W-B |
