# X80 plan: ratio trimming on the hazard path

Rev 6, 2026-11-29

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
- the hazard working model `msm=` (`target_hazard_msm`, one-step only), which keeps one joint
  walk over its coefficients (section 2.3).

A fit whose trim moves a positive observed per-node ratio takes `"trimmed_ratio_plugin"` and
reports the point estimate with the plug-in diagnostic, exactly as on the iterated-mean path. F30
still owns any interval.

**Supported rows.** `G65` (the next free `G` id at `197a7f5`) covers the point estimate on the
single-cause baseline-treatment design, static regimens and known stochastic policies at the
treatment node, both algorithms, in sample and cross-fitted over five folds, with the study's
correct node-wise logistic hazard learner. These are the compositions section 5 gates. Scope of
the evidence: trim binding at node 1; later-node cap rests on the hand witness (on law LH a later
factor never reaches the threshold, so the study cannot see a later-node cap, and check 3 with its
`node_one_only` mutation control, for both algorithms, is that evidence). Every other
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

**One walk per regimen under the trim.** When the trim moves a weight, every regimen is
targeted by its own walk on its own copy of the initial hazards, on both algorithms
(per-horizon and one-step) and on both engines that otherwise share one walk across regimens
(the shared walk of the baseline design and the path engine). On the path engine a regimen's
walk reads its own slots (`PathSlots.owner`) and their initial hazards. This is the pattern the
shipped MTP branch of `_run_hazard` already follows, where each policy has its own walk and the
others share one. The reason is section 2.3: with a binding trim the remainder does not vanish,
so a regimen's limit under one shared set of hazards depends on which other scores those hazards
solve, and the trimmed static and policy targets are nearly collinear, which stalls the
first-order one-step walk (implementation review, majors 1 and 2). With one walk per regimen a
regimen's estimate is that regimen's fit alone, independent of the co-targeted set, as the
iterated-mean trim's recursions are per regimen. A contrast between regimens is the difference
of the per-regimen plug-ins, and its influence curve the difference of their trimmed curves; its
status stays `trimmed_ratio_plugin`. Each regimen's curve is still monotone: one set of hazards
per regimen. An untrimmed fit, and a trimmed fit whose trim moves no weight at any arm or slot,
keep the shipped shared walk bit for bit: the separate walks run only where `trimmed_weights` is
not `None`. A working model (`msm=`) targets its coefficients jointly, so it keeps one joint walk
(section 2.3).

### 2.3 Remainder and the limit

For any hazards $\lambda$ with the true mechanism,
$\psi(\lambda) - \psi_0 = -P_0 D_{w_0}(\lambda)$ exactly (the hazard term of the EIF is unbiased
for the plug-in error when $g$ and $G$ are true; this is the double-robust identity the shipped
untrimmed fit rests on). The trimmed fit solves $P_n D_{\tilde w}(\lambda^*) = 0$ at the observed
arm, each regimen on its own hazards (2.2). In the limit $\bar\lambda$ of regimen $r$'s walk,

$$\psi(\bar\lambda) - \psi_0 = P_0\big[D_{\tilde w}(\bar\lambda) - D_{w_0}(\bar\lambda)\big]
= \sum_{k \le t} P_0\Big[(\tilde w_{r,k} - w_{r,k})(A, W)\, R_k
\sum_l \bar\kappa_l(k)\,\big(\lambda_{0,l}(k) - \bar\lambda_l(k)\big)\Big],$$

the hazard analogue of the shipped iterated-mean remainder. With correct hazards
$P_0 D_w(\lambda_0) = 0$ for every function $w(k, a, W)$, because each cause's martingale
increment has conditional mean zero; so the trimmed fit is consistent when every hazard model is,
for each horizon's equation and for a regimen's one-step equations, single cause and competing
risks. Otherwise the term does not vanish on the trimmed share: double robustness is lost there,
and $\bar\lambda$, hence the limit, depends on every score the same hazards solve. That is why
each regimen has its own walk under the trim (2.2): its limit is then a property of the regimen
alone. On law LH with the W-blind hazards, one shared walk moved the policy's one-step limit from
$-0.03297$ alone to $-0.02999$ beside always-treat (about 0.38 SD at n = 2,000), and the
three-regimen one-step walk crawled for 20,000 steps without converging, on the law and on a
sample of 2,000 with the correct hazards.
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

