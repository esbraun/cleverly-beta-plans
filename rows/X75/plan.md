# X75 plan: data-tuned policies beyond the shipped tuned caps

Rev 1, 2026-11-29

Code is cited at cleverly-tmle main `197a7f5c` (merge of #887). Plans at `2db0627b`.

## 0. Sources read

| source | copy and locator read | what it gives this plan |
| --- | --- | --- |
| Hjort and Pollard (1993), "Asymptotics for minimisers of convex processes", Yale/Oslo technical report, posted as arXiv:1107.3806v1 (2011) | the arXiv PDF, read first-hand by this planner on 2026-11-29 (`pdftotext`), Sections 1, 2A, 3A, 3B, 3D. The paper has no journal version; cite the arXiv posting | Theorem 2.1 (p. 3): for `g(y, t)` convex in `t`, an expansion `g(y, θ0 + t) − g(y, θ0) = D(y)'t + R(y, t)` with `E R(Y, t) = ½ t'Jt + o(|t|²)`, `J` positive definite, `Var R(Y, t) = o(|t|²)` and `D` of finite covariance gives `√n(θ_n − θ0) = −J⁻¹ n^{-1/2} Σ D(Y_i) + o_p(1)`. Section 3A: for the median "we only need a distribution function with a positive derivative at µ". Section 3B: the same for the `p`-quantile, `D(y) = 1{y ≤ µ_p} − p`, `J = f(µ_p)`. Section 3D: least absolute deviation regression "outside model conditions", the pseudo-true value |
| Hubbard, Kherad-Pajouh and van der Laan (2016), *IJB* 12(1):3-19, DOI 10.1515/ijb-2015-0013 | the publisher HTML (degruyterbrill.com), Section 2, the opening of Section 2.1 and Theorem 1, read on 2026-11-29 through a fetch (text after Section 2.1's opening came back truncated and was not used). Formulas came through flattened | Section 2: the split `B_n` is independent of the data; the sample-split parameter is `Ψ_n(P0) = E_{B_n} Ψ_{B_n, P_{n,B_n}^0}(P0)`; "The choice of target parameter mapping and corresponding estimator can be informed by the data P_{n,Bn}^0 and split Bn" "but not by the estimation-sample". Section 2.1: the choices "could be arbitrarily dependent on the data P_{n,Bn}^0". Theorem 1: each split-specific estimator asymptotically linear given its parameter-generating sample, with remainder `o_P(n^{-1/2})` (the extracted "o_P(1/n)" is garbled, as the X40 reader also found), and `P0(IC_{v,n} − IC_v)² → 0` for a limit `IC_v` that may depend on the split; variance `(1/V) Σ_v σ_v²`, estimated by `(1/V) Σ_v P_n IC_{v,n}²` |
| Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542):846-857 | not re-read. Cited through the X40 plan's first-hand read (`git show 669391b9e6:X40-plan.md`, section 0) and `docs/technical-reference/longitudinal-tmle.md:753-873` | Theorem 1 (identification), Equation (3) (the ratio of a piecewise map), Theorem 2 (d does not depend on P) |
| Angrist, Chernozhukov and Fernández-Val (2006) | not re-read; the shipped `LinearQuantileRegression` curve rests on the X40 relayed read (`tuning.py:35-44`) | the pseudo-true quantile regression and Powell's Jacobian under misspecification, for a conditional law with a bounded continuous density |
| code at `197a7f5c` | `estimators/_tuned_policies.py` (whole), `interventions/tuning.py` 1-80, 279-690, 804-861, `interventions/policy.py` 215-238, 700-760, 995-1045, `longitudinal/regimen.py` 1393-1600, 1640-1680, `longitudinal/estimator.py` 535-640, 7040-7095, 9500-9580, `longitudinal/sequential.py` 2830-2900, 3140-3175, 4050-4175, 4470-4491, 4844-4880, 5915-6035, `data/causal_data.py` 2340-2372, `estimators/tmle.py` 7870-7925 | sections 1 to 3 |
| docs at `197a7f5c` | `technical-reference/scope-and-refusals.md:892-930`, `point-treatment-tmle.md:107-288, 512-615, 2755-2950`, `longitudinal-tmle.md:753-880`, `method-evidence/mtp-tuning.md`, `user-guide/policies.md:110-126`, `references.md:1350-1360, 2114-2118` | sections 6 and 7 |

Probes run on `197a7f5c` (scripts in the session scratch, results quoted where used):

```text
probe.py (point TMLE, make_shift_dose n=400, density route, in sample)
declared cap + strata=["S"]          OK   (experimental)
declared cap + delta=                 OK   (experimental)
declared cap + treatment_delta=       DataError "When the missingness of A may depend on A, the law of A given W is not identified ..."
declared cap + intermediate=          OK   (two ey_policy rows, one per level of Z; experimental)
tuned cap + strata / delta / intermediate   CapabilityError ... X75
tuned cap + treatment_delta=          the same DataError, raised before the X75 check
probe2.py (point TMLE, law_q_point n=1500, 3 folds, fold_average DoseQuantile(0.5))
default 0.721699; stopping="sample_size" 0.721695; step_bound=0.5 0.718106; iterate="best" 0.721699  (all accepted)
```

## 1. Scope

X75 ships seven parts. Every part keeps the shipped tuners (`DoseQuantile`, `SupportBoundary`
with any learner on the fold-average target, `LinearQuantileRegression` on the population target)
and the shipped targets, except part (e), which adds a fitted policy.

| part | request | ships | estimators |
| --- | --- | --- | --- |
| (a) | a tuned cap at a node or dose with declared atoms | both targets, under the regularity condition of 2.1; a refusal of the one detectable degenerate case | point `TMLE`, `LTMLE`, `SDR` |
| (b) | a tuned cap with baseline strata | each stratum's cap is that stratum's tuner; both targets; stratum rows and the marginal row | point `TMLE` |
| (c) | a tuned cap with a missing outcome (`delta=`) | both targets | point `TMLE` |
| (d) | a tuned cap with an intermediate (`intermediate=`) | both targets, one row per declared level | point `TMLE` |
| (e) | a policy fitted to the analysis sample other than a tuned cap | a new `FittedPolicy` with `target="fold_average"` | point `TMLE`, `LTMLE`, `SDR` |
| (f) | a fold-average target with `stopping=`, `step_bound=` or `iterate="best"` | the declared rule in each fold's own fluctuation | `LTMLE` (the point fit already accepts them, 2.6) |
| (g) | `LTMLE` and `SDR` with a tuned cap and `repeats` above 1 | the population target; the fold-average target refuses as at the point | `LTMLE`, `SDR` |

Part (g) is not in the roadmap's table, but its refusal names X75 (`longitudinal/estimator.py:7062-7071`,
`scope-and-refusals.md:910`), so this row owns it.

