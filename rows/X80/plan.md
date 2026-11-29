# X80 plan: ratio trimming on the hazard path

Rev 4, 2026-11-29

Roadmap X80 (cleverly-tmle `docs/roadmap.md:1524-1529`): `LTMLE` refuses `ratio_trim=` beside
`survival_model="hazard"` (R-d1). This row builds the trim there and removes R-d1. Code is cited
at cleverly-tmle `197a7f5` (main, 2026-11-28).

## 0. Sources read

Software code was read in this thread. The papers were read by the local research session
(`rows/X80/sources.md`, 2026-11-28); the version read is named in each row, and locators are
those of that version.

| source | version read | locator | what it gives |
| --- | --- | --- | --- |
| `lmtp` 1.5.4 code | GitHub `nt-williams/lmtp` @ f04a2b4, DESCRIPTION `Version: 1.5.4` | `R/utils.R:41-42` (`trim <- function(x, trim) pmin(x, quantile(x, trim, na.rm = TRUE))`), `R/density_ratios.R:21`, `R/lmtp_control.R:6-9` | the quantile trim of the `n x T` per-node density-ratio matrix, zeros included. The quantile trim is `lmtp` software behaviour, which the package's `ratio_trim=` transcribes (`src/cleverly/longitudinal/ratio_trim.py:1-35`). `lmtp` has no hazard model, so it defines nothing on the hazard path |
| `survtmle` code | GitHub `benkeser/survtmle` @ f973bca, 1.1.3.9000 | `R/censoring_estimate.R:243-246`, `R/treatment_estimate.R:176-182`, `R/survtmle.R:128` | `gtol`: a fixed lower bound on the treatment probability and, separately, on the cumulative censoring survival `G_dC`. A bound, not a quantile trim |
| `concrete` 1.1.0 code | GitHub `imbroglio-dc/concrete` @ c778933 | `R/formatArguments.R:49, 171-177` | `MinNuisance` (default `5/sqrt(n)/log(n)`): a lower bound on the denominator of the clever covariate, the product of the propensity and the lagged censoring survival. A bound, not a quantile trim |
| Moore and van der Laan (2009), *J Biopharm Stat* 19(6):1099-1131, doi:10.1080/10543400903243017 | PMC2895464 author manuscript, full text (published version not accessed) | Section 4.1; clever covariates (11)-(12); efficient influence curves (15)-(16); Section 7 | the hazard TMLE and its clever covariate $-I(A = a)/(g(a)\,\bar G(t- \mid A, W)) \times S(t_k \mid A, W)/S(t \mid A, W)$, a function of the arm applied at the target arm to every $W$. Section 7 recommends checking $\bar G(t- \mid A, W) > 0.1$, a diagnostic. No trim |
| Cai and van der Laan (2020), *Biometrics* 76(3):722-733, doi:10.1111/biom.13172 | arXiv:1802.09479v3 (published version closed) | equation (3), Algorithm 1, Section 4.3 | the one-step hazard TMLE: $h$ evaluated at $(k, A_i, W_i)$ for the fit and at $(k, 1, W)$ for every $W$ in the update. Positivity assumed. No trim |
| Petersen, Porter, Gruber, Wang and van der Laan (2012), *Stat Methods Med Res* 21(1):31-54, doi:10.1177/0962280210386207 | PMC4107929 author manuscript, full text | Section 3.3 | a double-robust estimator stays consistent when $Q_n$ is consistent and $g_n$ converges to a $g^*$ that satisfies positivity. Point treatment; no hazard remainder and no rate |
| Gruber, Phillips, Lee and van der Laan (2022), *Am J Epidemiol* 191(9):1640-1651, doi:10.1093/aje/kwac087 | published full text (Web Appendices not read) | Introduction and Discussion; simulation study 1, Table 2 | quantile truncation leaves an asymptotic bias that "eventually swamps variance, rendering nominal confidence interval coverage and hypothesis tests invalid"; it calls the quantile rule a "popular but flawed" heuristic. In Table 2 the 95th and 99th quantile biases persist with $n$ for TMLE with a misspecified outcome regression, not with a correct one |
| Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542):846-857, doi:10.1080/01621459.2021.1955691 | arXiv:2006.01366v4 and the JASA supplement (main text closed) | TMLE Step 2 (p. 20); Theorems 3 and 4 | no density-ratio trim in the paper or its supplement; weights used untrimmed, with bounded ratios assumed |
| Hoffman et al. (2023), *Epidemiology*, doi:10.1097/EDE.0000000000001764 | arXiv:2304.09460v3 | "Practical guidance and considerations"; limitations paragraph | advises truncating density ratios at a threshold such as the 98th quantile, "may have potential for biases"; no formula |
| Benkeser, Carone and Gilbert (2018); Rytgaard, Gerds and van der Laan (2022); Rytgaard and van der Laan (2024) | as `rows/X80/sources.md` sections 2-4 | | positivity assumptions and, in Benkeser et al., bounds on incidences and hazards (`node_bounds=`). No weight trim |
| package derivation, shipped | `docs/technical-reference/longitudinal-tmle.md:2259-2263`; `tests/studies/_option_trim_law.py:1-17` | | the shipped iterated-mean trim's limit remainder $\sum_t P_0[(\tilde R_t - R_t)(Q^*_{t+1} - Q^*_t)]$, carried to the hazard EIF in section 2.3 |

No source read defines a quantile trim of the hazard clever covariate, per node or cumulative,
and none gives a remainder or inference argument for a trimmed hazard TMLE. The two hazard
packages bound the weight's denominator at a fixed lower level (`survtmle` per factor, `concrete`
on the product), close to what `g_bounds=` does on the cumulative product `g G_k`
(`sequential.py:447-466, 537`). The per-node quantile rule on the hazard path is therefore this
package's step, and section 9 Q1 is closed.