**`msm=`.** The working-model walk targets the coefficient scores jointly, summed over the
regimens, and those scores have no single-regimen form, so it keeps one joint walk on one set
of hazards. Its limit therefore depends on the regimen set, which is the working model's
estimand anyway. Checked at implementation: a trimmed one-step `msm=` fit (a three-term model in
the regimen's treatment probability and the horizon, always-treat, the policy and never-treat)
converges without a `ConvergenceWarning` on the quadrature law with the W-blind hazards and on a
sample of 2,000 with the correct hazards, and on the hand law. So `msm=` beside `ratio_trim=` is
not refused; it reads experimental. Had it stalled, the plan was an `INVALID_DECLARATION`
refusal naming that reason.

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/longitudinal/hazard.py:326-340, 4507-4508, 4446` | delete `HAZARD_RATIO_TRIM_ROADMAP`, `HAZARD_RATIO_TRIM_REFUSAL` and the R-d1 raise; drop `ratio_trim` and R-d1 from `refuse_hazard_settings` and its docstring, and its argument at `estimator.py:5817-5825` |
| `src/cleverly/longitudinal/ratio_trim.py` | new `trimmed_level_weights(data, plans, levels_or_slots, mechanism, g_bounds)`: the per-node factors $e_{r,s}$ at each level or slot from the unbounded mechanism (the per-node arrays `_cumulative_with_unbounded` multiplies, `sequential.py:518-536`), the per-node policy densities of a slot recomputed as in 2.2, the capped product, the future mass, and the composition with the bounds through one helper factored out of `Mechanism._trimmed_cumulative`, so the two paths cannot drift. It takes the owner regimen's `has_policy`, returns 0 where the mass is 0, and returns the shipped expression on untouched cells. Output: `(n, T, n_levels)` or `(n, T, U)` per regimen, the touched mask, and the implied cumulative at the observed arm or slot |
| `src/cleverly/longitudinal/hazard.py:1686-1789` (`hazard_inputs`, `_path_inputs`), `HazardInputs`, `path_weight` (`:763-771`) | an optional per-regimen weight array that replaces `q * inverse` in the clever covariate, `path_weight`, score, influence, direction and walk terms where it is set; `None` keeps the shipped arithmetic byte for byte |
| `src/cleverly/longitudinal/hazard.py:4245-4300` (`_cell_fits`) | on a trimmed fit, `hazard_clever` from the trimmed weight (so `max_weight` and `effective_n` describe it), and `cumulative_unbounded` and `cumulative` per regimen from the helper's implied cumulative at the observed arm or slot and its bound, as the `RegimenFit.ratio_trim` contract requires (`sequential.py:942-944`); untrimmed, the shared observed pair as now |
| `src/cleverly/longitudinal/estimator.py:4084-4300` (`_run_hazard`) | when `mechanism.ratio_trims` is non-empty, build the trimmed weights for the shared walk, `target_regimens`, the path engine and `target_hazard_msm`, and the per-regimen observed cumulatives (`:4232-4237`); the MTP branch's weights need no change. With more than one regimen, no `msm=`, no separable or MTP regimen, and a trim that moves a weight of some regimen (`trimmed_weights` of that regimen alone is not `None`), recurse once per regimen on its own slots and its own copy of the initial hazards (on the path engine the regimen's slots by `PathSlots.owner`), as the MTP branch recurses for its shared regimens (2.2); otherwise the shipped shared walk. `msm=` keeps its joint walk |
| `src/cleverly/longitudinal/hazard.py` (`path_peak`, `path_slots`, `_enumerate_paths`), `_memory_guard.py` (`FitCounts`, `fit_counts`, `draw_bytes`), the H17 call sites in `estimator.py` | H17 and the memory guard count the trim: `path_peak(..., trimmed=True)` adds `PATH_TRIM_BYTES` = 33 bytes per $nTU$ (the trimmed weight, implied cumulative and bound, the moved mask, the regimen's summed weight in the score) and `PATH_TRIM_STATE_BYTES` = 8 bytes per $nTUJ$ (the regimen's own copy of its initial hazards). Counted from the array sizes; the per-regimen walks hold one regimen's planes, at most $U$ slots, and the joint $(R, n, T, U)$ arrays are never built on a binding multi-regimen fit |
| `src/cleverly/longitudinal/estimator.py` (hazard block after `_run_hazard` and the backward pass) | attach the trim to every hazard `RegimenFit` of every engine with `replace(fit, ratio_trim=mechanism.ratio_trims.get(fit.regimen.label))`, not `_with_node_ratio` (`:4601-4606`), which would overwrite the `node_ratio` that MTP-walk and backward-pass fits already carry (`hazard.py:4300`; `hazard_backward.py:1630, 1661`). Attach at `_run_hazard`'s returns and at the backward pass's return, so every caller (`_refit_bound`, the cross-fitted block, the replay) gets it; `trim_threshold` and `trimmed_share` (`sequential.py:943-955`) then read the trim |
| `src/cleverly/longitudinal/estimator.py:7960-7966` | already attaches the trims in the hazard block; keep, and check that the cross-fitted hazard block and the replay path attach the same pooled trims |
| `src/cleverly/validation/longitudinal.py:760-766, 858` | a hazard branch of `_share_trimmed`: on a fit with `hazard` set and no step, the share of the node's at-risk rows whose observed entry `trim.trimmed[:, t-1]` moved, so the `share_trimmed` column is filled on a hazard fit |
| `src/cleverly/longitudinal/estimator.py:7000` (the `resolve_separable` call site) | the separable refusal of section 1 |
| `src/cleverly/longitudinal/estimator.py:12143-12205` (truncation replay) | the replay re-enters `_run_hazard` with the draw's mechanism, so it rebuilds the trimmed weights with no extra code; the replay at the fitted bounds must reproduce the fit (the shipped check). H25 and H31 refusals stay |
| `src/cleverly/_inference_status.py:727-743`, `ratio_trim.py:33-35` | the `trimmed_ratio_plugin` reason names the outcome model as "the outcome regressions or, on a hazard fit, the hazard models", in place of "outcome-regression error" |
| `src/cleverly/_support_rows.py` | the `G65` rows of section 1, learner pinned to the study's node-wise logistic hazard learner, and the row text states the evidence scope: trim binding at node 1; later-node cap rests on the hand witness (check 3 and its `node_one_only` mutation control, both algorithms); every other hazard composition with `ratio_trim=` reads experimental |
| docstrings | `LTMLE`/`Targeting` `ratio_trim` parameter text (`methods.py:775`), `hazard.py` module docstring (one paragraph on the trimmed weight with the future mass), `ratio_trim.py` module docstring |

## 4. Tests (fast tier)

Exact-law and hand-construction witnesses, in `tests/unit/test_longitudinal_ratio_trim.py`
(hand construction, records) and a new `tests/unit/test_option_ratio_trim_hazard_witness.py`
(quadrature limits of the study law):

1. **Threshold and records.** On the same panel and mechanism, the hazard fit's `trim_threshold`,
   `trimmed_share` and trimmed cells equal the iterated-mean fit's exactly (same `trim_ratios`),
   on every engine's `RegimenFit` (shared walk, path engine, MTP walk, backward pass, `msm=`). On a
   trimmed hazard fit, `cumulative_unbounded` is the implied cumulative at the observed arm
   (on the path engine both cumulatives equal the iterated-mean twin's on the at-risk followers,
   with a mutation that drops the moved cells failing it),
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
   fit's estimates and influence curves bit for bit, on both algorithms, on the path engine with
   a stochastic policy at node 2 on both algorithms, and through the MTP walk, the backward pass
   and `msm=`. A second test caps only a counterfactual factor (no observed
   entry above $Q$, a discrete-$W$ law with tied top entries): the status is `influence_curve`,
   the trimmed share is 0, and $|P_n D_w(\lambda^*)|$ is within the walk's tolerance.
5. **Limit.** Quadrature form of the study law (section 5): with correct hazards the trimmed fit
   returns the truth at $10^{-8}$; with the W-blind hazard learner the trimmed limit equals the
   remainder of 2.3 at $10^{-8}$ and the declared value of section 5; untrimmed, the W-blind
   limit returns the truth (double robustness). Both algorithms, both gated regimens, single cause
   and two causes. Fitted together, always-treat, the policy and never-treat each reach the
   declared limit of section 5 and their limit alone at $10^{-8}$, with the remainder of 2.3 at
   $10^{-8}$; never-treat's limits are declared too. Every trimmed setting reads one quadrature
   frame, cut at every regimen's threshold, so a regimen alone and together read the same rows.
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
10. **One walk per regimen.** On the shared walk and the path engine, both algorithms, each
    regimen of a joint trimmed fit equals that regimen fitted alone, bit for bit, and a contrast
    is the difference of the two regimens' fits. A mutation that restores the shared walk under
    the trim fails it. The joint always + policy + never one-step trimmed fit converges with no
    `ConvergenceWarning` on the quadrature law (both hazard learners) and at n = 2,000 with the
    correct hazards and the default tolerance; so does a trimmed `msm=` fit. H17 refuses a
    trimmed path fit under a limit between the untrimmed and the trimmed prediction.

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
  truth by quadrature. All three are targeted in one fit, so the policy adds no fit. Inside that
  fit each regimen is targeted by its own walk (2.2), so its estimate is its fit alone and the
  declared limits are per regimen: D1 reads the limit of each regimen alone, which equals its
  limit in the joint fit at $10^{-8}$ (check 5). Never-treat's limits are declared as well.
  The declared limits are computed on the quadrature frame of the witness, cut at every
  regimen's threshold. A one-step limit is fixed to the walk's step discretization
  (`STEP_SIZE = 1e-2`), about $10^{-7}$: a smaller step moves it by up to $8.4 \times 10^{-8}$
  and another frame cut moved it by $5.1 \times 10^{-8}$, while the tolerance and the quadrature
  move it by under $10^{-9}$ (impl review 2, minor 1). So a one-step value is compared with its
  declared limit at $2 \times 10^{-7}$ (`DECLARED_TOLERANCE`), and a per-horizon value at
  $10^{-8}$.
- **Cells** (n = 2,000, $q = 0.95$ gated, $q = 0.99$ reported), four fit settings: per-horizon in
  sample, per-horizon cross-fitted, one-step in sample, one-step cross-fitted (5 folds). 57
  property cells in all (16 gated, 32 reported estimate cells, 9 share cells).
  - `hazard_trim_point`: correct learner trimmed at 0.95, every setting, always-treat and policy:
    8 gated bias positives.
  - `hazard_trim_necessity`: W-blind learner trimmed at 0.95, every setting, always-treat: 4 gated
    controls (bias beyond the margin, and equivalent to the exact limit: the control-limit check
    below, part of the verdict); W-blind untrimmed, in
    sample, both algorithms, always-treat and policy: 4 gated bias positives (double robustness).
  - `hazard_trim_reported`: the 0.99 fits (correct and W-blind, in sample), the untrimmed correct
    fits (in sample), never-treat everywhere, the policy's W-blind trimmed limits (32 estimate
    cells), and the observed trimmed share of each regimen's node-1 factors in the per-horizon
    correct fits at 0.95 (in sample and cross-fitted) and 0.99 (9 cells).
- **Trimmed share.** On a held design the pooled `n x T` matrix holds $T - 1$ censoring-only
  entries per unit (about $1/c = 1.06$ here), so at fixed $q$ the share of node-1 entries the trim
  moves grows with $T$: at T = 3, $q = 0.95$ moves half of the treated node-1 entries. That is the
  `lmtp` rule, not reopened; the study reports the node-1 share per regimen and fit, and section 7
  states it in the docs. **On law LH the study's trim binds at node 1 only.** A later factor is
  $1/c \le 1.0821$, below the smallest threshold ($Q_{0.95} = 1.488$, the policy's), so its
  population share is zero (the design test asserts it), a fitted $\hat c$ would have to fall below
  0.67 to move one, and the design review's 100-draw probe never saw one. The node-2 and node-3
  share cells would measure nothing, so they are not cells. The later-node cap is covered by the
  fast-tier held-law hand check, `tests/unit/test_longitudinal_ratio_trim_hazard.py::
  TestTheHandConstruction::test_the_held_weights_equal_the_hand_construction` (check 3, held law
  at `QUANTILE = 0.45`, whose threshold lies below one and caps every later factor), and by its
  `node_one_only` mutation control, which caps node 1 alone and fails the check for both
  algorithms (`TestMutationControls::test_capping_node_1_alone_fails_for_both_algorithms`,
  parametrized over `iterative` and `one_step`; 361 of 2,400 weights off in the review's probe). The study's consistency claim holds for any weight function (the martingale
  argument of 2.3), so the law need not change. The `G65` support row (section 3) states the same
  scope (sections 1 and 3): the study evidences the trimmed hazard point estimate with the trim
  binding at node 1, and the later-node cap rests on the hand witness.
- **Primary.** Per-horizon in sample, correct learner, trimmed at 0.95, always-treat. Point-only:
  it passes on the bias leg alone, and its truth row gates beside the 16 gated property cells
  (17 gated rows; the red-cell reading below names it). Its plug-in coverage and SE ratio are
  published, not gated: the plug-in SE of a trimmed fit is its trimmed influence curve's, and the
  design review's probe measured a ratio of 0.38 to the sampling SD, so the published SE ratio
  reads about 0.4 and the plug-in coverage about 0.55. The method-evidence page (section 7)
  states that beside the values so that they do not read as an interval failure.
- **Replicates.** $R$ = the smallest multiple of 200, at least 1,000 (the primaries floor of
  `guide/studies.md` "Sizing"), at which, with the 1,000-draw pilot, (i)
  `repeated_sizing.property_bias_replicates` with `family_pass = 0.95` is met for the 17 gated
  equivalence checks: the 12 property positives and the primary truth row at their pilot biases
  (the primary reads its twin cell's), and the 4 control-limit checks at the controls' pilot
  offsets from their exact limits, as a sizing group of their own (an offset from a W-blind limit
  is not a positive's finite-sample bias about zero, so the pooled reading gives it its own mean);
  (ii) each of the 17 passes with probability at least 0.90 at its pilot value; (iii) every gated
  control's `bias_discriminated_probability` at its exact limit exceeds 0.9999; and (iv) the 4
  control-limit checks pass together with probability at least 0.95 at their pilot offsets. The
  design test computes all four. At the planning value of 0.05 SD for every bias and offset the
  rule gives **$R = 1{,}200$**: the point group's 9 checks (8 positives and the primary) need
  1,200, while the 12 property positives alone, the rule of rev 5, kept 1,000 (the design test
  shows both). So the planning value is $R = 1{,}200$ for every property cell and the primary
  phase, set by the rule, not the floor; the pilot rule may only raise it. At $R = 1{,}200$ (margin
  0.25 SD, 99% level, `bias_equivalent_probability`), at a true bias of 0.05 SD, each check passes
  with 0.99999 and the 13 positives with 0.9999; at 0.08 SD, 0.99954 and 0.9940. A control at 1.5
  SD has power 1.0 at $R = 400$. The control-limit check passes a control on its limit with
  probability $1 - 1.2 \times 10^{-9}$ and keeps 0.90 up to an offset of 0.139 SD, as a positive
  does. The design test's family chance of at least one red gated row, over the 17 equivalence
  checks (each control as far off its limit as a positive is off zero) and the 4
  discriminations, taken as independent (an upper bound, since they share draws), is
  **$1.1 \times 10^{-4}$ at 0.05 SD and 0.0078 at 0.08 SD** (0.0015 and 0.043 at $R = 1{,}000$,
  design review 2's figures). The pre-read: each positive's pilot bias and each control's pilot
  offset must lie within 0.12 SD, and the declared $R$ must be the rule's at the pilot values,
  raised if the rule asks. The controls' joint floor is rule (iv), not 0.90 each. Below the
  ceiling the rule only raises $R$, and raising $R$ loosens every equivalence check. The rule is
  met by $R = 4{,}600$ when every bias and offset is 0.12 SD; a spread between cells inside the
  ceiling can need more, or leave no count up to 50,000 (the pooled reading shares one
  heterogeneity bound, and under correlation one a spread between cells is not pilot noise;
  design review 3 S1), and the cap applies: **$R_{\max} = 4{,}600$**, declared as `R_MAX` in
  `regenerate.py`. A bias or offset above the ceiling, a rule count above $R_{\max}$, or no
  count, is a finding before the run: it takes the end of a red gated row (D1 to D3, and the row
  returns to plan review) without a run, and neither $R$ nor a tolerance moves to pass it. The
  design test asserts the cap in its pre-read and pins witnesses on synthetic pilot tables that
  are never committed: alternating ±0.05 SD needs 18,400 and ±0.06 SD has no count.
- **Red-cell reading**, declared in the study's `regenerate.py` before any run. It gates 17 rows:
  the 8 `hazard_trim_point` positives, the 4 `hazard_trim_necessity` controls, the 4
  `hazard_trim_necessity` positives and the primary truth row
  (`cleverly/LH/risk_regimen[always @ t=3]`, own seed stream, bias leg alone). A red gated row is
  diagnosed with three checks, and the outcome decides what follows:
  - Control-limit check (part of each control's verdict): a control passes only if it is
    discriminated and the 99% interval of its errors about its exact limit (the truth plus
    `exact_bias`) lies inside the positives' margin, 0.25 of its own SD: the positives'
    equivalence instrument about the limit instead of zero (`CONTROL_TARGETS`,
    `property_verdicts.alternative_target_verdicts`, published as the `alternative_bias_*`
    columns). Equivalently, from the committed columns, `bias_ci_lower - exact_bias >=
    -bias_margin` and `bias_ci_upper - exact_bias <= bias_margin`. The margin rule alone
    (`bias_discriminated`) passes a control on any large bias of either sign, so a broken trim
    giving $+0.04$ in place of $-0.0428$ would pass all four controls. `summarize_properties` ANDs
    the check into each control's `passed`, and the module's `PROPERTY_RULES` declares it as the
    clause `limit equivalent` beside the bias role rule, so a control off its limit is red in
    `properties.csv`, in the grid the fast suite recomputes, and in `gating_findings`; the design
    test shows this on a fake table. The equivalence carries the sign (every limit is at least
    1.5 SD from zero), and the design test also reads the sign from the committed table. It
    catches a wrong sign (6.1 SD off: pass probability 0), a 0.5 SD wrong magnitude
    ($< 10^{-28}$) and 0.3 SD ($8 \times 10^{-6}$); a 0.2 SD offset (about 0.0027) passes with
    0.20 and is not a "fails for the wrong reason" case, and D1 pins the limit itself. The probe
    has $-0.04303$ against $-0.04284$, an offset of 0.014 SD.
  - D1, exact limit: check 5's quadrature at the red row's algorithm, regimen and quantile with
    the correct hazard model (a positive or the primary, limit zero) or the W-blind model (a
    control) reproduces the declared limit at $10^{-8}$ per horizon and $2 \times 10^{-7}$ in one
    step (`DECLARED_TOLERANCE`), and checks 3, 3b, 4 and 7 are green at the run's commit. A
    failure is a defect. A limit is fixed by the package's walk, not by the trimmed score
    equations alone: with W-blind hazards they have a set of solutions, and an independent
    full-step walk lands within $1.1 \times 10^{-8}$ at 0.95 and up to $9.1 \times 10^{-6}$ away
    at 0.99 (design review N3), so D1 compares the walk with itself.
  - D2, scaling: 2,400 fresh-seed draws of the red row's fit at $4n = 8{,}000$. A positive is red
    at $R = 1{,}200$ once $|\hat b| > 0.1756$ SD. For a red control, $\hat b$ is its offset from
    its limit, $(\text{bias} - \texttt{exact\_bias})/\mathrm{SD}$, read at the run and at $4n$
    alike, with the same smallest red value 0.1756. A finite-sample bias of order $1/n$ halves in SD
    units at $4n$; a nonzero limit doubles; a chance red (true bias near zero) reads near zero.
    All readings are by magnitude in the direction of the run's sign: with
    $s = \mathrm{sign}(\hat b)$ and the 99% interval of $s$ times the standardized bias at $4n$,
    D2 reads *shrinking* when the interval lies below $|\hat b|$ and contains $|\hat b|/2$; *no
    bias at 4n* when it contains zero and lies below $|\hat b|/2$; *not shrinking* when it lies
    above $|\hat b|$; *inconclusive* otherwise. At 2,400 draws and the smallest red value 0.1756,
    a pure $1/n$ bias reads shrinking with probability 0.95 (0.82 at 1,600, 0.20 at 400) and no
    bias at 4n with 0.005; a chance red reads no bias at 4n with 0.95 and shrinking with 0.04; and
    a nonzero limit reads shrinking with probability $2.5 \times 10^{-29}$ (review 2, finding 2,
    `x80_d2.py`; design review item 4; recomputed at $R = 1{,}200$). The 2,400 draws were sized at
    $R = 1{,}000$ (0.935 there), and $R$ may only rise, which raises D2's power. The design test
    recomputes each. D2 is a diagnosis: no
    reading of it moves a row from red. Cost for one red row: about 2 to 5 CPU-h for an in-sample
    setting and 8 to 18 CPU-h for a cross-fitted one, from the per-fit budget below.
  - D3, paired: on 400 fresh draws at $n$, the other algorithm and the untrimmed correct fit.
    If the untrimmed correct fit is also off, the fault is outside the trim (engine or study code);
    if only one algorithm is off and its paired difference from the other excludes zero at 99%,
    that algorithm's trimmed walk is inspected first. D3 locates; it does not decide.

  Every gated row is a bias row, so no red row of this study is a finite-sample red:
  `guide/studies.md` ("Red cells") keeps that reading for calibration rows, and `gating_findings`
  (`tests/studies/mtp_study_tools.py`) reports a red property row here as a defect suspect
  whatever its owner. The primary truth row could pass the gate's finite-sample branch only with
  a plug-in SE ratio near one, which a trimmed fit does not have (about 0.38), and the reading does
  not use that branch. The design test asserts that no owner row names this study. A defect (D1
  fails, or the inspection D3 directs finds one) is fixed in this row with a witness that fails
  before the fix, and the affected row is rerun under a fresh declaration that records the change;
  it never ends as an owner row. Every other red gated row, a control included, whatever D2
  reads, is a defect suspect and ends this way: the composition leaves `G65` and reads
  experimental, and the row returns to plan review with the D1 to D3 readings, because an
  unexplained bias with a green exact limit means the plan's account of the estimator is
  incomplete. A red control with D1 green means the fit did not reach its limit. D2's outcome
  goes to plan review as the diagnosis: *no bias at 4n* points at a chance red, *shrinking* at a
  finite-sample bias, *not shrinking* at a limit the plan does not account for. A rerun follows
  "Red cells": at most the affected row, and only when the diagnosis points at a code defect, so
  no D2 reading alone buys one. It never ends as an owner row.
- **Budget.** Pilot-measured; the declaration's 2-replicate smoke measured 6.8 CPU-s for the 16
  fits of one replicate, about 2.4 CPU-h in all at $R = 1{,}200$ (16 hazard fits per replicate at
  n = 2,000, T = 3, four of them cross-fitted over five folds).
  The per-regimen walks run inside one fit, so the fit count is unchanged and the learners are
  fitted once; a trimmed fit runs three walks instead of one, each of a few dozen one-step steps
  at n = 2,000 (64 to 81 in the implementation check, under 1 s for the whole fit), so the
  estimate stands.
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
| plots that need an interval or band | `cleverly.plotting.influence()` raises `ValueError` from the generic withheld-status guard (`supplies_inference`, `plotting/_diagnostics.py`, the documented `Raises ValueError` of `influence`), whose text is the status's plain reason, the same path every withheld status takes, an iterated-mean trimmed fit included; a multiplier band raises `ValueError` ("this fit holds no multiplier band") | same fixture, which pins the reason's text |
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
  consistency statement, one walk per regimen under a binding trim (2.2) and `msm=`'s joint walk,
  the status reading observed entries, the share growing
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
4. Study declaration, design review, pilot, declared run, registration. Registration runs the
   binding search for the subject and commits its `tests/canonical/clause-bindings.csv` rows with
   the registration: a witness or a stated reason for every clause the study uses, including
   `hazard_trim_necessity`/`limit equivalent` and the bias role rule's `bias equivalent` and
   `bias discriminated`. The rows cannot land earlier: the binding test requires a registered
   subject with committed property replicates, and the witness is found on the run's rows
   (design review 3 N1).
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
   weight ($e_{r,1}$ holds $q_r$ and $Q$ is per regimen). One walk per regimen is now used under a
   binding trim for another reason (2.2), so that is no longer a difference; but the loss-weight
   form changes the estimator even at a non-binding quantile, while the clever-covariate form
   returns the untrimmed fit bit for bit when no factor at any arm exceeds $Q$ (check 4).
3. **Separable regimens.** Refused, as in section 1: no single ratio matrix sets a threshold, and
   no remainder argument covers a trimmed separable fit.
4. **Support scope.** Point-only `G65` rows for the compositions section 5 gates: single cause,
   baseline design, static and known-policy regimens, both algorithms, in sample and cross-fitted,
   the correct node-wise logistic hazard learner. Every other hazard composition experimental.