### 1.1 What stays refused, with the text

| id | request | type and code | text |
| --- | --- | --- | --- |
| R75-1 | `FittedPolicy(..., target="population")` | `CapabilityError`, `inference_gap`, no roadmap (as R-e2) | "policy {name!r} is fitted by a callable, which declares no pathwise derivative of its fitting rule. The population target needs that derivative in the influence curve, and only the declared tuners have one here (a dose quantile, or LinearQuantileRegression with its estimating equation). Declare target='fold_average', which estimates the average over folds of the means under each fold's fitted policy, or tune the cap with DoseQuantile or LinearQuantileRegression" |
| R75-2 | `ModifiedPolicy(..., policy_kind="estimated")` | `CapabilityError`, `api_redirection` (was `implementation_gap`, X75) | "policy {name!r} is declared as estimated from the sample. A policy fitted to the whole analysis sample makes the estimand data-dependent, and Díaz et al. (2023) Theorem 2 assumes d does not depend on P. Pass the fitting step itself as FittedPolicy(name, fit=..., target='fold_average'), so that each fold's policy is fitted on that fold's training rows" |
| R75-3 | a `LinearQuantileRegression` population target at a dose with atoms whose fitted boundary passes through an atom on more at-risk rows than it has coefficients | `DataError` | "the linear quantile regression of policy {name!r} passes through the atom {a:g} on {k} at-risk rows, more than its {p} coefficients. The boundary then sits on the atom for a set of histories of positive probability, where the quantile is not differentiable in the coefficients. Tune with DoseQuantile, declare target='fold_average', or add a continuous feature to the boundary" |
| R75-4 | `repeats` above 1 on a longitudinal fold-average target | `CapabilityError`, `different_estimand` | the point text (`_tuned_policies.py:226-233`) with "regimen" for "policy": "Each split defines its own fold-average parameter, so a median over splits estimates none of them. Set repeats=1." |
| kept | a missing treatment with a continuous or vector dose | `DataError`, `invalid_declaration` (`data/causal_data.py:2358-2366`) | unchanged. The dose law is not identified when the recording may depend on the dose, so no tuned or declared policy on a continuous dose is identified. The X75 clause `data.has_missing_treatment` at `_tuned_policies.py:187` is unreachable for a continuous dose and is removed; the roadmap's part (c) narrows to the missing outcome |
| kept | a tuner that reads the outcome (R-e3, X11), `cv_evaluation=True`, `targeting_scheme="fold"`, the bootstrap on the fold-average target, a fold-average target with one fold (R-e4) | unchanged | unchanged. R-e3 keeps its scope for tuners; part (e) covers a fitted policy that reads the outcome on the fold-average target (open question 2) |

Out of scope: the hazard path (H16, X80's area), `msm=` beside a fold-average target (unchanged
refusal, `different_estimand`), learned rules (X11).

## 2. Theory

Notation as in `interventions/tuning.py:1-63`. A capped map at node `t` with boundary `c_t(h)` and
last moved dose `e_t(h)` (`c − δ` for `Shift`, `c / f` for `Scale`); `Φ(θ)` the mean under the map
at tuner value `θ`; `Ψ = Φ(θ(P))` the population target; `D_Ψ = D_Φ(θ0) + Σ_t ∂_tΦ(θ0)' IF_t`
(chain rule). The fold-average target is Hubbard et al.'s `(1/V) Σ_v Φ(P0, θ_{n,v})`, estimated by
a TMLE per fold on the fold's held-out rows (shipped, `sequential.py:5972-6035`,
`_tuned_policies.py:373-494`).

### 2.1 Part (a): a dose law with atoms

At the tuned node the at-risk dose law is `F = F_c + Σ_k p_k 1{· ≥ a_k}`, with declared atoms
`a_k` of mass `p_k > 0` and an absolutely continuous part of density `f_c`. The quantile
`θ(P) = inf{x : F(x) ≥ q}`.

**The tuner's influence function.** Along a submodel `dP_ε = (1 + ε s) dP0` with bounded score
`s`, every `P_ε` is absolutely continuous with respect to `P0`, so the atoms stay at `a_k` and only
their masses and `f_c` move. Three cases:

| case | condition at `P0` | `θ` along the submodel | influence function |
| --- | --- | --- | --- |
| A1, continuity point | `F0(θ0) = q`, `θ0` no atom, `f_c(θ0) > 0` | `F_ε(θ_ε) = q`; implicit differentiation | `−(1{A ≤ θ0} − q) 1{r} / (π f_c(θ0))`, the shipped form with `f` replaced by the continuous part's density |
| A2, inside a jump | `F0(a_k−) < q < F0(a_k)` | `θ_ε = a_k` for all small `ε` | `0`. The cap is the atom; `θ_n = a_k` with probability tending to one |
| A3, at a jump's edge | `q ∈ {F0(a_k−), F0(a_k)}` | one-sided derivatives differ | none: not pathwise differentiable |

