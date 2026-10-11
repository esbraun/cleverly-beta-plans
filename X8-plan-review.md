# X8 plan review (opus, high effort)

Reviewed: `X8-plan.md` against the worktree `cleverly-tmle-beta-x8` at `6a55f038`, RM36's
worktree (`tests/unit/test_stratified_influence_exact.py`, `tests/studies/stratified_law.py`), and
the F4, X23, F20 and X18 plans. Kennedy (2019) arXiv v3 was read first-hand
(`_x8_kennedy.txt` in this directory, from `pdftotext`).

Severity: **Blocker** (plan cannot ship as written), **Major** (wrong result, false test, or
scope error to fix before implementation), **Minor** (precision, wording, or bookkeeping).

## Theory confirmations (no change needed)

- **Incremental, outcome step.** The logistic (and linear) fluctuation loss with
  disjoint-support columns `1{S=s} H / p_s` is a sum of per-stratum losses. The root is the same
  as S separate solves. `_newton_logistic` (`fluctuation/iterative.py:695`) has one global line
  search and one global stop rule. These couple the *path*, not the root. Scaling a block by
  `1/p_s` rescales `epsilon_s` and leaves `Q*` unchanged.
- **Incremental, mechanism step.** `solve_mechanism` (`fluctuation/mechanism.py:326`) is the
  same no-intercept logistic MLE with offset `logit g`. With block columns `1{S=s} H_g / p_s`,
  `P_n log g_eps(A|W)` separates by stratum. The coordinate-ascent argument of
  `solve_with_mechanism` holds within each stratum, so the coupled fixed point is the product of
  the per-stratum fixed points. The marginal outcome and mechanism scores are the
  `p_s`-weighted sums of the blocks. The marginal plug-in equals `sum_s P_n(S=s) psi_s`.
- **DR-TMLE.** Equations (8), (9), (10) with block columns separate by stratum *given*
  reduced regressions that are themselves fitted per stratum. Row-wise clipping in
  `solve_bounded_mechanism` does not couple strata.
- **Embedding.** `_stratum_estimates` (`tmle.py:4069-4135`) gives `1{S=s}(phi - psi_s)/p_s`,
  which is the gradient of `E[1{S=s} phi]/P(S=s)` including the mass term. Correct.

## Findings

### 1. Major. W-I4 (an all-control stratum fits) is ill-posed for the mechanism step.

Evidence: in a stratum with every `A = 0`, the stratum mechanism equation is
`P_n[1{S=s} H_g (0 - g*)] = 0` with `H_g = delta * blip / D^2`
(`ipsi_mechanism_covariate`, `mechanism.py:209`). Where the blip has one sign in the stratum
(the usual case), no finite `epsilon_s` solves it. The logistic MLE separates and `g* -> 0`.
`_newton_logistic` then ends at `max_iter_reached` or `line_search_exhausted`. The witness
"equals the stratum plug-in of `Q(0, W)`" is the limit of a diverging fit, not a fitted value.
Kennedy's "no positivity" is a population statement about `g`. It does not make an empirical
separation solvable.

Required change: keep the absent-arm `DataError` for `ipsi`, with a group-aware sentence:
"baseline stratum {label} has no positive-weight rows of arm {arm}, so the stratum's
treatment-mechanism score equation has no finite root". Replace W-I4 by two tests. (a) The
refusal fires before targeting, with zero learner calls if it can be read from the data. (b) A
stratum with exactly one treated row fits, and its mechanism score block is zero.

### 2. Major. Non-identity-link MSM: the joint "blocks plus marginal columns" form breaks the plan's own oracle and the X18 verdict condition. Decision on R2: adopt the alternative.

Evidence.
- With marginal columns kept, the one `Q*` moves in every stratum along `H(beta_marg)`. The
  stratum coefficients then differ from those of the expanded-design MSM `(1{S=s} phi)_s`,
  whose covariate is the blocks only. So W-M1's oracle ("stratum coefficients equal the
  expanded-design MSM fitted through the shipped unstratified path") is false at 1e-8 whenever
  the marginal columns are not spanned. That is the L1 design `phi = (1, a, W)` and every
  continuous design.
- The roadmap's X18 row (i) states the verdict condition: "that each stratum's fluctuation is
  the marginal one restricted to the stratum" (`docs/roadmap.md:323`). The joint form does not
  meet it for link MSMs.