## 1. Scope

**Ships.** `LTMLE(survival_model="hazard", ratio_trim=q)` and `Targeting(ratio_trim=q)` on a
hazard `CausalStudy`, on every hazard engine the package ships, with the trim rule of the
iterated-mean path unchanged:

- the baseline-treatment engine (`hazard.py`, both `targeting="iterative"` (`per_horizon`) and
  `"one_step"`), single cause and competing risks, `node_bounds=`, `hazard_pooling="pooled"`,
  in sample and cross-fitted;
- the path engine of a treatment at several nodes (X70 (a), `is_multinode`);
- the weighted walk of a first-node modified treatment policy (`target_mtp`);
- the backward pass with covariates after baseline (`hazard_backward.py`, X70 (b1), (b2));
- the hazard working model `msm=` (`target_hazard_msm`, one-step only).

A fit whose trim moves a positive observed per-node ratio takes `"trimmed_ratio_plugin"` and
reports the point estimate with the plug-in diagnostic, exactly as on the iterated-mean path. F30
still owns any interval.

**Supported rows.** `G65` (the next free `G` id at `197a7f5`) covers the point estimate on the
single-cause baseline-treatment design, static regimens and known stochastic policies at the
treatment node, both algorithms, in sample and cross-fitted over five folds, with the study's
correct node-wise logistic hazard learner. These are the compositions section 5 gates. Every other
hazard composition with `ratio_trim=` (rule regimens, competing risks, `node_bounds=`, pooled
hazards, the path engine, the MTP walk, the backward pass, `msm=`, any other learner) reads
experimental.

**Refused, new text.** A `Separable(...)` regimen beside `ratio_trim=` on the hazard path. The
separable weights $H_Y$ and $H_D$ (`src/cleverly/longitudinal/separable.py:25-36`) read two
treatment arms, $a_Y$ and $a_D$, and multiply $1/(g\,G_k)$ by a ratio of survival and
cause-specific hazard factors under the two components. So the regimen has no single matrix of
per-node density ratios whose quantile would set $Q$, and the extra factor is a function of the
outcome hazards, which no density-ratio trim names. The separable fit's robustness claim
(consistent when the mechanism and either factor are correct, `separable.py:41-44`) would also
need a new remainder argument under a trim, which no source gives. The text:

> ratio_trim= trims each regimen's per-node density ratios at a quantile of their n x T matrix, as
> lmtp's .trim does. A separable regimen's weight reads two treatment arms and multiplies them by a
> ratio of survival and cause-specific hazard factors, so it has no single matrix of per-node
> density ratios whose quantile would set the threshold, and no result gives the remainder of a
> trimmed separable fit. Alternative: Fit the separable regimen without ratio_trim= and bound the
> treatment mechanism with g_bounds=, or trim a static, rule or policy regimen.

Reason `INVALID_DECLARATION`: the declared trim has no defining matrix on this regimen, so the
analysis cannot run as declared, the IPSI precedent (`IPSI_RATIO_TRIM_REFUSAL`,
`src/cleverly/methods.py:229-234`, a tilt node with no such ratio). `IMPLEMENTATION_GAP` would
claim a valid method awaiting code, and it must name a roadmap item (`_refusal.py:78`); no
source defines the method, so there is none to name. It is raised at the call site of
`resolve_separable` (`estimator.py:7000`; `resolve_separable` at `separable.py:324` does not
receive `ratio_trim`), before any learner, and pinned by its text in
`tests/unit/test_longitudinal_ratio_trim.py`. Separable regimens are hazard-only
(`separable.py:136-149`), so no iterated-mean refusal is needed.

**Unchanged.** `SurvivalCTMLE` (`collaborative.py:270`) and `SurvivalDRTMLE`
(`drift.py:1275, 1783`) keep their refusals: those are other estimators, owned by X62 and X50.
`IPSI` keeps its refusal. The trim rule itself (entries, zero pattern, type-7 threshold over the
pooled out-of-fold matrix, product of per-node minima, composition with `g_bounds`) is not
changed.

**Out of scope.** An interval after trimming (F30). A data-tuned quantile (X75).

## 2. Theory

### 2.1 Estimand and identification

Unchanged: $\psi_{r,j}(t) = E \sum_a q_r(a \mid W) F_j(t \mid a, W)$ of `hazard.py:1-20`, and
$E \sum_u q_r(u \mid W) F_j(t \mid u, W)$ on the path engine (`hazard.py:22-29`). The trim changes
the estimator, not the estimand, as on the iterated-mean path.

### 2.2 The trimmed weight

The shipped hazard EIF (`hazard.py:30-44`, citing Moore and van der Laan 2009, Section 4.1,
(11)-(16), read in PMC2895464) has the clever covariate

$$h^{r,j,t}_l(k, a, W) = w_{r,k}(a, W)\,\kappa^{j,t}_l(k, a, W), \qquad
w_{r,k}(a, W) = \frac{q_r(a \mid W)}{g(a \mid W)\,G_k(a, W)},$$

with $\kappa$ the bracket $1\{l = j\} - (F_j(t) - F_j(k))/S(k)$ and
$G_k = \prod_{s \le k} c_s$. $G_k$ includes the node-$k$ retention because a unit is censored at a
node before its event there is seen (`hazard.py:45-47`). That is the package's convention; Moore and
van der Laan's covariate holds $\bar G(t- \mid A, W)$, the order with the event first. The code holds
$w_{r,k}(a) = q_r(a) \cdot$ `inverse[:, k, a]`, with `inverse` $= 1/\mathrm{bound}(g G_k)$ per level
(`hazard.py:1722`), the bounded level cumulative coming from
`mechanism.cumulative_with_unbounded(data, level, g_bounds)` (`estimator.py:4163`).