Hjort and Pollard (1993), Sections 3A and 3B, give A1's linear representation of the sample
quantile under the one condition that `F` has a positive derivative at `θ0`; atoms away from `θ0`
do not enter `E g_q(Y, θ0 + t) − E g_q(Y, θ0) = ½ f_c(θ0) t² + o(t²)`. A2 is the derivation above.
A3 is the non-regular case and is a condition of the contract (no `q` at a jump's edge); it is a
property of `P0` that no pre-fit check can see, so the fit reports a diagnostic (2.1, last
paragraph) instead of refusing.

**The derivative of the mean in the cap.** By the Leibniz rule, `∂Φ/∂θ_t` is the sum of two
terms, each inside `E[W_{1:t-1} · ∂c_t/∂θ_t]`:

1. the continuous term `E[W_{1:t-1} g_{c,t}(e_t | H_t) |e_t'| {m_t(c_t, H_t) − m_t(e_t, H_t)} ∂c_t/∂θ_t]`,
   the shipped term with the conditional density of the continuous part only (an atom has no
   density, and its rows do not enter the kernel average);
2. the atom term. Atom `a_k` is moved exactly when its image under the uncapped map stays below the
   cap, `c_t(H_t) ≥ b_k` with `b_k = a_k + δ` (`Shift`) or `b_k = a_k f` (`Scale`). Moving the cap
   across `b_k` switches the atom's mass between held and moved, so
   `∂/∂θ E[W p_k(H) {m_t(d(a_k)) − m_t(a_k)} 1{c_t(H) ≥ b_k}] = E[W_{1:t-1} p_k(H_t) {m_t(d(a_k), H_t) − m_t(a_k, H_t)} δ_0(c_t(H_t) − b_k) ∂c_t/∂θ_t]`,
   a surface integral over `{c_t(H) = b_k}`. With `p_k(H) = P(A_t = a_k | H_t)` it is
   `E[W_{1:t-1} 1{A_t = a_k} {m_t(d(a_k)) − m_t(a_k)} f_{c(H)}(b_k | ·) ∂c_t/∂θ_t]`, estimated by a
   normal kernel in `c_t(H_t) − b_k` over the rows at the atom, at Silverman's bandwidth of the
   at-risk `c_t(H_t) − b_k` (the rule `cap_derivative` already uses, `tuning.py:632-686`).

For `DoseQuantile` the boundary is a constant, so the atom term is a point mass at `θ = b_k`: `Φ`
is differentiable at `θ0` only if `θ0 ≠ b_k` for every atom (condition A4), and then the atom term
is zero at the truth. Under A4 the kernel estimate of term 2 is `O_P` of the kernel's tail at
`θ0 − b_k`, which vanishes; the implementation still computes it (it is the same code path as the
boundary case, and it is the nonzero witness's subject at a law where `θ0` is near `b_k`, 4.1). For
a `LinearQuantileRegression` boundary `c(H) = β'H̃` with a continuous feature, `c(H)` has a density
near `b_k` and term 2 is nonzero at the truth. This is the "derivative term of the tuned cap at an
atom" the roadmap names. In case A2 the tuner's influence function is zero, so neither term enters
the curve.

**The quantile regression at a dose with atoms.** `β(P) = argmin_β E[ρ_q(A − β'H̃) | r]`. Hjort
and Pollard Theorem 2.1 applies with `g = ρ_q(A − β'H̃)`, convex in `β`, once
`E ρ_q(A − (β0 + t)'H̃) − E ρ_q(A − β0'H̃) = ½ t'Jt + o(|t|²)` with `J` positive definite. With
atoms, `∂/∂β E[H̃ 1{A ≤ β'H̃}] = E[H̃H̃' f_c(β'H̃ | H)] + Σ_k E[H̃H̃' p_k(H) | β'H̃ = a_k] f_{β'H̃}(a_k)`,
which exists when the index `β0'H̃` has a bounded continuous density near each `a_k`, and is
positive definite under the shipped rank condition. `D = −H̃(q − 1{A ≤ β0'H̃})` is defined almost
surely when `P(β0'H̃ = a_k) = 0`. So the shipped influence function `J⁻¹ H̃ (q − 1{A ≤ β'H̃}) 1{r}/π`
holds with this `J`, and Powell's box estimator `(2nh)⁻¹ Σ 1{|A − β_n'H̃| ≤ h} H̃H̃'` estimates it:
an atom row contributes when its index lies within `h` of the atom, which is the kernel form of the
second term. ACF (2006) Theorem 3 assumes a continuous conditional density and does not cover this
case; Hjort and Pollard's Theorem 2.1 does, because it needs only the averaged expansion
(Section 2A: "the differentiability assumption (2.2) is applied to the process obtained by
averaging out over the distribution F"). Powell's consistency with an atom contribution is the
package's own step (a standard kernel-average argument: the box average of a function with a
bounded continuous index density). It needs the exact-law check of 4.1, T75-a3.

When the features are all discrete, the index takes finitely many values and can sit on an atom
with positive probability: the per-cell case A2 or A3, where `J` loses rank or the coefficient is
locally constant. R75-3 refuses the detectable form of this case (the LP solution interpolates
exactly `p` rows generically, so more than `p` at-risk rows with `A_i = β_n'H̃_i` at an atom is the
sample signature of an index atom).

**Diagnostics.** The fit reports on `diagnostics.tuning()` (new; the tuned-cap record of each
policy) the case it read (`"continuous"` or `"atom"` for a dose quantile), `F_n(a_k−)` and
`F_n(a_k)` for the atom nearest `θ_n`, the distance of `q` to each edge in units of
`√(q(1−q)/n_r)` (`n_r` the at-risk count), and `min_k |θ_n − b_k|` in units of the tuner's
standard error. A distance below 2 raises `TuningEdgeWarning` (new, a `UserWarning` subclass)
naming the condition A3 or A4. The warning changes no estimate and no label; the contract states
that the interval assumes A3 and A4 fail to hold.

**Mixed-law ratio.** Given `θ_n`, the map is a declared numeric cap at a node with atoms, whose
ratio X40 part (b) ships (`longitudinal-tmle.md:753-873`, the mixed-law contract). Nothing new.

**Fold-average target at atoms.** Each fold's map at `θ_{n,v}` is a numeric cap; Hubbard et al.'s
Theorem 1 needs each fold's TMLE asymptotically linear given the training rows (shipped at a node
with atoms) and `P0(IC_{v,n} − IC_v)² → 0`. Under A1 or A2 the fold tuner converges, so the fold
curve converges to the curve at `θ0`. Under A3 the fold cap alternates between the atom and the
continuous side across draws; the fold-average parameter is still well defined and each fold's
estimator still targets its own map, but condition (ii) needs a split-indexed limit. The contract
states it; the study's fold-average cell at an atom (S1 P4) is at an A2 law.