- The rank rule's motivating example, `MSM.linear(modifiers=("S",))`, is refused by the plan's
  own new preflight (Section 2.4, constant-in-stratum terms). The real exact-collinearity case
  is different. It is a design saturated in the arms with no baseline term, such as the default
  `phi = (1, a)` on a binary treatment. There `{f_s(a) phi_k(a)}` spans every function of `a`,
  so `H(beta_marg)` restricted to `s` is in the span of block `s`.
- Near-collinearity is the common case, not an edge case. With no effect modification by `S`,
  `beta_s ~ beta_marg`, so the marginal columns are nearly spanned. The Hessian is then
  ill-conditioned and the 1e-10 QR rule flickers (R3).
- `_solve_step` uses `pinv` only on `LinAlgError`. A numerically non-singular but
  theoretically singular Hessian gives a large, noisy Newton step, so W-M2's stated
  observable ("Hessian singular") does not exist as written.
- `msm_coefficients` (`inference/influence.py:1507`) reads `submodel.observed` as `H` at the
  reported beta. If the rank rule drops the marginal columns, the marginal curve still needs
  `H(beta_marg)` built at full width. The plan says "the marginal estimate reads the marginal
  columns", which is wrong after a drop.
- "One fluctuation record per target group" (DoD-4) is not in `docs/architecture-invariants.md`.
  `Fluctuation` already nests sub-records (`projection=`, `mechanism=`).

Decision (R2): **the target is both**: every stratum coefficient vector `beta_s`, and the
marginal `beta`. This matches every shipped stratified fit, which reports marginal and stratum
aliases. Construct them as follows.
- Strata: blocks only, `[1{S=s} H(beta_s)/p_s]_s`, with the vector-projection alternation over
  `(beta_1..beta_S)`. This is exactly the expanded-design MSM, so W-M1's oracle becomes true and
  independent. It also meets the X18 condition literally.
- Marginal: the shipped unstratified `solve_with_projection`, unchanged. The marginal estimate
  is bit-identical to an unstratified fit, so W-B is trivial for it.
- Record: keep one `Fluctuation` per group (the marginal one). Add a nested
  `stratified: Fluctuation | None` field beside `projection`, and serialize it. `score_check`,
  `retarget`, the truncation curve and `result.fluctuations` read both. `_stratum_estimates`
  reads the nested record's `targeted` and blocks.
- Drop the rank rule, the QR tolerance, the dropped-name field and R3. The joint covariance is
  still the stacked-curve covariance. Each estimate is asymptotically linear with its own curve,
  and nothing requires one `Q*`.
- Identity-link MSMs (shipped) and continuous identity-link MSMs (new) keep the blocks-only
  pooled form. There the marginal score is the weighted sum of the blocks. State in
  `msm-projections.md` that the two links differ in where the marginal estimate comes from, and
  why.

If the orchestrator keeps the joint form instead, these fixes are all required. Restate W-M1's
oracle as an analytic check: zero scores at `Q*`, `beta_s` equal to the projection of `Q*` on
the stratum rows, and analytic curves. Keep the expanded-design identity only for the
blocks-only mutation and the saturated case. Amend the X18 verdict-condition text. Replace
the rank-rule example by `phi = (1, a)`. Build the marginal `H(beta_marg)` at full width for the
curve. Add a no-effect-modification witness law (`beta_s = beta_marg` in the population) at
n = 2,000 that shows a stable fit.

### 3. Major. Stratify the DR reduced regressions inside `_reduced_column`, not by `data.subset` plus a nuisance slice.

Evidence: `fit_reduced` (`estimators/reduced.py:416`) reads `nuisance.folds`, the nested
`nuisance.inner` designs (keyed by outer fold), `nuisance.companion` (one per outer fold), and
`nuisance.reduced` (partial-family carry). No `NuisanceEstimates.subset` exists. Slicing all of
these per stratum is new plumbing with alignment hazards. `fit_missing_outcome_reduced` and
`fit_reduced` both reach one function, `_reduced_column` (`reduced.py:817`).

Required change: in `_reduced_column` (and `_nested_column`), loop over strata. Fit with
`fit_mask & (strata == s)` on the shipped folds. Predict at stratum-`s` rows only, and at the
stratum-`s` companion rows. Then stitch the results. Folds, nested designs, companions and
families are untouched, so every route (complete, D&vdL, X23 composite) inherits the change.
Pass `strata=None` on unstratified fits so that path is bit-identical.