**Per-node factors.** On the baseline design write the untrimmed weight as
$w_{r,k}(a) = \prod_{s \le k} e_{r,s}(a)$ with

$$e_{r,1}(a) = \frac{q_r(a \mid W)}{g(a \mid W)\,c_1(a, W)}, \qquad
e_{r,s}(a) = \frac{1}{c_s(a, W)}, \ s \ge 2 \ \text{(held design)}.$$

On the path engine a slot $u$ (one full treatment path) has
$e_{r,s}(u) = q_{r,s}(u_s \mid \bar u_{s-1}, W) / (g_s(u_s \mid \bar u_{s-1}, W)\, c_s(\bar u_s, W))$.
At the observed arm or slot of a unit at risk and uncensored at node $s$, $e_{r,s}$ is exactly the
`lmtp` entry $r_s$ of the shipped trim (`node_ratio_entries`, `ratio_trim.py:146-193`): the
treatment and censoring factor of the node together, with the policy density in the numerator.
So the observed entries, their zero pattern and the threshold $Q_{q,r}$ are those of `trim_ratios`
(`ratio_trim.py:196`), computed once per regimen over the pooled out-of-fold mechanism, as the
hazard block already does (`estimator.py:7960-7966`).

**The rule.** Every per-node factor is capped at $Q = Q_{q,r}$, and the capped product composes
with `g_bounds` through the cumulative it implies, as the shipped `_trimmed_cumulative` does
(`sequential.py:498-516`). For regimen $r$, node $k$ and arm $a$ (or slot $u$), let
$\tau_{r,k}$ say that some $e_{r,s} > Q$ with $s \le k$ (the cell is touched), and let
$m_{r,k}$ be the regimen's density mass through $k$: $q_r(a \mid W)$ on the baseline design,
$\prod_{s \le k} q_{r,s}(u_s \mid \bar u_{s-1}, W)$ on a slot. The implied cumulative is

$$\tilde c_{r,k} = \begin{cases} m_{r,k} \big/ \prod_{s \le k} \min\{e_{r,s}, Q\} &
\tau_{r,k} \text{ and } m_{r,k} > 0, \\ (g G)_k & \text{otherwise (the shipped raw prefix)}, \end{cases}$$

and the trimmed weight is

$$\tilde w_{r,k} = \frac{m_{r,k}}{B_r(\tilde c_{r,k})}\; \prod_{s > k} q_{r,s}(u_s \mid \bar u_{s-1}, W),$$

with the last product empty on the baseline design, $\tilde w = 0$ where $m_{r,k} = 0$ (never
$0/0$), and $B_r$ the bound pair `bound(., lower, upper)`, except that on a touched cell of a
regimen $r$ with a policy node only the lower bound applies, $\max(\tilde c, \text{lower})$. The
policy flag is the **owner regimen's** `has_policy`: the level plans (`hazard.py:1235-1237`) and the
slot plans (`hazard.py:2447-2454`) are static `Regimen`s whose own flag is False.

The future factor $\prod_{s > k} q_{r,s}$ is required. The shipped slot weight is the whole-path
mass over the cumulative mechanism through $k$: `PathSlots.q[owner, :, u]` holds the product of the
policy densities over all nodes (`branch = mass * at[:, code]`, `hazard.py:2369`, stored at
`:2418`), and `HazardInputs.path_weight` sums $q_r(u)\,$`inverse[:, k, u]` over the slots carrying
the observed prefix (`hazard.py:763-771`; module docstring `:22-27`). Untrimmed,
$\prod_{s \le k} e_{r,s}(u) = q_r(u)/(gG)_k(u) / \prod_{s > k} q_{r,s}(u_s)$, so a rule without the
future factor would sum the bracket over future branches with weight one instead of their
probabilities, and would be wrong for a policy at any node after $k$ even when the trim moves
nothing.

**Properties.** On an untouched cell $\tilde c = (gG)_k$, so $\tilde w = q_r/\mathrm{bound}((gG)_k)$
(times the future mass on a slot), the shipped weight for every bound pair; the implementation
returns the shipped expression there, so an untouched cell is bit-identical. On the baseline
design, at the observed arm, $\tilde w_{r,k}$ equals the shipped iterated-mean trimmed weight
$\pi_{\mathrm{cum}}/\mathrm{bound}(\pi_{\mathrm{cum}}/\tilde R_k)$ of the same plan, because
$\prod_{s \le k} \min\{e_{r,s}, Q\} = \tilde R_k$ there. On the path engine a single slot's
weight carries its future factor $\prod_{s>k} q_{r,s}(u_s)$, so it does not equal the
iterated-mean weight; the identity holds for the prefix-class sum that `path_weight()` returns
(`hazard.py:763-771`): $\tilde c_{r,k}$ depends only on the prefix, and the future densities of
one owner's slots sum to one for every unit (`_enumerate_paths` drops a branch only when it is
zero for every unit, `hazard.py:2369-2374`), so
$\sum_{u:\,\bar u_k = \bar A_k} \tilde w_{r,k}(u) = \pi_{\mathrm{cum},k}/B_r(\tilde c_{r,k})$.

**Where the per-node densities come from.** `PathSlots` stores only the product $q_r(u)$. The
trimmed path weight recomputes $q_{r,s}(u_s \mid \bar u_{s-1}, W)$ per node with
`counterfactual_policy_density(regimen, data, s, codes)` on the slot's codes (and the attached
`plan.policy_at(s)` at a tilt node, as `_enumerate_paths` does, `hazard.py:2336-2340`), only when a
trim is set, so an untrimmed fit keeps its memory and its arithmetic. A test pins that the product
of the recomputed densities equals `PathSlots.q` at $10^{-15}$.