### 2.2 Part (b): baseline strata

A stratum parameter is the marginal parameter of the law given `S = s`
(`point-treatment-tmle.md:526-528`). Applied to a tuned cap, the tuner is the stratum's own:
`θ_s = θ(P(· | S = s))`, fitted on the stratum's rows, and `Ψ_s = Φ_s(θ_s)`. By the finite-partition
step and the chain rule,

`D_s = I(S = s) / P(S = s) · {D_{Φ,s}(θ_s) + ∂Φ_s/∂θ_s' IF_{θ,s}}`, with `IF_{θ,s}` the shipped
tuner influence function computed among the stratum's at-risk rows (share `π_s` and density
`f_s` within the stratum) and `∂Φ_s/∂θ_s` the shipped kernel average over the stratum's rows.

The stratum rows use the shipped score blocks `I(S = s) H_s / P_n(S = s)` in one pooled
fluctuation (`point-treatment-tmle.md:526-535`, group "shifts"). The marginal row is the
`P_n(S = s)`-weighted mixture `Σ_s P_n(S = s) ψ_s`, which estimates `Σ_s P(S = s) Φ_s(θ_s)`, the
mean under the policy whose cap is the stratum's own quantile. That is the population target of an
unstratified fit with the stratum-indexed boundary `SupportBoundary(LinearQuantileRegression(
stratum indicators), q)`, because a quantile regression on a saturated categorical design is the
cell quantiles. It is not the unstratified `DoseQuantile` fit's parameter, whose cap is the pooled
quantile. The marginal row is labelled `ey_policy[<name>, stratum caps]` so the two cannot be read
as one (open question 1). Its curve is `Σ_s P_n(S=s) D_s + Σ_s (I(S = s) − P_n(S = s)) ψ_s`, the
mixture curve `stratum_mixture` (`_strata.py:837`) already forms.

The fold-average target with strata: fold `v`'s stratum tuners are fitted on the fold's training
rows of each stratum, and each fold's fluctuation solves the stratum blocks on its held-out rows.
Hubbard et al.'s Theorem 1 per fold, with the finite-partition step inside each fold. The
fold-average stratum parameter is `(1/V) Σ_v Φ_s(θ_{s,n,v})`.

A stratum with no at-risk row in some fold's training rows raises the shipped
`refuse_empty_stratum_folds` (`_strata.py:710`) before any learner.

### 2.3 Part (c): a missing outcome

With `delta=`, every dose is observed, so the tuner reads every row and its influence function is
unchanged. `Φ(θ) = E[m(d_θ(A, W), W)]` with `m(a, w) = E[Y | Δ = 1, A = a, W = w]`, whose curve and
clever covariate the shipped point policy fit already composes with the response mechanism
(`point-treatment-tmle.md:2895-2899`; probe above). The derivative `∂Φ/∂θ` is the shipped kernel
average with `m` the respondent regression, which is the outcome regression the fit already
predicts at its probe doses. So `D_Ψ = D_Φ + ∂Φ/∂θ' IF_θ` with `D_Φ` the shipped missing-outcome
policy curve. Natural extension (chain rule).

The tuner's rows: all rows, not the respondents. A tuner fitted on respondents only estimates the
quantile of the respondent dose law, which differs from the dose law when response depends on the
dose. That is a defect the mutation control M75-c1 catches.

### 2.4 Part (d): an intermediate

With `intermediate=Z` the policy fit reports `ψ_z = E[Q(d(A, W), z, W)]` for each declared level
`z`, `Q = E[Y | A, Z, W]` (probe above). The tuner reads the dose law, which `Z` (after `A`) does not
change, so `IF_θ` is unchanged. `∂Φ_z/∂θ` is the shipped kernel average with `m(a, w) = Q(a, z, w)`,
so the fit predicts the outcome regression at `(c(W), z, W)` and `(e(W), z, W)` for each level.
`D_{Ψ,z} = D_{Φ,z} + ∂Φ_z/∂θ' IF_θ`: one tuning term per level, the same `IF_θ` in each. The
contrast rows of two levels carry the difference of the two terms.

### 2.5 Part (e): a fitted policy

`FittedPolicy(name, fit, target="fold_average")` takes `fit(frame) -> policy`, where `frame` holds
the training rows of the fold (point: covariates, treatment and outcome; longitudinal: the node's
policy frame of history and dose, and the outcome columns), and the returned policy is any shipped
known policy (`Shift`, `Scale`, `Piecewise`, `ModifiedPolicy(policy_kind="known")`, `JointPolicy`,
a `RiskRatioTilt` on a 0/1 treatment), or at a longitudinal node any plan node those classes form.
The fit calls `fit` once per outer fold on that fold's training rows, checks the returned policy
with the shipped declaration and support checks, and evaluates fold `v`'s held-out rows under fold
`v`'s policy, exactly as the shipped fold-average tuned plan does (`regimen.py:1530-1600`,
`_tuned_policies.py:736-862`).

