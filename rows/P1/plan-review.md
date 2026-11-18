# P1 plan review (plan rev 1, code at `709e2207`)

**Verdict: amend then implement.**

Counts: blocker 1, major 5, minor 8, nit 3.

Reviewer: adversarial statistician and code reviewer, 2026-11-14. Every `file:line` below was
opened at cleverly-tmle `709e2207`. Scratch scripts are in
`/tmp/claude-0/-home-user/f9635f3d-2d15-5643-88e8-7d8ff09fe129/scratchpad/review1/`, run with
`/home/user/cleverly-tmle/.venv/bin/python` from the cleverly-tmle root (sizing scripts) or the
scratch directory (law scripts). The scratch directory is kept because the findings cite it.

## Verified plan claims

| claim (plan section) | verdict |
| --- | --- |
| `COMPOSITION_GAPS`, `effect_modification_gap`, `effect_modification_data_refusal` at `effect_modification.py:64-145` (3.1) | correct (`:64-101`, `:104-120`, `:123-145`) |
| `_refuse_effect_modification_settings` raises repeats and bootstrap at `tmle.py:4064-4067` (3.1) | correct |
| preflight call of the data refusal and `check_stratified_targets` at `tmle.py:2782-2788`; `ep_rule_condition` call at `:2806` (3.1, 3.6) | correct (`:2782-2790`, `:2804-2806`) |
| `missing_treatment_refusal` at `composite.py:481-630`, cross-fit X53 branch `:557-576`, F33 `:578-586`, `KNOWN_TREATMENT_DELTA_REFUSAL` `:544-545`, `_SUPPORTED_COMPOSITIONS` `:443-450`, design refusal axis list `:681` (1.3, 3.1) | correct |
| composite route replaces `data` and `nuisance` before every group at `tmle.py:5064-5079` (3.2) | correct |
| projection design evaluated on all prepared rows in `_fit_nuisances` (`tmle.py:4433-4438`) (3.2) | correct |
| `EffectModificationSet.evaluate` refuses through `effect_modification_data_refusal` (implicit in 3.1) | correct, `effect_modification.py:428-430`; narrowing the refusal is enough there |
| stratified fluctuation: one block `I(S=s) H_s / P_n(S=s)` per stratum, marginal score = weighted block sum (`tmle.py:5554-5560`) (2.2) | correct **on the difference scale only**; false on the log ratio (finding 1). The log-ratio branch has no stratified form today (`tmle.py:5137-5145`, comment at `:5141-5142` "Such a contrast refuses strata=") |
| stratum estimates read the stratum's own Gram (`M_s`) through the subset projection, curve embedded by `n/n_s` (2.2, 3.3) | correct as planned: `effect_modification_coefficients` normalises by the stratum mass (`influence.py:3374-3388`, `effect_modification.py:567-575`); `embed_stratum_curve` `_strata.py:61-70` |
| per-stratum projection `beta_s = M_s^{-1} E[phi tau | S=s]` is the projection within the stratum; equals the block coefficients of the interacted basis (2.2) | correct on both scales (block-diagonal Gram; the log-CRR risk is separable over strata). Marginal relation: `beta = M^{-1} sum_s p_s M_s beta_s` (worth stating in the docs) |
| `median_estimates` (`influence.py:2188-2290`), `median_covariance` (`results.py:574-628`), `median_bands` (`multiplier.py:1164`), `_combine_repeats` (`tmle.py:2697-2734`) (2.3) | correct. `median_covariance` takes any selected vector; a one-name call runs the scalar rule. Projection targets have `scale="level"` (`targets/builtin.py:1185-1210`), so the median is taken on the coefficient itself on both scales, which is right for a coefficient that can be negative |
| median asymptotics: every draw shares `P_n IC_beta`, so the coordinatewise median is asymptotically linear, `n d_r d_r' -> 0`, Wald statistic chi-square by Slutsky (2.3) | correct; the argument of `longitudinal-tmle.md:2081-2093` carries over unchanged. Finite-sample selection of the matrix-rule candidate does not change the limit |
| `covariance()` on a repeated point fit refuses today (`base.py:857-870`) (3.4) | correct (`base.py:863-873`) |
| `run_bootstrap` drops and counts a replicate that raises (implicit in 2.4) | correct (`inference/bootstrap.py:861-890`, `except Exception` at `:866`, count at `:880`); a singular unstratified Gram raises at `EffectModificationSet.evaluate` → `check_projection_rank` (`msm.py:188-210`) inside every replicate's `_fit_nuisances`. Stratified case: finding 5 |
| `_bootstrap_point_estimates` "refits through `_fit_single`" (3.5) | inaccurate: it calls `_nuisances` and `_retarget_detailed` (`tmle.py:6635-6680`), which skip the preflight. Matters for finding 5 |
| bootstrap support rule and the registered rows (`inference.md:677-697`), cross-fitted SE ratios 1.17 to 1.33 (`full-refit-bootstrap-and-derived-contrasts.md:73-79`) (2.4) | correct (1.1663 to 1.3336) |
| roadmap F2 sentence "A cross-fitted point-treatment fit prints its bootstrap as a diagnostic" is stale (6) | correct: `TMLE._bootstrap_diagnostic` returns `False` (`tmle.py:1186-1200`) |
| `check_rule_bootstrap` at `tmle.py:1474` (1.3) | correct |
| `ep_rule_condition` at `learned.py:2610-2650`, export `:92`, tests `test_learned_rule_ep.py:575-600` (3.6) | correct; the parametrized test starts at `:560` |
| `rule_disagreement` (`learned.py:989-1013`), 0.052 against 0.284 (`point-treatment-tmle.md:2125-2129`) (1.4 g4) | correct |
| T39 rows hold no learner in the key (`_support_rows.py:820-850`); T51 and T51.optimal (`:1410-1500`) (2.5, 8.5) | correct (`:836`, `:1449`, `:1480`); T51's own limit already says "The key holds neither the modifiers, the law, the learners nor n" |
| `EPMethod` refuses `repeats` above 1 and a non-default `Inference` (needed so lifting the TMLE refusals does not leak into `method="ep"`) | correct (`methods.py:1452-1475`); no new EP refusal is needed for repeats or the bootstrap |
| CCDDHNR locator (Definition 3.3, eq. 3.14, p. C30) as `docs/references.md:241-251` records it (0) | correct |
| sizing table of 5.0 (`calibration_pass`) | reproduced exactly (command 1) |
| control probabilities of 5.0 (0.70 shrink > 0.999 at 500; 0.5 SD bias 0.9987 at 500, > 0.9999 at 1,000; 0.10 SD passes 0.985 at 1,000) | reproduced (command 2) |
| `rep3_power_4k` noncentrality 14.27, power 0.933, 0.908 at 10% inflation | reproduced: 14.27, 0.933, 0.907 (command 3) |
| Fix-3 PR 2 flips the Wald scale of the learned-rule value (7) | correct: `ey_learned_rule` has `bounded="mean"` (`targets/builtin.py:1057-1058`) and the RM30 laws draw binary `Y` (`tests/studies/_learned_rule_law.py:132`); Fix-3 rule (a) applies (`git show 6019021:rows/Fix-3/plan.md:61`) |
| projection coefficients and Fix-3 (7, "confirm against Fix-3's audit list") | settled now: Fix-3 rule (b) keeps "working-model coefficients" on a binary outcome at today's normal reference, and its site list leaves the heterogeneity test and `ProjectionCurve` unchanged (`git show 6019021:rows/Fix-3/plan.md:61`, `:537-538`). Every `projection-compositions` law draws binary `Y` (`conditional_projection.py:220-245`). That study does not wait for Fix-3 PR 2 |
| `targeting.py:1333-1400` is how "the MSM group is blocked" (3.3) | inaccurate: it is the `StratumBlocks` helper of the reduction and mechanism alternations. Reusable, but cite it as such |
| `EffectModificationSet.subset` reruns the rank rule as `MSMSet.subset` does (3.3, "through the shipped `check_projection_rank`") | false: `EffectModificationSet.subset` only slices (`effect_modification.py:484-500`); the new check must form the stratum Gram itself |
| identification with a missing treatment needs `V` in `W` and `W` complete (2.1) | correct: modifiers must be adjustment columns (`effect_modification.py:425-437`, `study.py:4317-4325`), and the composite contract requires a complete `W` (`dr-tmle/theorem.md:325-333`) |
| influence curves of 2.1 on both scales | correct: the log-ratio numerators `c_t = phi(e - 1)`, `c_r = phi e` match the code's `H` (`influence.py:3337-3339`, `effect_modification.py:519-524`) with `g Pi` replaced by `g_c,a` |
| linear-remainder verdicts of 2.1 to 2.5 | pass the test of `guide/linear-remainder-audit.md`: no composition regresses anything on `g_n(W)` or `Qbar_n(A, W)`; the composite submodel is `c_a(V) C_a / g_c,a(W)` with `phi` known; repeats and the bootstrap add no term; the EP rule is the audit's learned-rule row |