**Why it is evaluated at every arm.** The hazard TMLE's submodel is
$\eta_l(\epsilon) = \eta_l + \sum_m \epsilon_m h^m_l$ on the hazards at every arm
(`hazard.py:49-52`), so the clever covariate is one function of $(k, a, W)$, read at the observed
arm by the score and at the regimen's arms by the plug-in. Moore and van der Laan (Section 4.1)
and Cai and van der Laan (Algorithm 1, Section 4.3) both fit on the observed rows and apply the
covariate at the target arm to every $W$. On a baseline design, $\tilde w(a, W)$ at a
counterfactual arm is the same function that observed units with $A = a$ read, so the extension
adds no value beyond capping the factor function. Section 9 Q2 gives the comparison with an
observed-arm loss weight.

**MTP walk and backward pass.** Both read the weight at the observed history from
`mechanism.cumulative(_with_unbounded)(data, plan, ...)` of the regimen plan (`estimator.py:4197`,
`hazard.py:1965-1972`; `hazard_backward.py:1307, 1627`), which applies the attached trim, so
their trimmed weight is the shipped iterated-mean one with no new rule. They still need the
records of section 3.

### 2.3 Remainder and the limit

For any hazards $\lambda$ with the true mechanism,
$\psi(\lambda) - \psi_0 = -P_0 D_{w_0}(\lambda)$ exactly (the hazard term of the EIF is unbiased
for the plug-in error when $g$ and $G$ are true; this is the double-robust identity the shipped
untrimmed fit rests on). The trimmed fit solves $P_n D_{\tilde w}(\lambda^*) = 0$ at the observed
arm. In the limit $\bar\lambda$,

$$\psi(\bar\lambda) - \psi_0 = P_0\big[D_{\tilde w}(\bar\lambda) - D_{w_0}(\bar\lambda)\big]
= \sum_{k \le t} P_0\Big[(\tilde w_{r,k} - w_{r,k})(A, W)\, R_k
\sum_l \bar\kappa_l(k)\,\big(\lambda_{0,l}(k) - \bar\lambda_l(k)\big)\Big],$$

the hazard analogue of the shipped iterated-mean remainder. With correct hazards
$P_0 D_w(\lambda_0) = 0$ for every function $w(k, a, W)$, because each cause's martingale
increment has conditional mean zero; so the trimmed fit is consistent when every hazard model is,
for each horizon's equation and for the joint one-step equations, single cause and competing
risks. Otherwise the term does not vanish on the trimmed share: double robustness is lost there.
With a correct parametric hazard model the extra term is $O_P(n^{-1/2})$ and omitted from the
plug-in curve. The hazard claim rests on that martingale argument, which holds for any
bounded weight function $w(k, a, W)$; the implied mechanism $\tilde c$ is not itself a
conditional distribution (for a static regimen $\tilde c(1) = \max(g c_1, 1/Q)$), so it is not
a $g^*$ in the sense of Petersen et al. (2012), Section 3.3, who are cited only for the
point-treatment statement that a double-robust estimator stays consistent with consistent $Q_n$
and $g_n$ converging to a positive $g^*$. The hazard remainder above is the package's step, a
direct extension of the shipped derivation, and the docs label it so.

**Linear-remainder check.** Not of that form: no regression is fitted on an estimated index. The
remainder is first order in the hazard error, which is why no interval ships, the same verdict as
the iterated-mean trim.