Contract addition: in a stratified DR fit, the **marginal** estimate uses reductions that
condition on `(g_n(W), S)`, which is a finer sigma-field than Benkeser's `g_n(W)`. State the step.
The iterated-expectation argument of Theorem 1 needs only that the weights in (9) and (10) are
measurable in the conditioning sigma-field. The univariate rate conditions hold per stratum for
a fixed number of strata. A stratified DR fit's marginal estimate is therefore not equal to an
unstratified one. This is the same convention as the shipped arm strata. Say so on
`dr-tmle/supported-estimands.md`.

### 4. D3 decision: include missing-outcome DR-TMLE strata on every route.

The finding 3 implementation makes the stratification route-agnostic. The D&vdL tilts
(`g_A`, `g_Delta`, `m`) are logistic tilts with row-wise covariates, so block columns separate.
The X23 composite route uses the same reduced-column fitter on the composite view. No refusal
row and no new roadmap row are needed. Required:
- witnesses W-D1 per route: complete data; D&vdL binary and F4 K-arm (randomized or known
  probabilities); X23 composite, with and without a missing treatment;
- the fold preflight (finding 21) reads each route's fit masks;
- a fallback refusal only if, on the merged tree, a route's reductions do not pass through
  `_reduced_column`. Record which one and why in the PR.

The routes that X23 already refuses (`evaluation=` and nested on the composite) stay refused for
their own reasons.

### 5. Major. Scope: the natural-course target with strata is mislabeled and will leave dangling X8 citations.

Evidence: the plan files `tmle.py:1967-1968` under "the stacked missing-outcome CV-TMLE contracts
(F21)". That refusal is in `_resolve_natural_course_contract`, and it runs on the **in-sample**
scalar `ey_obs` fit too. F20's plan rewrites it as "baseline strata need a stratum-indexed
natural-course fluctuation (X8 in docs/roadmap.md)" (`F20-plan.md:135,176,349`). It also refuses
strata on the joint PAR/PAF route, citing X8. When X8 deletes its row, those citations dangle.

Generous-rule assessment: the `natural_course` covariate is fixed (no alternation), so the
block construction applies unchanged. It is a finite partition. Decision: include the
in-sample scalar `ey_obs` with strata, and F20's joint in-sample route if its "no index
slicing" assertion can be lifted with `_stratum_estimates`. Each needs an exact-law witness. If
the joint route cannot be lifted in X8, then rewrite F20's sentences to cite a new row. Either
way, A2's grep must include the F20-merged sentences, and E2 must leave zero X8 links.
Cross-fitted (stacked) natural course with strata stays with F21.

### 6. Moderate. `simulated_confounding` on a DR-TMLE stratum: lift the refusal.

Evidence: `_simulated_confounding_request.py:494-507` refuses because "its DR-TMLE contract
covers marginal arm means, ATE and ratios only". The replay is a full refit
(`fixed_replay_refusal` path). After X8 the refit fits strata. The limit is a documentation
contract, not a theory gap. Required: admit stratum replay for `DRTMLE` at every guard, and
`guard=()`, through the same slicing as `TMLE`. Add the replay audit that the X8 section asks for:
at zero confounder strength, a replay's stratum estimate equals the fit's own stratum estimate
to 1e-12. Apply this to incremental, link MSM, continuous MSM and DR fits, in W-S.

### 7. Moderate. The `cv_evaluation=True` exclusion cites the wrong objection.

Evidence: `cv_evaluation=True` keeps the pooled update and evaluates per fold
(`_retarget_detailed`, `group_indices`). It is not a fold-local update. Only
`targeting_scheme="fold"` is. The refusal at `tmle.py:1316-1322` applies to every stratified fit,
including arm targets. Required: X8 may leave both out of scope, because neither is specific to
X8's groups. Give `cv_evaluation` an accurate reason (it rebuilds per-fold stratum shares and is
unwritten) and an owner row. Do not cite the Eligibility objection for it. Keep the objection
for `targeting_scheme="fold"`.

### 8. Major. S2 on L1 cannot show any DR-specific behavior, and its necessity design test will fail.

Evidence: on L1 every learner is a correct parametric or saturated GLM (finite support), so
`g_n` is root-n. With `Q` wrong and `g_n` root-n, the drift term
`E[1{S=s}(g_n - g_0)/g_n (Q_n - Q_0)]` is asymptotically linear with mean zero. It changes the
variance, not the location. The pooled-reduction control is therefore not displaced by
>= 1 SD, and the declared exact design test fails before the declaration commit. The
`double_robustness` cells pass for plain `TMLE` too, so they show no DR-TMLE property. The
shipped `canonical-drtmle` study uses the Benkeser paper law with continuous `W`, and a
size ladder (`double_robust_contraction`) for this reason.