## Findings

### 1. Blocker: the stratified log-ratio fluctuation does not solve the marginal score, so the marginal log-CRR coefficients under `strata=` are untargeted plug-ins

**Evidence.** Plan 2.2 says the marginal coefficients keep `IC_beta` because
`sum_s P_n(S=s)[1{S=s} H_s / P_n(S=s)] = H`. That identity needs `H_s = H` on stratum `s`. On the
log ratio the covariate reads the coefficients: `c_t = phi{expit(phi' beta) - 1}`,
`c_r = phi expit(phi' beta)` (`effect_modification.py:515-524`). Plan 3.3 builds block `s` from
`coefficients_at(beta_s)`, the stratum's own coefficients, which is what the stratum score needs.
The marginal score needs `coefficients_at(beta)` with the marginal `beta`, and
`expit(phi' beta_s) != expit(phi' beta)` pointwise whenever the effect differs by stratum (the
`strata` law is built so that it does). The marginal direction is then outside the span of the
blocks, so `P_n[c(V; beta) C/g (Y - Q*)] != 0` and the marginal plug-in carries the first-order
term `M^{-1} P_0[c(V; beta)/g (Q_0 - Q*)]`. The retarget reads the marginal estimates from the
unstratified `submodel` while the fluctuation solved only the blocks (`tmle.py:5195-5222`), so the
marginal influence curve has a nonzero mean. `strata_crr_4k` gates the 3 marginal log-ratio rows.
ST2 checks the marginal coefficients "at oracle nuisances", where the unsolved term vanishes, so
it cannot see this. That is the exact-law blind spot `CLAUDE.md` names.