Hubbard et al., Section 2 and 2.1: the parameter-generating step may depend arbitrarily on the
training rows, including their outcomes, and not on the held-out rows. Theorem 1 then gives the
fold-average variance `(1/V) Σ_v σ_v²` that `_finish_fold_average` (`sequential.py:4844-4880`) and
the point fold-average already report. Its conditions, stated in the contract: (i) each fold's
TMLE is asymptotically linear for its fixed policy given the training rows (the shipped policy
fit's conditions for that policy class, including the bounded ratio of Díaz et al. Theorem 3);
(ii) the fold curve converges in `L2(P0)` to a limit, which may depend on the split. Condition (ii)
asks the fitted policy to stabilise as `n` grows. A fitter that flips between two policies with
equal values from draw to draw breaks it; the contract says so, and no check can see it.

`fit` is called with the training rows only (a mutation control fails when it is given every row,
M75-e1). The returned policy must not close over the held-out rows: the package cannot inspect a
closure, so this is a declaration of `FittedPolicy`, as `policy_kind` is for `ModifiedPolicy`.

The population target of a fitted policy needs the pathwise derivative of `fit`, which a callable
does not declare; R75-1 refuses it.

### 2.6 Part (f): targeting options on the fold-average target

Fold `v`'s estimator is a TMLE on its held-out rows. A declared rule changes when that TMLE's
solver stops, and the shipped interval adds the remaining score to the half-width
(`point-treatment-tmle.md:727-814`, `TargetContext.rule_widened`). In each fold the remaining score
is `o_P(n_v^{-1/2})` under `sample_size` and `scaled_var`, so Theorem 1's remainder condition holds
per fold; the step bound and the best iterate change the walk, not the equation the final iterate
solves to within the rule. Each fold's own solve runs `_fluctuate_node` with the declared
`stopping`, `step_bound`, `step_search` and `iterate` and a `StopContext` whose units are the fold's
held-out rows (clusters among them) and whose span is the outcome range. The reported widening is
the fold-average of the folds' remaining scores, `V⁻¹ Σ_v |P_{n,v} S_v|` on the outcome scale.

The point fit already accepts these options on the fold-average target (probe). It solves all
fold columns in one multi-column fluctuation (`tmle.py:7880-7925`, `policy_rows`), whose declared
rule tests each column against the pooled-unit threshold `1/n`. That is a valid rule (each column's
remaining score is `o_P(n^{-1/2})`), so it is not a defect, but it differs from the longitudinal
per-fold threshold `1/n_v`. The two are reconciled on the per-fold form: the point solver's
threshold for a fold column uses the fold's unit count, so the two estimators of one target read
one rule. This moves point fold-average estimates only under a declared rule; no registered study
measures that composition (`mtp-tuning` runs the default rule), so nothing regenerates.

### 2.7 Part (g): repeated splits on the population target

Each split's population-target fit estimates the same `Ψ(P0)`. The tuner on every at-risk row
does not depend on the split; on the classifier route each fold's classifier stacks the map at
`θ^{(-k)}` (`sequential.py:2885-2900`), which depends on the split, but only through nuisances.
So the shipped repeat aggregate (median of estimates, the median rule for the variance of the
other estimators) applies unchanged: it is the aggregate of `repeats` estimators of one fixed
parameter. Each repeat refits the tuner on its own split's folds. The fold-average target keeps the
point's refusal (R75-4).

### 2.8 Remainder and the linear-remainder check

No part fits a reduced regression or mechanism on an estimated index. The tuner is fitted on the
dose law, and the kernel derivative terms enter the curve multiplied by `P_n IF_θ`, which is
`O_P(n^{-1/2})`, so only their consistency matters (the shipped condition, `tuning.py:55-60`: the
outcome regression consistent near the boundary; for the atom term also at `d(a_k)` and `a_k`). The
second-order remainder of each part is the shipped policy remainder plus the tuner's own
`o_P(n^{-1/2})` from Hjort and Pollard Theorem 2.1. **Verdict: not the linear-remainder form.** No
withholding status is needed.

## 3. Code

| file | change |
| --- | --- |
| `interventions/tuning.py` | `tuner_influence` (539-593): `atoms=` argument; for a dose quantile, case A2 when `θ_n` equals an atom (influence zero), else the kernel density over the non-atom at-risk rows; for a boundary, Powell's `J` unchanged (it already includes atom rows) plus the R75-3 count. `cap_derivative` (632-686): `atoms=` and `atom_slots=`, which drop atom rows from the continuous kernel and add term 2 of 2.1 with the probes at `d(a_k)` and `a_k`. `tuned_cap_at_atoms` (804-838) is deleted. New `TuningRecord` (the 2.1 diagnostics) and `TuningEdgeWarning` (exported from `cleverly.exceptions`). |
| `interventions/fitted.py` (new; joins the policies area of `tests/docs_map.py`) | `FittedPolicy(name, fit, target)`, frozen dataclass; `fit_policy(fitted, frame, rows) -> policy` with the declaration checks; R75-1 at construction for `target="population"`, and R-e1's pattern for `target=None` |
| `interventions/policy.py` | `_POLICY_DECLARATION.estimated` (215-238) becomes R75-2, `api_redirection`, no roadmap. `tuned_maps` and `declares_tuned` gain a sibling `declares_fitted`; a helper `declares_data_dependent = declares_tuned or declares_fitted` replaces `declares_tuned` at every caller that asks "does this fit have a map that depends on the sample" (`validation/refute.py:2375-2390, 5223-5280`, `sensitivity/omitted_variable.py:516-544`, `estimators/_tuned_policies.py:98`, `longitudinal/estimator.py:1998-2020, 6359, 7062`), so every operation that branches on a tuned map branches the same way on a fitted policy |
| `estimators/_tuned_policies.py` | `refuse_tuned_compositions` (130-233): drop the strata, missing-outcome and intermediate refusals and the atom refusal (215, 263-267); delete the unreachable `has_missing_treatment` clause. `resolve_point_policies` (736-862): stratum tuners per stratum (each stratum's `FittedTuner`, influence and kernel term over its rows), one tuning slot per intermediate level, fitted policies per fold, atoms passed to the tuner and the kernel. `PointTunedPolicies.finish` (442-493): stratum and level curve terms; the marginal mixture label |
| `estimators/tmle.py` | the policy target group's stratum blocks read the stratum tuned maps; the probe doses at each intermediate level (`probe_doses`, `_tuned_policies.py:425-433`, gains the level); the point fold column's declared-rule threshold uses the fold's unit count (2.6), near `TargetContext` construction 7880-7925 |
| `longitudinal/regimen.py` | `_tuner_source` atom refusals (1650-1654, 1674-1676) removed; atoms passed to `fit_tuner`, `tuner_influence` and `tuned_cap_parts`; `FittedPolicy` nodes resolve one plan per fold (`_resolve_tuned_plan` 1530-1600 grows a fitted branch; `fold_average=True` plans as now) |
| `longitudinal/sequential.py` | `_fold_fluctuations` (5972-6035) takes `stopping`, `stop`, `step_bound`, `step_search`, `iterate` and passes them to each fold's `_fluctuate_node` with a fold `StopContext` (`node_stop_context`, 4470-4490, gains `rows=`); the caller (5925-5937) passes them; the atom term in the node's derivative |
| `longitudinal/sdr.py` | `_fold_average_sdr` (921-) reads a fitted plan; the atom term in the SDR curve |
| `longitudinal/estimator.py` | the `repeats` refusal (7062-7071) narrows to fold-average plans and becomes R75-4; `_refuse_fold_average_compositions` (9527-9580) drops the options refusal (9559-9575) |
| `_support_rows.py` | new rows for the S1 and S2 cells (section 5) with the `tuned_cap` option axis and new option values `fitted_policy`, `tuned_atoms`; the point rows add `strata`, `missing` and `intermediate` values on their axes |

## 4. Tests

### 4.1 Exact-law witnesses (fast tier)

Each witness has a nonzero size check on its law (the term's SD at least 0.1 of `SD(D_Φ)`,
measured in the test as X40's T-e4 does, `test_point_tuned_caps.py:156`), and its mutation control
monkeypatches the one component and must move the checked quantity by more than `CAUGHT = 1e-4`.

| id | law and check | mutation control |
| --- | --- | --- |
| T75-a1 | point and two-node law Q with an atom of mass 0.25 at dose 0 at the tuned node (`tests/law_q_atoms.py`, new, quadrature for `f_c` and the atom masses, no `cleverly` import), `DoseQuantile(0.6)` with `θ0` in the continuous part (A1): pathwise derivative along three exponential tilts equals `E[D_Ψ s]` to 1e-6 | M75-a1: the density in `IF_θ` read over every at-risk row, atoms included |
| T75-a2 | the same law, `DoseQuantile(q)` with `q` inside the atom's jump (A2): `θ_n = 0` and the curve equals the declared-cap curve at cap 0 | M75-a2: the A1 form at `θ_n = 0` |
| T75-a3 | the same law, `LinearQuantileRegression(["W", "L2"])` boundary with `b_k` inside the index range: the identity of T75-a1, and Powell's `J` against the quadrature `J` of 2.1 at n = 200,000 to 2% | M75-a3: term 2 dropped; M75-a3b: the atom rows dropped from Powell's `J` |
| T75-a4 | `DoseQuantile` with `θ0 − b_k` equal to two bandwidths: the reported term 2 on a sample equals the longhand kernel sum, and `TuningEdgeWarning` is raised | the warning test fails if the distance is computed in dose units |
| T75-a5 | R75-3 on a law with a binary boundary feature whose cell quantile is the atom | none (a refusal test) |
| T75-b1 | point law Q with `S` in three strata and a stratum-dependent dose law (`tests/law_q_point.py` extended): each stratum row's curve is the pathwise derivative of `Φ_s(θ_s)`; the marginal mixture equals the unstratified fit's population target with `SupportBoundary(LinearQuantileRegression(stratum indicators))` to 1e-6 by quadrature (a nonzero cross-check: it differs from the pooled `DoseQuantile` target by more than 0.01 on this law) | M75-b1: the pooled tuner in every stratum; M75-b2: the stratum `IF_θ` with the pooled share `π` |
| T75-b2 | the fold-average target with strata: each fold's stratum maps read that fold's training rows of the stratum (as T-e2, `test_point_tuned_caps.py:339`) | M75-b3: a full-sample stratum tuner |
| T75-c1 | point law Q with response depending on `A` and `W`: the curve is the pathwise derivative; the tuner reads all rows | M75-c1: the tuner fitted on respondents only (moves the target by more than `CAUGHT` because response depends on `A`) |
| T75-d1 | point law Q with a binary `Z` after `A`: each level's curve is the pathwise derivative of `Φ_z(θ)`; the level terms differ | M75-d1: the probes at the observed `Z` in place of the level |
| T75-e1 | fold-average `FittedPolicy` on two copies of the exact grid law (as T-e1, `test_point_tuned_caps.py:485`): the estimate is the average of the exact fold functionals; the fitter reads the outcome and picks `δ` from a grid | M75-e1: `fit` called on every row; M75-e2: one fold's policy used everywhere |
| T75-e2 | longitudinal fitted node: each fold's plan reads its training rows (as T-e7) | M75-e3: the classifier stacks the full-sample policy |
| T75-f1 | `LTMLE` fold-average under each declared rule: each fold's ratio of statistic to threshold computed longhand with the fold's units is at most one; the widening is the fold mean of remaining scores | M75-f1: the pooled-unit threshold in each fold (fails on a law where the fold rule binds, as `test_stopping_rule_longitudinal.py` builds) |
| T75-f2 | point fold-average under `sample_size`: each fold column's threshold uses its fold units | M75-f2: the pooled `1/n` |
| T75-g1 | `LTMLE` population target with `repeats=3`: the estimate is the median of three single-split fits with the three seeds, refitted longhand | M75-g1: the tuner fitted once and reused across splits on the classifier route |

### 4.2 Refusal tests

R75-1 to R75-4 pinned with their codes and texts before any learner (`_Raises` learners, as
`test_point_tuned_caps.py:598`). `tests/unit/test_scope_tuned_caps.py` checks the rewritten tables of
`scope-and-refusals.md`. The X75 expectations at `test_mtp_tuned_caps.py:324, 1319` and
`test_point_tuned_caps.py:665-688, 814` are replaced by the shipping tests above. These are edits to
shared tests; each is a refusal that this row lifts, named in the PR body.

## 5. Studies

Both studies follow `mtp-tuning`'s harness (`tests/studies/mtp_tuning_properties.py`,
`tests/law_q_tuned.py` quadrature truths, oracle density bins, the declared margins of
`method-evidence/mtp-tuning.md`: calibration SE-ratio band [0.93, 1.07], coverage band
[0.92, 0.98], 99% bootstrap intervals). Each positive has the shrunken-SE control (factor 0.7) and
the noise control, plus the targeted controls listed. A study design review (Opus medium) checks
each before any run (project instructions).

**Sizing.** With `c = 0.756` fitted to the guide's R = 2,400 point (it under-predicts the guide's 0.16 at
R = 800 and 0.80 at R = 1,600, so it is conservative below 2,400) (the SE ratio's sampling SD is
`c/√R`; pass when the 99% interval lies in the band), the pass probability at SE ratio 1 is
`2Φ((0.07√R/c) − 2.576) − 1`. S1 has 7 positives: per-arm pass `0.95^{1/7} = 0.9927` needs
`R ≥ 3,226`, so R = 3,600 (P = 0.9971 per arm, family 0.980). S2 has 6 positives: `0.95^{1/6} =
0.9915` needs `R ≥ 3,163`, so R = 3,200 (P = 0.9922, family 0.954). The design test computes these
with the arm-pooled predictive rule from pilots of 800 per arm and may lower or raise R; it never
copies these numbers. Primaries at 1,000 replications, n = 2,000.

**Control power.** Each targeted control's expected SE ratio is measured on the exact law in the
design test (as X40's `lawQ.log`); a control is kept only when its expected ratio is below 0.85, so
that its 99% interval at R = 3,200 (half-width about 0.034) lies below 0.93 with power above 0.99.
A control whose term is too small on the declared law has its law changed before the declaration,
never its margin.

### 5.1 S1 `mtp-tuning-extensions` (longitudinal, law Q with an atom)

Law Q of `mtp-tuning` with an atom of mass 0.25 at 0 in the node-2 dose given the history
(`tests/law_q_atoms.py`). Policy `Shift(1.0, cap=...)` at both nodes.

| cell | construction | targeted controls |
| --- | --- | --- |
| P1 `population_quantile_atoms` | `LTMLE`, one fold, `DoseQuantile(0.6)` (A1) | term-dropped; atom-rows-in-density (M75-a1 as a derived SE) |
| P2 `population_quantile_in_jump` | `LTMLE`, one fold, `DoseQuantile(q)` inside the jump (A2) | A1-form term added (its SE ratio above the band: reads `se_ratio_leaves_band(..., "above")`) |
| P3 `population_regression_atoms` | `LTMLE`, one fold, `LinearQuantileRegression(["W", "L2"])` | term-dropped; atom-term-dropped |
| P4 `fold_average_quantile_atoms` | `LTMLE`, five folds, `DoseQuantile(q)` (A2) | population-truth |
| P5 `fold_average_fitted` | `LTMLE`, five folds, `FittedPolicy` choosing `δ ∈ {0.5, 1.0}` by the training rows' plug-in value, on a law where one choice wins by 0.05 | population-truth (scored at the full-law best `δ`) |
| P6 `fold_average_stopping` | `LTMLE`, five folds, tuned `DoseQuantile(0.5)` at a node without atoms, `stopping="sample_size"`, `step_bound=0.1` | none beyond the two standard ones (the rule moves no limit) |
| P7 `population_quantile_repeats` | `LTMLE`, five folds, classifier route, `DoseQuantile(0.5)`, `repeats=3` | none beyond the two standard ones |

Primary scenarios: P1 for `LTMLE` and `SDR`, 1,000 each. Truths by quadrature; P4 and P5 per
replicate. Red-cell reading declared before the run: a positive failing below the band on a cell
whose term-dropped control reads its expected ratio is an under-counted term; the row's thread
diagnoses it cheaply and fixes code, never the band. CPU budget at `mtp-tuning`'s measured 1.8 CPU-s
per one-fold fit and about 3x per five-fold fit: P1 to P3 about 5.4 CPU-h, P4 to P6 about 16 CPU-h,
P7 (three repeats) about 16 CPU-h, primaries about 1 CPU-h, pilots about 8 CPU-h: about 47 CPU-h.

### 5.2 S2 `point-mtp-tuning` (point treatment)

Point law Q (`tests/law_q_point.py`) extended with three strata, a dose-dependent response, a
binary intermediate and the atom, each in its own scenario so that every other cell is the shipped
law.

| cell | construction | targeted controls |
| --- | --- | --- |
| Q1 `population_quantile` | `TMLE`, one fold, `DoseQuantile(0.5)` (the base point fit, now covered) | term-dropped |
| Q2 `population_quantile_strata` | three strata, stratum rows and the marginal mixture | term-dropped; pooled-tuner truth |
| Q3 `population_quantile_missing` | `delta=` with response depending on `A` | term-dropped; respondent-tuner truth |
| Q4 `population_quantile_intermediate` | `intermediate=Z`, both levels | term-dropped |
| Q5 `population_quantile_atoms` | atom at the dose, A1 | term-dropped |
| Q6 `fold_average_fitted` | five folds, `FittedPolicy` as P5 | population-truth |

CPU budget: point fits about 0.4 CPU-s one-fold and 1.5 CPU-s five-fold, measured in the pilot;
6 arms at 3,200 about 4 CPU-h, primaries and pilots about 2 CPU-h: about 6 CPU-h.

No comparator exists for either study: no implementation fits a tuned cap or a fitted policy's
fold-average target (as `mtp-tuning.md:9-16`). Publication policy `reporting`. Where each phase runs
is decided in the brief by "Where a study runs" (`guide/studies.md`); both fit the cloud.

## 6. Plots and assessment

The new options add no result class, fitted method, engine or estimand family. They add the option
values `fitted_policy` and `tuned_atoms` on the support key's options axis, the `strata`,
`missing` and `intermediate` values already on the point axes now reachable with `tuned_cap`, and
the record `diagnostics.tuning()`. Every operation reads a tuned or fitted fit as it reads the
shipped tuned fit, through `declares_data_dependent` (section 3):

| operation | answer |
| --- | --- |
| every `cleverly.plotting` plot | unchanged: each reads the estimates, intervals and curves the fit reports, which have the shipped shapes. New sweep kinds draw them (below) |
| `refute` (all refuters) | as the shipped tuned fit: the frozen-map refusals at `validation-methods.md:3455, 3723` and `refute.py:2375-2390` extend to fitted policies with their text naming "a fitted policy" (code unchanged, roadmap X82 as now) |
| the support check | as the shipped tuned point fit (`refute.py:5223-5250`): a fitted point policy is checked at its fold policies; a tuned or fitted regimen keeps the per-draw check |
| omitted-variable sensitivity | the "fold-tuned" refusal (`omitted_variable.py:516-544`) extends to a fitted policy set |
| `validation` on the fold-average target | unchanged (the shipped fold-average refusals) |
| `diagnostics.tuning()` | new, supported; `tests/unit/test_tuning_diagnostics.py` |

New kinds in `KINDS` (`tests/unit/_capability_sweep_support.py:3199`): `shift+tuned`,
`shift+tuned+strata`, `shift+tuned+missing`, `cde+tuned`, `shift+tuned+atoms`, `shift+fitted`,
`ltmle_tuned_atoms`, `ltmle_fitted`, `ltmle_fold_average_stopping`, `ltmle_tuned_repeats`, each in
the plot result matrix (`tests/unit/test_plotting_result_matrix.py`) beside the `mtp/*` kinds.

## 7. Docs

| page | change |
| --- | --- |
| `docs/roadmap.md` | X75 leaves (delivered); the delivered-items page gains it. X11's and X82's references to tuned maps re-read for fitted policies |
| `technical-reference/scope-and-refusals.md:892-930` | the two tuned-cap tables: rows for atoms, strata, missing outcome, intermediate, `repeats` deleted or rewritten; R75-1 to R75-4; the missing-treatment row points at the identification refusal |
| `technical-reference/longitudinal-tmle.md` "Modified treatment policies at a node" | atoms (2.1 with its conditions A3 and A4 and the diagnostic), fitted policies (2.5), targeting options (2.6), repeats (2.7) |
| `technical-reference/point-treatment-tmle.md` "Modified treatment policies", "Weights, strata, and clusters", "Missing outcomes and controlled direct effects" | the point parts, the stratum-caps marginal row and its label, the strata table row |
| `technical-reference/method-evidence/` | two new pages for S1 and S2, `index.md`, `evidence.md`, the red-cell ledger as results require |
| `user-guide/policies.md:110-126` | a tuned cap at a dose with atoms, with strata, missing outcomes and an intermediate; `FittedPolicy` in one paragraph with its fold-average meaning |
| `api/interventions.md`, `api/object-index.rst` | `FittedPolicy`, `TuningEdgeWarning` |
| `references.md` | Hjort and Pollard (arXiv:1107.3806) entry; the Hubbard entry gains Section 2.1's "arbitrarily dependent" locator |
| `interventions/tuning.py` and `_tuned_policies.py` module docstrings | the atom rule and the new compositions |

Run `python -m tests.docs_impact --worktree --body-file <draft>` before the PR (process step 6).

## 8. Order of work and dependencies

1. Part (a) core in `tuning.py` with T75-a1 to a5 (the other parts reuse its `atoms=` plumbing).
2. Parts (b), (c), (d) on the point path; (f) and (g) on the longitudinal path; (e) last, since it
   reuses the fold-plan machinery of both.
3. Implementation review; then S1 and S2 design review, pilots, declaration, runs; then the docs
   review and one cleverly-tmle PR.

No dependency on X80 or X81 (other estimators' files). Fix-18 (ratio default) touches the
classifier route's ratio learner; P7 runs on the classifier route, so if Fix-18's default change
merges first, P7 declares on the new default.

## 9. Open questions, with recommended answers

1. **The marginal row under strata.** Mixture of the stratum-cap parameters (recommended, 2.2), or
   the pooled-cap marginal parameter. The mixture is what the stratum construction means and is a
   well-defined policy; the pooled-cap row would need the stratum blocks to read a cap other than
   their own. Recommend the mixture with its own label.
2. **May a fitted policy read the outcome?** Recommended yes on the fold-average target: Hubbard et
   al., Sections 2 and 2.1, allow arbitrary dependence on the training rows, and the condition that
   matters (ii) is stated. R-e3 keeps refusing outcome-reading tuners on either target, because a
   tuner is a declared cap and X11 owns outcome-optimised policies on the population target.
3. **Edge-of-jump cases (A3, A4).** Warn and report (recommended), not refuse: the condition is on
   `P0`, and a sample rule that refuses near an edge would be a data-dependent selection without a
   coverage result.
4. **The point fold column's rule threshold (2.6).** Reconcile on the fold-unit threshold
   (recommended), so that one target reads one rule on both estimators.
5. **`SupportBoundary` with a non-parametric learner at a dose with atoms, fold-average target.**
   Ships with part (a): each fold's map is a numeric boundary, and Hubbard's Theorem 1 needs no
   tuner influence function.