Required change: build S2 on a stratified version of the `canonical-drtmle` paper law
(continuous `W`, a stratum `V` with shifted coefficients, the shipped DR learner settings).
Reuse its `double_robust_contraction` design per stratum within the budget. Move the
"pooled reduction" necessity to the exact-law mutation in W-D1, where it is visible. If a study
cell is wanted, declare it as calibration or coverage with an expectation derived from the
theory above, not as displacement.

### 9. Major (parity). Pair S2 against R `drtmle` with shared nuisance arrays and folds.

Evidence: `tests/canonical/drtmle/README.md` says both sides receive "the same paper-law sample,
initial out-of-fold nuisance arrays, and ten-fold assignment". R `drtmle` accepts user
`Qn`/`gn`. Required: per stratum, pass R the stratum slice of the subject's pooled nuisance
arrays and the stratum rows' fold labels. Then R's within-stratum reductions are the same
construction as finding 3, and the declared difference "nuisances fitted inside the stratum"
disappears. That gives a near-exact pairing.

### 10. Moderate (parity). Add a per-stratum `tmle3` `Param_MSM` pairing for identity-link MSMs.

Evidence: the plan rejects `tmle3` because `Param_stratified` cannot assemble an MSM curve. That
objection does not apply to a literal partition: call `Param_MSM` on each stratum subset,
as the plan does for `npcausal`. The shipped `tests/canonical/tmle3_msm` runner already pairs
`Param_MSM` (Gaussian, identity) with the package. The shipped stratified identity-link MSM has
no registered evidence, and the plan gives it property cells only. Required: add a paired
scenario `stratified_msm_identity` with the `tmle3_msm` runner per stratum, under the same
transformation of the arm-indicator coefficients. If the framework allows one reference per
study, put it in S1 as a scenario with its own reference if supported, or in a third small
study. Logit and log links stay unpaired (`binomial` `Param_MSM` uses the canonical score, not
the package's least-squares projection), as declared.

### 11. Moderate. Null mutations in W-I1 and W-ID.

Evidence. (a) "`p_s` replaced by 1" in the submodel rescales a block. That moves `epsilon_s`
and not `Q*`, so the exact-law estimates cannot see it. `p_s` matters only in
`_stratum_estimates`' un-scaling (`* probability`) and the `n/n_s` embedding. (b) "One marginal
outcome column" added to the blocks is in their span (`sum_s p_s block_s`), so it is also null.
The `pinv`/Newton root is unchanged. CLAUDE.md requires a witness that fails.

Required: state each mutation as a **replacement** ("one marginal column instead of the
blocks"), and put the `p_s` mutation in the un-scaling and the embedding. Assert that each
mutation fails with `assert_every_witness_fails`.

### 12. Minor. W-ID and W-D1 tolerances.

The pooled alternation stops on the worst stratum. Separate solves stop each on their own
stratum, and `solve_with_mechanism` continues from the current `Q*`. Equality therefore holds to
roughly the `spec.tol` (1e-10 relative) residual, not to the bit. State the tolerance. W-D1 must
inject the same folds and fixed-function learners into the subset `DRTMLE`, as RM36's
`KnownTreatment`/`PerturbedOutcome` do.

### 13. Moderate. The constant-term preflight must reuse the shipped rank rule.

Evidence: `MSMSet.subset` calls `replace`, which reruns `__post_init__` and
`check_projection_rank` (`msm.py:905`). So the shipped identity-link stratified MSM already
refuses a stratum-singular design, after the learners, through `_estimates_for(index=...)`. The
plan's message ("{terms} take one value there") is wrong for `a:S`. That term is not constant in
stratum `S = 1` but equals `a`, so it is collinear. The Gram is a sum over arms (or doses) with
`h`, not over observed rows.

Required: implement `check_stratified_msm_design` as `MSMSet.evaluate(msm, data).subset(rows_s)`
per stratum, before any learner. Re-raise with a stratum prefix: "inside baseline stratum
{label}: " plus the shipped `check_projection_rank` message. The rule (`_MIN_RCOND`) then cannot
drift, and the shipped identity path changes only in timing. A link does not change the rank,
because `dm/deta > 0`.

### 14. Minor. L2 grid fails its own design condition.

`A | W=2, V=0 ~ N(1.0, 1)` has a 1st percentile of `1.0 - 2.326 = -1.326`, which is above the
dose `-1.5`. Fix the grid (for example `(-1.25, -0.625, 0, 0.625, 1.25)`) or the law now, not
at the declaration commit.

### 15. Minor. npcausal pairing margins.

The marginal study passed `ate_ipsi` at a margin utilization of about 0.30 to 0.33, at
n = 2,000 and R = 1,600 (`tests/canonical/npcausal_incremental/equivalence.csv`). The
cross-fit-versus-in-sample difference scales like `1/n_s`, and the margin scales like
`n_s^(-1/2)`. In the smallest stratum (`n_s` about 400), the expected utilization is about 0.7.
Required: estimate it from the smoke run and record the estimate before the declaration. Keep
R at 1,600, as in the marginal study, unless the budget forbids. Add the 5 marginal estimands
of the stratified fit as paired rows against one all-row `ipsi` call. The marginal of a
stratified fit is a new estimator output.

### 16. Minor. Contract locators.

- Rosenblum and van der Laan (2010) project with the binomial deviance, which is the canonical
  score `h phi (Q - m)`. The package projects by weighted least squares, `h dm/deta phi (Q - m)`
  (`msm_coefficients`). Cite `msm-projections.md` for the parameter, and R&vdL for the TMLE
  argument only.
- Kennedy (2019) gives the EIF (Theorem 2) and an estimating-equation estimator. The package's
  `ipsi` TMLE is its own shipped construction. Say which result is inherited.
- R1 quote (arXiv v3, Section 6 "Discussion", page 20): "In future work we plan to pursue various
  extensions ... (ii) estimation of how mean outcomes under different interventions vary with
  covariates (effect modification)". **R1 confirmed: not an objection.** It records an
  unaddressed extension (a conditional curve in covariates), not a defect in a fixed finite
  partition. Record the published JASA locator after A5.

### 17. Minor. Missed references and numbering.

- 2.7's docstring list omits `study.py:390` and `study.py:2585`.
- After merges, X23 writes "strata at a non-empty guard stays with X8" in the F5 roadmap text.
  F20 adds X8 citations (finding 5). Both join E2.
- The priority label "1.5" comes from `_x18_roadmap_apply.py`. After F4, X23 and F20 leave the
  grid, the number differs. Derive it from the merged file.

### 18. Minor. W-M3 edits `tests/discrete_law.py`.

`point_msm_properties` reads that module. Put the stratum extension in
`tests/studies/stratified_alternating_law.py` or a test helper. The hash is not gated, but no
reason exists to move a registered study's input.

### 19. Minor. Budget arithmetic depends on fit sharing.

The estimate of about 15 CPU-hours holds only if the cells of one configuration share fits
(for example, the 15 `ipsi` calibration cells and both band cells read one fit per replicate).
State which cells share a fit and a seed stream (`stream_seed(..., family, configuration, r)`).
Otherwise the count is several times larger.

### 20. Minor. Continuous-MSM arms are already known.

`NuisanceEstimates.arms` returns `msm.arms` (grid codes) on a continuous MSM
(`_nuisance.py:569-572`). `arm_share` over grid codes is about 0, so the shipped
`_stratified_submodel` would raise the absent-arm `DataError`. Fix B1 now: skip `fractions` when
`data.is_continuous_treatment`. Drop the A4 probe item.

### 21. Minor. DR fold preflight placement and masks.

Folds are drawn after the configuration preflight. Run the check after the fold draw and before
any learner. Read each family's fit mask (complete: arm; D&vdL: `A = a`, `Delta = 1`;
composite: the composite indicator). The trigger is "no trainable rows", which is the shipped
`_nested_column` error, plus the learner's own minimum. Do not use an arbitrary "two rows" rule.

### 22. Note. Bit identity (DoD-8).

The claim is sound for the shipped paths if B1's helper reproduces
`values * multiplier[:, None]` in the same order. Under finding 2's decision, the link-MSM
marginal path is untouched. No registered study fits a link MSM (`grep link= tests/studies`
finds none), so W-B golden arrays are its only guard. Keep them. The new stratum preflight
(finding 13) moves a refusal earlier and changes no number.

## Decisions requested by the orchestrator

| item | decision |
| --- | --- |
| R1 | confirmed: not an objection (quote in finding 16) |
| R2 | adopt the alternative: blocks-only stratum fluctuation nested on the marginal record. The target is both the stratum and marginal coefficients (finding 2) |
| D3 | include on every DR route via stratified `_reduced_column` (findings 3, 4) |
| new constant-term refusal | keep, as a stratum-prefixed `check_projection_rank` (finding 13) |
| scope | add natural course with strata (finding 5) and DR stratum replay (finding 6). Keep fold targeting out. Re-reason `cv_evaluation` (finding 7). F27, F21 and LTMLE stay out |