**Remediation.** On the log ratio either (a) stack a marginal block `c_a(V; beta)` beside the
stratum blocks (it is redundant only on the difference scale) and alternate `beta` and every
`beta_s` with the fluctuation, or (b) report only the stratum coefficients under `strata=` on the
log ratio and refuse the marginal names there with the alternative "fit without strata= for the
marginal coefficients". Add a nonzero witness: at a declared wrong `Qbar` and oracle `g` on a
two-stratum law with stratum-specific effects, the marginal log-ratio coefficient under `strata=`
equals its functional (double robustness). Add a mutation control: drop the marginal block (or use
`beta_s` in its place), and the witness must fail by a limit computed at import.

### 2. Major: the `complete_case` control cannot reach its 0.6 SD floor on the `mtreat` law, and the declared escalation cannot fix it

**Evidence.** The control's displacement is the reweighting of `E[phi tau]` by `pi_A(W)`. On this
law `pi_A` moves mainly with `W3`, which is a modifier, and reweighting by a function of `V` moves
a linear projection only through the curvature of `E[tau | V]`. Command 4 (`cc.py`) gives the
complete-case displacement in efficient-SD units at n = 4,000 for intercept, `W1`, `W3`:
0.002, 0.001, 0.031 at the declared 1.2, and 0.010, 0.001, 0.059 at 2.0. Raising the `W3`
coefficient by steps of 0.2 never approaches 0.6. Loading the missingness on `W2` or `W1 W3`
gives at most 0.06 (`cc2.py`). The design test would refuse the declaration, so the gate cannot
pass for the wrong reason, but the plan as written cannot be declared.