**Inference.** `"trimmed_ratio_plugin"` when any regimen's observed trimmed share is positive
(`_trimmed_status`, `estimator.py:4824-4846`, which reads `mechanism.ratio_trims` and is reached
from the hazard block, `estimator.py:8065-8099, 8340`). The status reads observed entries, not the
capped-factor function at counterfactual arms. When no observed entry is above $Q$,
$\tilde w(A_i, W_i) = w(A_i, W_i)$ for every unit, so $\lambda^*$ solves the efficient score
equation $P_n D_w(\lambda^*) = 0$; a cap at an arm no unit observed changes only the submodel's
direction there, and the usual TMLE argument and its interval hold. Such a fit differs from the
untrimmed fit but keeps `influence_curve`. It needs ties at the top of the entries, so it occurs
only on discrete laws. Gruber et al. (2022, Introduction and Discussion; Table 2) support the
point-only status: a fixed-quantile truncation leaves an asymptotic bias that swamps the variance
as $n$ grows unless the outcome model is correct. The one-step walk's
$\Sigma = \mathrm{diag}(P_n D_m^2)$ reads the trimmed $D$, since that is the score it solves.

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/longitudinal/hazard.py:326-340, 4507-4508, 4446` | delete `HAZARD_RATIO_TRIM_ROADMAP`, `HAZARD_RATIO_TRIM_REFUSAL` and the R-d1 raise; drop `ratio_trim` and R-d1 from `refuse_hazard_settings` and its docstring, and its argument at `estimator.py:5817-5825` |
| `src/cleverly/longitudinal/ratio_trim.py` | new `trimmed_level_weights(data, plans, levels_or_slots, mechanism, g_bounds)`: the per-node factors $e_{r,s}$ at each level or slot from the unbounded mechanism (the per-node arrays `_cumulative_with_unbounded` multiplies, `sequential.py:518-536`), the per-node policy densities of a slot recomputed as in 2.2, the capped product, the future mass, and the composition with the bounds through one helper factored out of `Mechanism._trimmed_cumulative`, so the two paths cannot drift. It takes the owner regimen's `has_policy`, returns 0 where the mass is 0, and returns the shipped expression on untouched cells. Output: `(n, T, n_levels)` or `(n, T, U)` per regimen, the touched mask, and the implied cumulative at the observed arm or slot |
| `src/cleverly/longitudinal/hazard.py:1686-1789` (`hazard_inputs`, `_path_inputs`), `HazardInputs`, `path_weight` (`:763-771`) | an optional per-regimen weight array that replaces `q * inverse` in the clever covariate, `path_weight`, score, influence, direction and walk terms where it is set; `None` keeps the shipped arithmetic byte for byte |
| `src/cleverly/longitudinal/hazard.py:4245-4300` (`_cell_fits`) | on a trimmed fit, `hazard_clever` from the trimmed weight (so `max_weight` and `effective_n` describe it), and `cumulative_unbounded` and `cumulative` per regimen from the helper's implied cumulative at the observed arm or slot and its bound, as the `RegimenFit.ratio_trim` contract requires (`sequential.py:942-944`); untrimmed, the shared observed pair as now |
| `src/cleverly/longitudinal/estimator.py:4084-4300` (`_run_hazard`) | when `mechanism.ratio_trims` is non-empty, build the trimmed weights for the shared walk, `target_regimens`, the path engine and `target_hazard_msm`, and the per-regimen observed cumulatives (`:4232-4237`); the MTP branch's weights need no change |
| `src/cleverly/longitudinal/estimator.py` (hazard block after `_run_hazard` and the backward pass) | attach the trim to every hazard `RegimenFit` of every engine with `replace(fit, ratio_trim=mechanism.ratio_trims.get(fit.regimen.label))`, not `_with_node_ratio` (`:4601-4606`), which would overwrite the `node_ratio` that MTP-walk and backward-pass fits already carry (`hazard.py:4300`; `hazard_backward.py:1630, 1661`). Attach at `_run_hazard`'s returns and at the backward pass's return, so every caller (`_refit_bound`, the cross-fitted block, the replay) gets it; `trim_threshold` and `trimmed_share` (`sequential.py:943-955`) then read the trim |
| `src/cleverly/longitudinal/estimator.py:7960-7966` | already attaches the trims in the hazard block; keep, and check that the cross-fitted hazard block and the replay path attach the same pooled trims |
| `src/cleverly/validation/longitudinal.py:760-766, 858` | a hazard branch of `_share_trimmed`: on a fit with `hazard` set and no step, the share of the node's at-risk rows whose observed entry `trim.trimmed[:, t-1]` moved, so the `share_trimmed` column is filled on a hazard fit |
| `src/cleverly/longitudinal/estimator.py:7000` (the `resolve_separable` call site) | the separable refusal of section 1 |
| `src/cleverly/longitudinal/estimator.py:12143-12205` (truncation replay) | the replay re-enters `_run_hazard` with the draw's mechanism, so it rebuilds the trimmed weights with no extra code; the replay at the fitted bounds must reproduce the fit (the shipped check). H25 and H31 refusals stay |
| `src/cleverly/_inference_status.py:727-743`, `ratio_trim.py:33-35` | the `trimmed_ratio_plugin` reason names the outcome model as "the outcome regressions or, on a hazard fit, the hazard models", in place of "outcome-regression error" |
| `src/cleverly/_support_rows.py` | the `G65` rows of section 1, learner pinned to the study's node-wise logistic hazard learner; every other hazard composition with `ratio_trim=` reads experimental |
| docstrings | `LTMLE`/`Targeting` `ratio_trim` parameter text (`methods.py:775`), `hazard.py` module docstring (one paragraph on the trimmed weight with the future mass), `ratio_trim.py` module docstring |

## 4. Tests (fast tier)

Exact-law and hand-construction witnesses, in `tests/unit/test_longitudinal_ratio_trim.py`
(hand construction, records) and a new `tests/unit/test_option_ratio_trim_hazard_witness.py`
(quadrature limits of the study law):

1. **Threshold and records.** On the same panel and mechanism, the hazard fit's `trim_threshold`,
   `trimmed_share` and trimmed cells equal the iterated-mean fit's exactly (same `trim_ratios`),
   on every engine's `RegimenFit` (shared walk, path engine, MTP walk, backward pass, `msm=`). On a
   trimmed hazard fit, `cumulative_unbounded` is the implied cumulative at the observed arm,
   `hazard_clever` is the trimmed weight, and the support frame's `share_trimmed` column is filled
   per node (the hazard twin of `test_the_support_frame_reports_the_trimmed_share_per_node`).
   An MTP-walk and a backward-pass fit keep their `node_ratio` after the trim is attached.
2. **Observed-arm identity.** For a static and a policy regimen, $\tilde w_{r,k}(A)$ of units at
   risk equals $\pi_{\mathrm{cum}}/$`cumulative_with_unbounded(data, plan, g_bounds)[1]` of the
   trimmed iterated-mean fit at $10^{-15}$, for bound pairs `(1e-8, 1)`, `(0.01, 1)` and
   `(0.01, 0.9)`, on the baseline design. On the path engine, the trimmed `path_weight()` (the
   prefix-class sum) equals the same iterated-mean weight at $10^{-15}$; a single slot's weight
   does not (check 3b).
3. **Hand construction**, baseline design: a three-node binary-arm law with declared mechanisms,
   a static regimen and a policy regimen at node 1, bound pairs `(1e-8, 1)` and `(0.01, 0.9)`.
   Every factor, the implied cumulative, the capped weight at a non-follower's counterfactual arm,
   the lower-only bound on a touched cell of the policy regimen, the zero weight at an arm with
   $q_r = 0$, and every clever covariate. Nonzero witnesses: at least one non-follower's
   counterfactual factor exceeds $Q$, and the policy regimen has a touched cell whose implied
   cumulative lies above 0.9.
   **3b, path engine**: two treatment nodes, a static node 1 and a stochastic policy at node 2,
   a binding trim at node 1. Every slot weight by hand, including the future mass
   $q_{r,2}(u_2)$ on a touched node-1 cell, and the recomputed per-node densities' product
   against `PathSlots.q` at $10^{-15}$. The trimmed `path_weight()` equals the iterated-mean
   weight of the same plan at $10^{-15}$, while at node 1 the observed slot's own weight is that
   weight times $q_{r,2}(A_2)$. The identity rests on one owner's paths splitting only at policy
   or tilt nodes, with the same code for every unit (`hazard.py:2372-2373`), so a unit's slots
   with the observed prefix form one subtree whose future policy products sum to one.
4. **No-op.** A quantile at which no factor at any arm or slot exceeds $Q$ returns the untrimmed
   fit's estimates and influence curves bit for bit, on both algorithms and on the path engine
   with a stochastic policy at node 2. A second test caps only a counterfactual factor (no observed
   entry above $Q$, a discrete-$W$ law with tied top entries): the status is `influence_curve`,
   the trimmed share is 0, and $|P_n D_w(\lambda^*)|$ is within the walk's tolerance.
5. **Limit.** Quadrature form of the study law (section 5): with correct hazards the trimmed fit
   returns the truth at $10^{-8}$; with the W-blind hazard learner the trimmed limit equals the
   remainder of 2.3 at $10^{-8}$ and the declared value of section 5; untrimmed, the W-blind
   limit returns the truth (double robustness). Both algorithms, both gated regimens, single cause
   and two causes.
6. **Mutation controls**, each must fail check 3, 3b or 5: trim the cumulative product instead of
   the factors; cap only at the observed arm (counterfactual weight untrimmed); threshold from
   followers only or without zeros; drop the censoring factor from $e_{r,1}$; split $e_{r,1}$ into
   separate treatment and censoring caps; trim not carried from node 1 to later nodes; the full
   bound pair on a touched cell of a policy regimen; the policy flag read from the level or slot
   plan; future mass dropped from the slot weight (fails 3b).
7. **Engines.** One fit each through the path engine (stochastic policy at node 2), the MTP walk,
   the backward pass and `msm=` that moves the estimate under a binding trim, with a mutation that
   drops the trim from that engine's weight failing it; status `"trimmed_ratio_plugin"` on each.
8. **Refusals.** The separable refusal text and code. R-d1's pin,
   `test_r_d1_a_ratio_trim_on_a_hazard_fit_is_refused` (`tests/unit/test_hazard_refusals.py:196-221`),
   is rewritten as the positive check that a binding `ratio_trim=0.5` on
   `make_point_survival(n=300, seed=3)` moves the hazard curve and stamps the trimmed status, on
   both algorithms. `SurvivalCTMLE` and `SurvivalDRTMLE` refusals unchanged.
9. **Operations** of section 6: one test per row.

## 5. Studies

One new registered study, **`option-ratio-trim-hazard`**, own files (no edit to the registered
`option-ratio-trim`), point-only like its sibling, read against the exact truth (no comparator:
no package trims hazard weights, section 0).

- **Law LH.** $W \sim U(0,1)$; $A \sim \mathrm{Bern}(\mathrm{expit}(-3 + 4W))$ (weak support at
  low $W$); three nodes; retention $c_k = \mathrm{expit}(2.5 + 0.5 W)$; one cause with
  $\lambda(k \mid a, W) = \mathrm{expit}(\alpha_k + \beta W + \gamma a)$, $\alpha_k = -2.5$,
  $\beta = -2$, $\gamma = 0.5$. A node-wise logistic hazard learner in $(W, A)$ contains the
  truth; the W-blind learner drops $W$. The treatment and retention learners are the sibling's
  `Logistic` in $W$ (exact Newton maximum likelihood, `tests/studies/_option_trim_law.py`), which
  contain the law's mechanisms; the design test and `G65`'s learner key pin all three. These values are pinned in the design test before the
  pilot with their computed limits. The review's quadrature (400 Gauss-Legendre nodes,
  per-horizon, always-treat, influence-curve SD at n = 2,000) gives $Q = 2.13$, a W-blind trimmed
  limit of $-0.0428$ ($-5.5$ SD) at $q = 0.95$ and $-0.0148$ ($-0.96$ SD) at $q = 0.99$, and
  an untrimmed W-blind limit within $10^{-13}$ of the truth. The design test recomputes them with
  the package's quadrature (check 5) for both algorithms and both gated regimens, and every gated
  control must reach 1.5 SD.
- **Regimens.** Always-treat (gated), the known policy $q(1 \mid W) = 0.7$ at the treatment node
  (gated), never-treat (reported). At the default `g_bounds` (0.01, 1.0) the upper bound of one
  never binds on its touched cells ($Q_{0.95} > 1 > 0.7$), so this cell is evidence for the policy
  point, not for the lower-only bound branch; that branch's evidence is check 3 with the bound
  pair (0.01, 0.9) and its mutation. Estimand $F(3)$,
  truth by quadrature. All three are targeted in one fit, so the policy adds no fit.
- **Cells** (n = 2,000, $q = 0.95$ gated, $q = 0.99$ reported), four fit settings: per-horizon in
  sample, per-horizon cross-fitted, one-step in sample, one-step cross-fitted (5 folds).
  - `trim_point`: correct learner trimmed at 0.95, every setting, always-treat and policy: 8 gated
    bias positives.
  - `trim_necessity`: W-blind learner trimmed at 0.95, every setting, always-treat: 4 gated
    controls (bias beyond the margin); W-blind untrimmed, in sample, both algorithms, always-treat
    and policy: 4 gated bias positives (double robustness).
  - `trim_reported`: the 0.99 fits (correct and W-blind, in sample), the untrimmed correct fits
    (in sample), never-treat everywhere, the policy's W-blind trimmed limits, and the observed
    trimmed share per node and cell.
- **Trimmed share.** On a held design the pooled `n x T` matrix holds $T - 1$ censoring-only
  entries per unit (about $1/c = 1.06$ here), so at fixed $q$ the share of node-1 entries the trim
  moves grows with $T$: at T = 3, $q = 0.95$ moves half of the treated node-1 entries. That is the
  `lmtp` rule, not reopened; the study reports the share per node and cell, and section 7 states
  it in the docs.
- **Primary.** Per-horizon in sample, correct learner, trimmed at 0.95, always-treat. Point-only:
  it passes on the bias leg alone; its plug-in coverage and SE ratio are published, not gated.
- **Replicates.** $R$ = the smallest multiple of 200, at least 1,000 (the primaries floor of
  `guide/studies.md` "Sizing"), at which (i) `repeated_sizing.property_bias_replicates` with the
  200-replicate pilot biases and `family_pass = 0.95` is met for the 12 gated bias positives,
  (ii) every gated positive passes with probability at least 0.90 at its pilot bias, and (iii)
  every gated control's `bias_discriminated_probability` at its exact limit exceeds 0.9999. The
  design test computes all three, and the family probability, the product over the 12 positives,
  is stated in the declaration. At design, from the review's measurement (margin 0.25 SD, 99%
  level, `bias_equivalent_probability`): at a true bias of 0.05 SD, $R = 1{,}000$ gives 0.9999 per
  cell and 0.9989 for the family of 12; at 0.08 SD, 0.9974 and 0.970. A control at 1.5 SD has
  power 1.0 at $R = 400$. So the planning value is $R = 1{,}000$, set by the primaries floor, with a
  designed chance of a red gated row near 0.001 at 0.05 SD and under 0.05 at 0.08 SD; the pilot
  rule may only raise it.
- **Red-cell reading**, declared in the study's `regenerate.py` before any run. A red gated cell
  is diagnosed with three checks, and the outcome decides what follows:
  - D1, exact limit: check 5's quadrature at the red cell's algorithm, regimen and quantile with
    the correct hazard model (a positive) or the W-blind model (a control) reproduces the declared
    limit at $10^{-8}$, and checks 3, 3b, 4 and 7 are green at the run's commit. A failure is a
    defect.
  - D2, scaling: 2,400 fresh-seed draws of the red cell at $4n = 8{,}000$. A cell is red at
    $R = 1{,}000$ once $|\hat b| > 0.17$ SD; at 2,400 draws a pure $1/n$ bias of 0.17 SD gives the
    finite-sample reading with probability 0.94 (0.79 at 1,600, 0.19 at 400), and a nonzero limit
    is misread as finite-sample with probability below $10^{-27}$ (review 2, finding 2,
    `x80_d2.py`). Cost for one red cell: about 2 to 5 CPU-h for an in-sample
    setting and 8 to 18 CPU-h for a cross-fitted one, from the per-fit budget below. A
    finite-sample bias of order $1/n$ halves in SD units at $4n$; a nonzero limit doubles. Both
    readings are by magnitude in the direction of the run's sign: with $s = \mathrm{sign}(\hat b)$,
    finite-sample reading when the 99% interval of $s$ times the standardized bias at $4n$ lies
    below $|\hat b|$ and contains $|\hat b|/2$; defect suspect when that interval lies above
    $|\hat b|$. Anything else is inconclusive and
    is read as a defect suspect.
  - D3, paired: on 400 fresh draws at $n$, the other algorithm and the untrimmed correct fit.
    If the untrimmed correct fit is also off, the fault is outside the trim (engine or study code);
    if only one algorithm is off and its paired difference from the other excludes zero at 99%,
    that algorithm's trimmed walk is inspected first. D3 locates; it does not decide.

  A defect is fixed in this row with a witness that fails before the fix, and the affected cell is
  rerun under a fresh declaration that records the change; it never ends as an owner row. A
  finite-sample reading (D1 green, D2 shrinking) keeps the cell red, sends it to `reporting` with
  an owner row in the roadmap's Red-cell owners table, and removes its composition from `G65`
  (it reads experimental). A red control with D1 green is a defect suspect: the fit did not reach
  its limit. A defect suspect (D2 not shrinking, or inconclusive) for which D1 is green and the
  inspection D3 directs finds no defect ends this way: the composition leaves `G65` and reads
  experimental, and the row returns to plan review with the D1 to D3 readings, because an
  unexplained bias with a green exact limit means the plan's account of the estimator is
  incomplete; it never ends as an owner row (`guide/studies.md`, "Red cells").
- **Budget.** Pilot-measured; estimate 5 to 12 CPU-h on 4 cloud cores (16 hazard fits per
  replicate at n = 2,000, T = 3, four of them cross-fitted over five folds, at $R = 1{,}000$).
  Placement per `guide/studies.md` ("Where a study runs"), likely cloud.
- **Not studied, experimental.** Rule regimens, competing risks, `node_bounds=`, pooled hazards,
  the path engine, the MTP walk, the backward pass and `msm=` with a trim: exact-law and engine
  witnesses only (checks 3b, 5, 7). The support rows say so.

Design review (Opus medium) before the pilot, per the project instructions.

## 6. Plots and assessment

The option adds no result class, target family, estimand or engine; it adds support-key value
`ratio_trim=True` on hazard rows. Per operation on a trimmed hazard fit:

| operation | verdict | test |
| --- | --- | --- |
| survival curve plots, forest, estimate tables (`cleverly.plotting`) | supported, point only | a new hazard-trim fixture in `tests/unit/test_plotting_result_matrix.py`, which has no iterated-mean trim fixture to follow; the fixture itself asserts the point-only draw and the interval refusal |
| plots that need an interval or band | refuse by the status's shipped reason (`"trimmed_ratio_plugin"` raises `CapabilityError`, `docs/technical-reference/inference.md:318`) | same fixture |
| `longitudinal_truncation_curve()` | supported where the hazard replay is (static and rule regimens on a baseline design): it sweeps `g_bounds` at the fitted trim. The `ratio_trim` sweep never applies on the hazard path, because `hazard_replay` refuses a hazard MTP (H25) before the `_ratio_trim_curve` branch (`estimator.py:12769-12779`). H25 and H31 refusals unchanged | the curve of a trimmed hazard fit reproduces the fit at the fitted bounds and keeps the trim at every point |
| `n_bootstrap=` (full-refit bootstrap) | computed, a diagnostic: each resample repeats the trim, and the status's `bootstrap_note` says no result validates its coverage | a trimmed hazard fit with `n_bootstrap=20` carries bootstrap summaries, every resample's trim is set, and the status stays trimmed |
| `simultaneous=True` | no band: bands are built only over estimates that supply inference (`estimator.py:2246-2249, 8488-8499`), and trimmed estimates supply none | `bootstrap_band` and `simultaneous` are `None` on a trimmed hazard fit with `n_bootstrap > 0` |
| `covariance()`, `influence_curves` | diagnostics: the plug-in covariance of the trimmed curves (`estimator.py:2436-2470`), and the curves $D_{\tilde w}$ | the covariance equals the plug-in covariance of the curves; the curves equal the hand construction of check 3 |
| support diagnostics (`share_trimmed` column) | supported, filled per node by the hazard branch of section 3 | check 1 |
| `repeats > 1` | each draw carries the trim, as `test_each_draw_carries_the_x33_option` pins for the iterated-mean fit | a hazard case of that test |
| refutations and sensitivity operations that refit | unchanged: they refit with the fit's own settings, the trim included | the capability sweep's new kind |
| `SurvivalCTMLE`, `SurvivalDRTMLE`, separable | refused as in section 1 | check 8 |

`tests/unit/_capability_sweep_support.py` has no trim kind and no R-d1 row today (its only
`ratio_trim` mention is a comment at `:3561`). Add a new hazard-with-trim kind to `KINDS`
(`:3199`), whose rows snapshot the verdicts above.

## 7. Docs

- `docs/technical-reference/longitudinal-tmle.md` "Ratio trimming" (2195-2290): a hazard
  subsection with the rule of 2.2 (future mass on a slot, owner regimen's policy flag), the
  remainder of 2.3 labelled as the package's step, resting on the martingale argument for any
  bounded weight, with Petersen et al. (2012, Section 3.3) cited only for the point-treatment
  consistency statement, the status reading observed entries, the share growing
  with $T$ at fixed $q$, Gruber et al. (2022) on the bias a fixed-quantile truncation leaves, and
  the evidence; the quantile rule attributed to `lmtp` software, not to Díaz et al. (2023); delete
  the R-d1 sentence (2230-2232). The options row at 2191 drops nothing but now covers hazard fits.
- `docs/user-guide/longitudinal-estimators.md:336-337`: "a fit with `survival_model="hazard"`
  refuse[s] the option" becomes false; the separable refusal replaces it.
- `docs/architecture-invariants.md:747-752`: the composition invariant gains its second reader,
  the hazard level and slot helper, which shares the composition with `_trimmed_cumulative`.
- `docs/technical-reference/scope-and-refusals.md:213, 237`: delete R-d1; add the separable
  refusal row.
- `docs/technical-reference/inference.md:318`: the status applies to hazard fits too.
- `docs/technical-reference/evidence.md:460`: the new study and witnesses.
- `docs/technical-reference/method-evidence/validation-grid.md:178`: the new study's row, with its
  zero-row "none claimed" equivalence artifact, as the sibling has.
- new `docs/technical-reference/method-evidence/option-ratio-trim-hazard.md`.
- `docs/references.md`: Petersen et al. (2012) and Gruber et al. (2022) entries at the versions
  read, if absent; Cai and van der Laan (2020) is already the *Biometrics* entry (`:1747`).
- `docs/roadmap.md`: X80 leaves the open table (98) and its section (1524-1529), joins the
  delivered page.
- Code text in section 3: `refuse_hazard_settings` docstring, the status reason, the docstrings.
- `python -m tests.docs_impact --worktree` decides the rest.

## 8. Order of work

1. Plan review of rev 2 (repeat review, narrow) and remediation.
2. Implementation on cleverly-tmle `claude/project-thread-0era73`, witnesses first.
3. Implementation review and remediation.
4. Study declaration, design review, pilot, declared run, registration.
5. Docs review, PR, merge.

No dependency on X81 or X75. Fix-18 touches the classifier ratio route, not the hazard path.

## 9. Open questions, closed

1. **Does a source define a hazard-weight trim?** Closed: no. `rows/X80/sources.md` finds no
   quantile trim of the hazard weight, per node or cumulative, and no remainder or inference
   argument for one (section 0). The `lmtp` per-node rule stays the one meaning of `ratio_trim=`
   across `survival_model`, and the remainder of 2.3 stays the package's step.
2. **Clever-covariate form or observed-arm loss weight?** The clever-covariate form of 2.2. Both
   forms solve the same observed-arm equation $P_n D_{\tilde w} = 0$, so they share the limit
   remainder of 2.3 and differ only along the path. On a baseline design the counterfactual-arm
   value is the function observed units with that arm read, so the clever-covariate form adds no
   value beyond capping the factor function. The loss-weight form needs a regimen-specific loss
   weight ($e_{r,1}$ holds $q_r$ and $Q$ is per regimen), so it cannot share one fluctuation across
   regimens that move the same level hazards; it would need one walk per regimen, as the MTP branch
   has, which changes the shipped joint estimator. And it changes the estimator even at a
   non-binding quantile, while the clever-covariate form returns the untrimmed fit bit for bit when
   no factor at any arm exceeds $Q$ (check 4).
3. **Separable regimens.** Refused, as in section 1: no single ratio matrix sets a threshold, and
   no remainder argument covers a trimmed separable fit.
4. **Support scope.** Point-only `G65` rows for the compositions section 5 gates: single cause,
   baseline design, static and known-policy regimens, both algorithms, in sample and cross-fitted,
   the correct node-wise logistic hazard learner. Every other hazard composition experimental.