**Remediation.** Choose the law now so that the missingness varies along a direction outside
`span(phi)` that carries effect heterogeneity. Two computed options (`cc3.py`): missingness
`logit P(Delta_A = 1 | A, W) = 1 + c sin(pi W3) - 0.5 A` with `V = (W1, W3)` gives an intercept
displacement of 0.35 SD at `c = 1.2` and 0.54 at `c = 2.0`, so `c` of about 2.5 is needed. With
`V = (W1)` and the declared `W3` loading, it gives 0.54 at 1.2 and 0.82 at 2.0. Recompute the
`no_treatment_observation` displacement on the chosen law. The escalation rule is a search over
the law before declaration; state its upper limit and what happens if the floor is not reached.

### 3. Major: the calibration budget of `projection-compositions` is not supported by the arm-pooled rule at the planned pilot sizes

**Evidence.** The plan predicts R = 3,600 to 4,800 from `0.999^48` and treats 800-draw pilots as
adequate for `insample_2k`, `insample_crr_2k` and `rep3_sl_2k`. In `insample_2k` the Wald row and
the bootstrap row of one coefficient share the same point estimates, hence the same empirical SD,
so their pilot noise is almost perfectly correlated. Command 5 (`sizing51.py`) runs
`calibration_family_pass_probability` with ten arms (the three expensive arms of 6, 6 and 3 cells
on 800-draw pilots, seven GLM arms on 2,400), every true ratio 1, and within-arm noise correlation
`rho`. The smallest multiple of 400 with family pass ≥ 0.95 is 5,600 at `rho = 0`, 8,400 at 0.5,
19,200 at 0.8, and none up to 50,000 at 1.0. With 2,400-draw pilots everywhere it is 4,400, 5,200,
7,200 and 9,600. `rep3_sl_2k` alone costs about 111 s per replicate, so R = 9,600 is about
296 CPU-h for that group against the 111 to 148 budgeted. The pilot-SD caveat of
`guide/studies.md` ("Sizing") is exactly this case.

**Remediation.** Declare the arm grouping and the label-correlation function in the plan. Compute
R in the design test before choosing pilot sizes. Raise the expensive pilots to the size the rule
needs (at least 2,400; 4,800 if the Wald and bootstrap rows share an arm), or apply the guide's
per-arm fallback explicitly. Rebudget 5.1 and 5.3 on the computed R. Never lower R to fit the
queue (the best-option rule).

### 4. Major: the `strata` law's outcome learner is misspecified, so its calibration cells do not measure the calibrated case

**Evidence.** The `strata` blip adds `0.5 S - 0.4 S W1` (plan 5.1). With `outcome_by_arm`, the
arm-1 regression needs an `S x W1` interaction. The study's `spline_glm` is
`SplineTransformer` followed by a main-terms `LogisticRegression` (`conditional_projection.py:658-660`),
which is additive and cannot represent it. The shipped study's calibration groups all use
"learners that are consistent for the law" (`method-evidence/conditional-projection.md:214`). With a
misspecified `Qbar` and an MLE logistic `g`, the targeted point stays consistent, but the
influence-curve SE omits the projection on the `g` scores and is conservative. A
`strata_4k`/`strata_crr_4k` row could then read above the band for a reason unrelated to the
composition, and it would feed the red-cell reading of finding 1 noise.

**Remediation.** Give the `strata` groups an outcome learner whose span holds the law, for example
the spline GLM on `[W1, W2, W3, S, S W1]` per arm or a per-stratum spline GLM. Have the design test
assert that the learner's population limit equals `Qbar_0` to quadrature tolerance.

### 5. Major: stratum-singular resamples are not refused in bootstrap replicates, so they can enter the percentile interval silently

**Evidence.** Plan 3.3 places `check_stratified_projection_design` at the preflight
(`tmle.py:2788`) and in `CausalStudy.identify`. A bootstrap replicate runs
`_bootstrap_point_estimates` → `_nuisances` → `_retarget_detailed` (`tmle.py:6635-6680`), with no
preflight. The unstratified rank check survives because `EffectModificationSet.evaluate` runs in
every `_fit_nuisances` (`tmle.py:4433-4438`). The per-stratum projection runs on
`EffectModificationSet.subset`, which does not check rank (`effect_modification.py:484-500`), and
`project` solves with `np.linalg.solve` (`effect_modification.py:573`). A near-singular stratum
Gram on a resample (an `Indicators` level or a tail spline that a small stratum barely holds)
returns a large coefficient instead of raising. Raising matters because `run_bootstrap` drops and
counts a replicate only when it raises (`bootstrap.py:861-890`), and the failed share drives the
`bootstrap_conditional` reading of 5.0.

**Remediation.** Run the per-stratum rank rule where the stratified projection is formed, either in
`_fit_nuisances` beside `EffectModificationSet.evaluate` or at the top of the stratum branch of
`_stratum_estimates`, so every replicate and every repeat meets it. Add a test BT6: a resample that
makes one stratum's basis singular raises `DataError` with the R7-strata-rank text, and is dropped
and counted.

### 6. Major: ST4's mutations cannot fail as specified, and ST1 needs a non-oracle `Qbar`

**Evidence.** (a) "Block normaliser `1/P_n(S=s)` dropped ... misses the stratum truth": scaling a
block's columns does not change the span of the fluctuation, so the targeted `Q*` and every point
estimate are unchanged. The normaliser matters only in the curve embedding (`_strata.py:61-70`,
`n/n_s`), which a point check cannot see. (b) "The full-sample `M` in place of `M_s`": the two are
equal in population whenever the law of `V` does not depend on `S`. The `strata` study law has `S`
independent of `W`, and ST3/ST4 do not require a `V | S` dependence. (c) ST1 compares the
stratified fit with the interacted-basis fit "with the same nuisances". At oracle nuisances both
agree even if the log-ratio blocks used the marginal `beta` in place of `beta_s`, because the score
term vanishes at the truth.

**Remediation.** Put ST4 on a law where the distribution of `V` differs by stratum. Assert at
import that `M_s - M` is at least a stated amount. Check the normaliser mutation against the
stratum curve (Gateaux derivative and variance), not the point. Run ST1 at a declared wrong `Qbar`
with oracle `g`, both scales, so the per-stratum `beta_s` in the log-ratio covariate is load-bearing.
Add the mutation "marginal `beta` in the stratum blocks", which must fail ST1 on the log ratio.

### 7. Minor: the `learned-rule-ep-declared` prediction holds only if the six cells pool into two arms

**Evidence.** Command 6 (`sizing.py`). With 1,400-draw pilots, cells independent, true ratio 1:
one arm of six needs R = 3,600, two arms of three (S, L) need 4,000, and six one-cell arms need
11,600. At the registered T51/T51.optimal ratios (0.999, 1.008, 0.985) in two arms: 4,000. At the
pilot values the plan quotes (0.997 to 1.018) in six one-cell arms: 26,800. The shipped sibling
sized per cell and ran 7,200 (`tests/studies/learned_rule_ep_properties.py:118-143`).

**Remediation.** Declare the arms (`__S`, `__L`) and the label correlation in 5.2, and say why the
three laws of one curve may share an arm under the pooled reading. Budget 5.2 at the computed R.

### 8. Minor: the page list of section 6 misses pages and generated texts that state the refusals being lifted

**Evidence.**
- `docs/technical-reference/method-evidence/conditional-projection.md:217`: "`strata=`, ..., missing treatment values, repeated out-of-fold fits and the bootstrap refuse before fitting".
- `docs/technical-reference/method-evidence/learned-rule-ep.md:222-223` and `:356`: a declared sieve or final learner reads experimental.
- `src/cleverly/_support_rows.py:3305-3308`: the T49/T50 common limit "strata=, an intermediate variable, missing treatment values, repeats and the bootstrap refuse".
- `_support_rows.py` T51 `ep_limits[0]`: "A declared sieve or final learner reads experimental".
- `docs/architecture-invariants.md:290`: the status table lists `median_covariance` for longitudinal repeats only. A point projection under repeats now uses it.
- `tests/unit/test_conditional_contrast.py:154` and `:163` parametrize the lifted refusals. Section 4 implies them; name them.

**Remediation.** Add these to section 6 and 3.6.

### 9. Minor: the repeated-row red-cell reading compares the wrong quantities, and its owner leaves the roadmap

**Evidence.** If the displacement share is `s = d^2/(sigma^2 + d^2)`, the reported SE is inflated by
`1/sqrt(1 - s)`, about `1 + s/2`. The reading accepts an SE-ratio excess up to `s`, so it would
attribute up to twice the explainable excess to the median rule. With R = 3, the median draw's
displacement is exactly 0, so "the median over draws of the share" is the smaller of the other two
shares. The reading also names owner P1, which PR 4 deletes from the roadmap.

**Remediation.** Publish `se_without_displacement` (the median rule with `d_r = 0`) and read the row
as a split adjustment only when the SE ratio computed from that column lies in the band. Name the
owner as the row that succeeds P1 (8.6), or P1 until PR 4 with the move written into PR 4.

### 10. Minor: `mtreat_dr_4k`'s pass probability is copied from MT2's oracle construction rather than computed for the study's learners

**Evidence.** On `mtreat`, `pi_A(W)` and `g(a | Delta_A = 1, W)` are not logistic-linear in `W`
(mixture over `A`, and a log ratio of expits in `W3`), so the main-terms logistic GLMs are
misspecified. Command 7 (`mtreat_dr_bias.py`, n = 2,000,000 GLM fit): the largest relative error of
`g_c,a` is 1.5%, and the one-step bias of the three coefficients under the declared wrong `Qbar` is
−0.004, −0.002 and −0.000 SD at n = 4,000. So the claim holds. The same run gives the
`no_treatment_observation` displacement as −1.75, −0.51 and +4.12 SD, so `W1` barely clears the
0.5 SD row rule.

**Remediation.** Have the design test compute both numbers from the GLM limits of the three factors,
not from MT2. Name the control's rows on the chosen law (finding 2 changes it).

### 11. Minor: the `marginal_as_stratum` control cannot load on `W3`

**Evidence.** Command 8 (`strata.py`). Stratum-1 minus marginal truth in stratum-1 SDs at
n = 4,000 is +2.80 (intercept), −1.35 (`W1`) and 0.00 (`W3`), because `S` enters the blip only
through `0.5 S - 0.4 S W1` and is independent of `W`. The plan's assertion "on every coefficient
the control publishes" cannot hold for `W3`.

**Remediation.** Declare the control's rows as the intercept and `W1`.

### 12. Minor: the F2 reason is planned in a helper shared with longitudinal results

**Evidence.** Plan 3.5 adds the F2 sentence in `attach_bootstrap` for every key whose splitting is
not `in_sample`. `attach_bootstrap` serves `TMLEResult` and `LongitudinalResult`
(`inference/results.py:1310-1325`), and the sentence names "the cross-fitted ATE".

**Remediation.** Pass the reason from the point-treatment estimator, or word it so that it is true
for every kind it reaches, and test both.

### 13. Minor: per-replicate costs of the composite groups are below the measured sibling

**Evidence.** The plan budgets the `mtreat_*` groups at 0.15 to 0.3 s per replicate. The shipped
missing-outcome groups at n = 4,000 measured 0.54 and 0.69 s (`conditional_projection.py:493-494`),
and the composite fits three factors.

**Remediation.** Budget from the sibling's measured cost until the smoke replaces it.

### 14. Minor: plan 3.3's rank-check wording and the `_blocked` citation

**Evidence.** See the claims table: `EffectModificationSet.subset` does not rank-check, and
`targeting.py:1333-1400` is the reduction and mechanism `StratumBlocks` helper.

**Remediation.** Write the stratum Gram and `check_projection_rank(gram_s, terms, axis=...)` into
3.3. Cite the helper for what it is.

### 15. Nit: `0.999^48`

At R = 3,600 the per-row pass is 0.99899, and the product over 48 independent rows is 0.964, not
0.953 (command 1). The conclusion is unchanged and moot after finding 3.

### 16. Nit: MT5 "bit for bit"

The composite multiplies three bounded factors and clips the product
(`dr-tmle/theorem.md:336-340`). Equality with the missing-outcome route holds only when no bound
binds, and up to the order of floating-point operations. Assert to `1e-12` on a law with no
binding bound.

### 17. Nit: reserve F42 now

`TRACKER.md:104` lists F42 as the next free ID. Reserving it in PR 4 risks a collision; reserve it
when the plan is accepted.

## Answers to section 8

- **8.1 Median or mean.** Median, agreed. The asymptotic argument is sound (every draw shares
  `P_n IC_beta`), and the median matches every other non-learned-rule target. Fix the red-cell
  reading per finding 9.
- **8.2 MSM `covariance()` under repeats.** Not in this row, agreed. Write `DrawProjection`
  generically, as planned.
- **8.3 Z-estimator argument for the in-sample bootstrap.** State it as the package's reasoning
  and cite nothing, agreed. Link X55 (a), which already names Tang and Westling (2024) Theorem 3.4
  as the base of the in-sample finite-dimensional case (`docs/roadmap.md:1263-1270`), so the docs
  do not imply a read source. Bootstrap labelling is accepted already.
- **8.4 `L` with the default CV sieve.** Agreed. It is the harder path, and the key holds neither
  choice.
- **8.5 Any declared learner once `L` passes.** Agreed, and consistent with the support-row
  convention. `T39.*` and `T51` keys hold no learner, and their limits say another learner "rests
  on the theory alone" (`_support_rows.py:836-860`, `:1425-1432`). The limit sentence must state
  that C3 (a limiting fold rule) is the user's condition on the learner, name the measured learner
  (shallow boosting, `max_depth=2`), and say that a more variable learner may need a larger n
  (as T39 does).
- **8.6 Theory-blocked EP claims.** One future-investigations row, agreed. Reserve F42 now
  (finding 17).
- **8.7 `rep3_sl_2k`.** Yes, it stays. Size its pilot by finding 3, not to 800 draws.
- **8.8 `boot_stacked_2k`.** Yes, as a reporting cell.

## Other row checks with no finding

- **Missing treatment, both scales.** The composite clever covariate `c_a(V) C_a / g_c,a` and the
  alternation of the log ratio run unchanged on the composite view. `solve_with_projection` reads
  `build_submodel`, which reads the replaced `nuisance` (`targeting.py:520-531`, `:862`), and the
  composite mechanism travels column by column off the simplex (`composite.py:39-43`).
  Identification needs `V` within a complete `W`, which the modifier rule and the composite
  contract enforce. No finding beyond 2 and 10.
- **Repeats.** The matrix rule handles a coefficient vector. The Wald test on the median vector and
  the matrix rule is asymptotically `chi2_q` under the null, and conservative in finite samples by
  the displacement. The log-ratio coefficients are on the `level` scale, so no log transform is
  wrongly applied. No finding beyond 9.
- **Bootstrap.** A vector of projection names is returned per replicate (`tmle.py:6676-6680`). An
  unstratified singular resample raises in `evaluate` and is counted. Stratified: finding 5.
- **EP declared study.** n = 16,000, three laws, the shrink control and the fold-leak control can
  each fail (0.70 shrink below the band with probability ≈ 1 at R = 500; the shipped leak read
  coverage 0.008). Q5: see 8.5.
- **Fix-3 ordering.** The plan's claim holds for `learned-rule-ep-declared`, and
  `projection-compositions` need not wait (claims table).
- **Scope.** Each PR 1 extension uses standard steps: the indicator reduction, a finite partition,
  a fixed-R median and the shipped bootstrap rule. The new refusals are explicit and well-placed.
  `EPMethod` already refuses repeats and the bootstrap, so lifting the TMLE refusals does not leak
  into `method="ep"`.

## Commands and outputs

1. Sizing table (`sizing.py`, first run, before its table loop was disabled):
   `.venv/bin/python <scratch>/sizing.py` printed rows identical to plan 5.0, for example
   `3600 [0.999 0.995 0.96 0.82 0.943 0.764]`, and `0.999^48 at 3600: 0.9636297037878012`.
2. `ctl.py`: `shrunk 0.70 R=500: 0.999999999999997`; `bias disc 0.5 R=500: 0.99871 R=1000: 0.99999995`;
   `bias equiv 0.10 R=1000: 0.98490`.
3. `pw.py`: `ncp 14.27 power 0.933 infl10% 0.907`.
4. `cc.py`: `1.2 ... cc-full / SD: [0.002 0.001 0.031]`, `1.4 [0.003 0.001 0.04]`,
   `1.6 [0.004 0.001 0.047]`, `2.0 [0.01 0.001 0.059]`. `cc2.py`: `2.0*W2 [0.055 0.048 0.001]`,
   `3.0*W3^2 [-0.003 0.008 -0.446]`, `2*W1*W3 [0.002 -0.029 0.042]`. `cc3.py`:
   `V=(W1,W3) sin(piW3) 1.2 [0.35 0.009 -0.113]`, `2.0 [0.544 0.012 -0.265]`;
   `V=(W1) W3 1.2 [0.537 0.011]`, `2.0 [0.824 0.014]`.
5. `sizing51.py`: `rho 0.0 800/2400 pilots: 5600 | 2400/2400: 4400 | 4800/4800: 4000`;
   `rho 0.5: 8400 | 5200 | 4400`; `rho 0.8: 19200 | 7200 | 4800`; `rho 1.0: None | 9600 | 5600`.
6. `sizing.py`: `5.2 one arm of 6: (3600, 0.0)`; `two arms of 3: (4000, 0.0)`;
   `six arms: (11600, 0.0)`; `six arms at shipped pilot values: (26800, 0.0)`;
   `two arms of 3 at registered ratios: (4000, 0.0)`; `one arm of 6 at registered ratios: (3600, 0.0)`.
7. `mtreat_dr_bias.py`: `max|gc_n-gc0|/gc0 0.01537`; `bias/SD GLM factors (one-step approx): [-0.004 -0.002 -0.]`;
   `bias/SD oracle factors: [0. 0. 0.]`; `bias/SD pi_A->1 control: [-1.753 -0.509 4.123]`;
   `SD at n=4000 [0.0196 0.0334 0.0353]`.
8. `strata.py`: `(stratum1-marginal)/sd1 [ 2.798 -1.349 0. ]`; `(stratum0-marginal)/sd0 [-2.296 1.123 0.004]`.
