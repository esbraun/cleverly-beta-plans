# X75 plan: data-tuned policies beyond the shipped tuned caps

Rev 5, 2026-11-29

Code is cited at cleverly-tmle main `197a7f5c` (merge of #887). Plans at `1fe0206c`.

## 0. Sources read

| source | copy and locator read | what it gives this plan |
| --- | --- | --- |
| Hjort and Pollard (1993), "Asymptotics for minimisers of convex processes", Yale/Oslo technical report, posted as arXiv:1107.3806v1 (2011) | the arXiv PDF, read first-hand by this planner on 2026-11-29 (`pdftotext`), Sections 1, 2A, 3A, 3B, 3D. The paper has no journal version; cite the arXiv posting | Theorem 2.1 (p. 3): for `g(y, t)` convex in `t`, an expansion `g(y, θ0 + t) − g(y, θ0) = D(y)'t + R(y, t)` with `E R(Y, t) = ½ t'Jt + o(|t|²)`, `J` positive definite, `Var R(Y, t) = o(|t|²)` and `D` of finite covariance gives `√n(θ_n − θ0) = −J⁻¹ n^{-1/2} Σ D(Y_i) + o_p(1)`. Section 3A: for the median "we only need a distribution function with a positive derivative at µ". Section 3B: the same for the `p`-quantile, `D(y) = 1{y ≤ µ_p} − p`, `J = f(µ_p)`. Section 3D: least absolute deviation regression "outside model conditions", the pseudo-true value |
| Hubbard, Kherad-Pajouh and van der Laan (2016), *IJB* 12(1):3-19, DOI 10.1515/ijb-2015-0013 | the publisher HTML (degruyterbrill.com), Section 2, the opening of Section 2.1 and Theorem 1, read on 2026-11-29 through a fetch (text after Section 2.1's opening came back truncated and was not used). Formulas came through flattened | Section 2: the split `B_n` is independent of the data; the sample-split parameter is `Ψ_n(P0) = E_{B_n} Ψ_{B_n, P_{n,B_n}^0}(P0)`; "The choice of target parameter mapping and corresponding estimator can be informed by the data P_{n,Bn}^0 and split Bn" "but not by the estimation-sample". Section 2.1: the choices "could be arbitrarily dependent on the data P_{n,Bn}^0". Theorem 1: each split-specific estimator asymptotically linear given its parameter-generating sample, with remainder `o_P(n^{-1/2})` (the extracted "o_P(1/n)" is garbled, as the X40 reader also found), and `P0(IC_{v,n} − IC_v)² → 0` for a limit `IC_v` that may depend on the split; variance `(1/V) Σ_v σ_v²`, estimated by `(1/V) Σ_v P_n IC_{v,n}²` |
| Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542):846-857 | not re-read. Cited through the X40 plan's first-hand read (`git show 669391b9e6:X40-plan.md`, section 0) and the package's mixed-law code (`interventions/policy.py:1707-1774` `mixed_ratio`, `2557-2620` R-b3) | Theorem 1 (identification), Equation (3) (the ratio of a piecewise map), Section 4 (the collapse failure R-b3 cites), Theorem 2 (d does not depend on P) |
| Angrist, Chernozhukov and Fernández-Val (2006) | not re-read; the shipped `LinearQuantileRegression` curve rests on the X40 relayed read (`tuning.py:35-44`) | the pseudo-true quantile regression and Powell's Jacobian under misspecification, for a conditional law with a bounded continuous density |
| code at `197a7f5c` | `estimators/_tuned_policies.py` (whole), `interventions/tuning.py` 1-80, 279-690, 804-861, `interventions/policy.py` 215-238, 700-760, 995-1045, `longitudinal/regimen.py` 1393-1600, 1640-1680, `longitudinal/estimator.py` 535-640, 7040-7095, 9500-9580, `longitudinal/sequential.py` 2830-2900, 3140-3175, 4050-4175, 4470-4491, 4844-4880, 5915-6035, `data/causal_data.py` 2340-2372, `estimators/tmle.py` 7870-7925, `interventions/policy.py` 2557-2620 (R-b3), `sensitivity/marginal.py` 415-425, `sensitivity/missingness.py` 205-229, `sensitivity/positivity.py` 1340-1356; the plan review's checks of `fluctuation/_score.py` 123-144, 382-386, 441-442 and `inference/influence.py` 1144-1153 (`rows/X75/plan-review.md`, finding 2) | sections 1 to 3 |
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
probe3.py (law_q_point n=800, 3 folds, both targets of DoseQuantile(0.5), simultaneous=True)
result.simultaneous   SimultaneousBands on both targets
probe4.py (the same fits)
covariate_balance     DataError "A is continuous, so there are no treatment groups to compare" (balance.py:520)
variable_importance   fits each candidate as treatment_kind="discrete" (variable_importance.py:588)
probe5.py (_fit_shift_policies of tests/unit/_simulated_confounding_support.py, means=True)
declared cap          simulated_confounding OK
tuned cap, population CapabilityError, no reason: "policy 'a' reads its cap from the treatment law
                      (DoseQuantile), so it has no map until a fit resolves the tuner ..."
tuned cap, fold_average (cross-fitted, binomial)   the same error
```

## 1. Scope

X75 ships seven parts. Every part keeps the shipped tuners (`DoseQuantile`, `SupportBoundary`
with any learner on the fold-average target, `LinearQuantileRegression` on the population target)
and the shipped targets, except part (e), which adds a fitted policy.

| part | request | ships | estimators |
| --- | --- | --- | --- |
| (a) | a tuned cap at a node, dose or dose component with declared atoms | both targets, under the conditions of 2.1 (the shipped atom-image rule R-b3 included); a refusal of the one detectable degenerate case | point `TMLE` (a dose, and a dose component of a `JointPolicy`), `LTMLE` and `SDR` (a continuous node, and a dose component of a mixed node) |
| (b) | a tuned cap with baseline strata | each stratum's cap is that stratum's tuner; both targets; stratum rows and the marginal row | point `TMLE` |
| (c) | a tuned cap with a missing outcome (`delta=`) | both targets | point `TMLE` |
| (d) | a tuned cap with an intermediate (`intermediate=`) | both targets, one row per declared level | point `TMLE` |
| (e) | a policy fitted to the analysis sample other than a tuned cap | a new `FittedPolicy` with `target="fold_average"` | point `TMLE`, `LTMLE`, `SDR` |
| (f) | a fold-average target with `stopping=`, `step_bound=` or `iterate="best"` | the declared rule in each fold's own fluctuation | `LTMLE` (the point fit already applies it per fold, 2.6) |
| (g) | `LTMLE` and `SDR` with a tuned cap and `repeats` above 1 | the population target; the fold-average target refuses as at the point | `LTMLE`, `SDR` |

Part (g) is not in the roadmap's table, but its refusal names X75 (`longitudinal/estimator.py:7062-7071`,
`scope-and-refusals.md:910`), so this row owns it.

### 1.1 What stays refused, with the text

| id | request | type and code | text |
| --- | --- | --- | --- |
| R75-1 | `FittedPolicy(..., target="population")` | `CapabilityError`, `inference_gap`, no roadmap (as R-e2) | "policy {name!r} is fitted by a callable, which declares no pathwise derivative of its fitting rule. The population target needs that derivative in the influence curve, and only the declared tuners have one here (a dose quantile, or LinearQuantileRegression with its estimating equation). Declare target='fold_average', which estimates the average over folds of the means under each fold's fitted policy, or tune the cap with DoseQuantile or LinearQuantileRegression" |
| R75-2 | `ModifiedPolicy(..., policy_kind="estimated")` | `CapabilityError`, `api_redirection` (was `implementation_gap`, X75) | "policy {name!r} is declared as estimated from the sample. A policy fitted to the whole analysis sample makes the estimand data-dependent, and Díaz et al. (2023) Theorem 2 assumes d does not depend on P. Pass the fitting step itself as FittedPolicy(name, fit=..., target='fold_average'), so that each fold's policy is fitted on that fold's training rows" |
| R75-3 | a `LinearQuantileRegression` population target at a dose with atoms whose fitted boundary passes through an atom on more at-risk rows than it has coefficients | `DataError` | "the linear quantile regression of policy {name!r} passes through the atom {a:g} on {k} at-risk rows, more than its {p} coefficients. The boundary then sits on the atom for a set of histories of positive probability, where the quantile is not differentiable in the coefficients. Tune with DoseQuantile, declare target='fold_average', or add a continuous feature to the boundary" |
| R75-5 | `FittedPolicy` beside `cv_evaluation=True`, `targeting_scheme="fold"`, `n_bootstrap` above 0, `repeats` above 1, one fold (R-e4), `msm=`, or `survival_model="hazard"` (H16) | the code and text of the matching tuned fold-average refusal (`_tuned_policies.py:157-233`, `regimen.py:1550-1551`, `estimator.py:9527-9558`, `hazard.py:4853`), with "a fitted policy" for "a data-tuned cap" | each refusal reads `declares_data_dependent` (section 3), so a fitted policy meets every refusal a fold-average tuned map meets, before any learner |
| R75-6 | `fit` returns a policy that is itself data-dependent: a tuned cap, `policy_kind="estimated"`, a `FittedPolicy`, or anything but a shipped known policy | `CapabilityError`, `invalid_declaration` | "policy {name!r}: the fit of fold {v} returned {returned!r}, which is not a known policy. A fitted policy's fit returns the policy each fold evaluates, so it must return a fixed policy: Shift or Scale with a numeric cap, Piecewise, ModifiedPolicy(policy_kind='known'), JointPolicy or RiskRatioTilt" |
| R75-4 | `repeats` above 1 on a longitudinal fold-average target | `CapabilityError`, `different_estimand` | the point text (`_tuned_policies.py:226-233`) with "regimen" for "policy": "Each split defines its own fold-average parameter, so a median over splits estimates none of them. Set repeats=1." |
| kept | a missing treatment with a continuous or vector dose | `DataError`, `invalid_declaration` (`data/causal_data.py:2358-2366`) | unchanged. The dose law is not identified when the recording may depend on the dose, so no tuned or declared policy on a continuous dose is identified. The X75 clause `data.has_missing_treatment` at `_tuned_policies.py:187` is unreachable for a continuous dose and is removed; the roadmap's part (c) narrows to the missing outcome |
| kept | a tuner that reads the outcome (R-e3, X11), `cv_evaluation=True`, `targeting_scheme="fold"`, the bootstrap on the fold-average target, a fold-average target with one fold (R-e4) | unchanged | unchanged, except that R-e3's alternative now also names `FittedPolicy(..., target='fold_average')` for a map chosen with the outcome. R-e3 keeps its scope for tuners; part (e) covers a fitted policy that reads the outcome on the fold-average target (open question 2) |
| kept | R-b3: a policy that moves a declared atom to a dose that is not a declared atom (`policy.py:2557-2620`, `different_estimand`) | unchanged | applies to the map at `θ_n` and to each fold's map, so a tuned fit whose cap lets an atom move onto an undeclared dose raises it on that draw (2.1) |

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
| A1, continuity point | `F0(θ0) = q`, `θ0` no atom, `f_c(θ0) > 0` | `F_ε(θ_ε) = q`; implicit differentiation | `−(1{A ≤ θ0} − q) 1{r} / (π f_c(θ0))`, the shipped form with `f` replaced by `f_c`, the continuous part's sub-density (it integrates to `1 − Σ_k p_k`) |
| A2, inside a jump | `F0(a_k−) < q < F0(a_k)` | `θ_ε = a_k` for all small `ε` | `0`. The cap is the atom; `θ_n = a_k` with probability tending to one |
| A3, at a jump's edge | `q ∈ {F0(a_k−), F0(a_k)}` | one-sided derivatives differ | none: not pathwise differentiable |

Hjort and Pollard (1993), Sections 3A and 3B, give A1's linear representation of the sample
quantile under the one condition that `F` has a positive derivative at `θ0`; atoms away from `θ0`
do not enter `E g_q(Y, θ0 + t) − E g_q(Y, θ0) = ½ f_c(θ0) t² + o(t²)`. A2 is the derivation above.
A3 is the non-regular case and is a condition of the contract (no `q` at a jump's edge); it is a
property of `P0` that no pre-fit check can see, so the fit reports a diagnostic (2.1, last
paragraph) instead of refusing.

**Estimating `f_c`.** The kernel sum runs over the non-atom at-risk rows and divides by the
weight of *all* at-risk rows, `f̂_c(θ) = Σ_{i ∈ r, A_i ∉ atoms} w_i K_h(θ − A_i) / (h Σ_{i ∈ r} w_i)`,
so that it estimates the sub-density `f_c`. Dividing by the non-atom weight estimates
`f_c / (1 − Σ p_k)`, 1.33 times too large on the plan's laws (mutation M75-a1b). Silverman's scale
for this bandwidth is computed on the non-atom at-risk doses, and so is the scale of the continuous
kernel of the cap derivative below.

**The atom-image rule.** The shipped rule R-b3 (`policy.py:2557-2620`) requires every map at a node
with atoms to send each declared atom to a declared atom on every at-risk row, because a mass moved
to a dose with no recorded mass gives the assigned law an atom the observed law lacks and no
density ratio exists (Díaz et al. 2023, Section 4). It applies to the map at `θ_n` and to each fold
map. So the atom `a_k` may move only onto another declared atom `d(a_k) = a_j`, and a cap that lets
it move elsewhere is refused on that draw. This is a condition of the parameter: `Ψ(P0)` is
identified only when, at `θ0`, every atom that the map moves lands on a declared atom (condition
A0, stated in the contract). With one declared atom, A0 forces the cap to hold the atom, and then
only term 1 below enters.

**The derivative of the mean in the cap.** By the Leibniz rule, `∂Φ/∂θ_t` is the sum of two terms:

1. the continuous term `E[W_{1:t-1} g_{c,t}(e_t | H_t) |e_t'| {m_t(c_t, H_t) − m_t(e_t, H_t)} ∂c_t/∂θ_t]`,
   the shipped term with `g_{c,t}` the conditional sub-density of the continuous part. Atom rows do
   not enter its kernel average, which keeps the shipped normalisation by all at-risk rows;
2. the atom term, present when an atom `a_k` moves onto another declared atom `a_j = d(a_k)`. The
   atom moves exactly when its image stays below the cap, `c_t(H_t) ≥ b_k` with `b_k = a_k + δ`
   (`Shift`) or `b_k = a_k f` (`Scale`). Raising the cap across `b_k` moves the atom's mass from
   `a_k` to `a_j`, so the term is
   `E[W_{1:t-1} 1{A_t = a_k} {m_t(a_j, H_t) − m_t(a_k, H_t)} ∂c_t/∂θ_t | c_t(H_t) = b_k] f_{c(H)}(b_k)`,
   a surface integral over `{c_t(H) = b_k}`. It is estimated by
   `P_n[w W_{1:t-1} 1{A_t = a_k} {m_t(a_j) − m_t(a_k)} K_h(c_t(H_t) − b_k) ∂c_t/∂θ_t]/h`, a normal
   kernel at Silverman's bandwidth of the at-risk `c_t(H_t)`, computed only for a boundary
   whose `c_t(H)` has a density at `b_k` (below). The mixed-law ratio of the map at `θ_n`
   carries the mass from `a_k` to `a_j` (`mixed_ratio`, `policy.py:1707-1774`).

For `DoseQuantile` the boundary is a constant `θ`, so `{c = b_k}` is either empty or every row, and
`Φ` restricted to the atom part is a step function of `θ` with its one jump at `θ = b_k`. Under
condition A4 (`θ0 ≠ b_k`) `Φ`'s atom part is flat in a neighbourhood of `θ0`, so term 2 is
identically zero there. The code does not estimate it: no kernel is formed, and the reported term 2
is exactly 0 (a kernel at any bandwidth `h` would add `K_h(θ_n − b_k)/h`, which grows like
`n^{1/5}` at `θ_n − b_k = O(n^{-1/2})`, and `kernel_bandwidth` raises on the zero spread of a
constant boundary, `tuning.py:343-350`). The diagnostic below reports `|θ_n − b_k|` in tuner SEs,
and A4 is a condition of the contract. For a dose quantile R-b3 makes `b_k` a declared atom (`b_k = a_k + δ = a_j` for `Shift`, `a_k f = a_j` for `Scale`), so A4 is A1's no-atom condition at `a_j`, and its distance agrees to first order with the edge distance the diagnostic already reports. For a `LinearQuantileRegression` boundary `c(H) = β'H̃` with a
continuous feature whose range crosses `b_k`, `c(H)` has a density at `b_k` and term 2 is nonzero
at the truth. This is the "derivative term of the tuned cap at an atom" the roadmap names.

**Law Q2A.** The laws of 4.1 and 5.1 that exercise term 2 declare atoms at 0 and 1 (mass 0.15 each)
with `Shift(1.0)`, `W ~ Uniform(0, 1)`, and a continuous part whose conditional law moves with `W`.
The declared requirement: the population boundary `c0(W) = β0'(1, W)` crosses `b_0 = 1` at an
interior `W` and satisfies `max_W c0(W) ≤ 1.5`, a margin of 0.5 below `b_1 = 2`. Atom 0 moves onto
atom 1 where `c ≥ 1`, and atom 1 is held everywhere, so R-b3 holds while `max_i c_n(W_i) < 2`.
A trial law (continuous part `N(0.35 + 0.8 W, 0.4²)`, `q = 0.6`; scratch `q2a.py`, LP fits) gives
`c0` from 0.56 to 1.14 and a sup-error of the sample boundary over `[0, 1]` at n = 2,000 with mean
0.031 and 99th percentile 0.093 over 100 draws, so the margin is more than five times the 99th
percentile. The design test computes the per-fit refusal probability of each cell (a Gaussian
bound on the sup-error from the Hjort and Pollard covariance, checked on pilot draws) and requires
it below `1/(10 ×` the cell's total fits`)`. A replicate whose fit refuses
counts as a failure of the cell (non-coverage and a missing SE ratio entry that fails the row), and
is never dropped, because dropping it would condition on a selection of draws. The DoseQuantile
laws of P1, P2, P4 and Q5 (one atom at 0, held) need `θ_n < b_0 = 1` on every fold; the design
test declares `θ0` at least 8 tuner SEs below 1 on each such law and applies the same rule.

When `θ_n` crosses an A0 edge on a draw, the map moves an atom onto an undeclared dose, the
assigned law has no density ratio, and no estimator exists on that draw. The contract therefore
states that coverage near an A0 edge is conditional on the fit not refusing.

In case A2 the tuner's influence function is zero, so neither term enters the curve.

**The quantile regression at a dose with atoms.** `β(P) = argmin_β E[ρ_q(A − β'H̃) | r]`. Hjort
and Pollard Theorem 2.1 applies with `g = ρ_q(A − β'H̃)`, convex in `β`, once
`E ρ_q(A − (β0 + t)'H̃) − E ρ_q(A − β0'H̃) = ½ t'Jt + o(|t|²)` with `J` positive definite. With
atoms, `∂/∂β E[H̃ 1{A ≤ β'H̃}] = E[H̃H̃' f_c(β'H̃ | H)] + Σ_k E[H̃H̃' p_k(H) | β'H̃ = a_k] f_{β'H̃}(a_k)`.
The expansion holds when the index density `f_{β'H̃}(a)` and `E[H̃H̃' p_k(H) | β'H̃ = a]` are
continuous in `(β, a)` near `(β0, a_k)` and bounded, and `J` is positive definite under the shipped
rank condition. `D = −H̃(q − 1{A ≤ β0'H̃})` is defined almost surely when `P(β0'H̃ = a_k) = 0`. So the
shipped influence function `J⁻¹ H̃ (q − 1{A ≤ β'H̃}) 1{r}/π` holds with this `J`, and Powell's box
estimator `(2nh)⁻¹ Σ 1{|A − β_n'H̃| ≤ h} H̃H̃'` estimates it: an atom row contributes when its index
lies within `h` of the atom, the kernel form of the second term. ACF (2006) Theorem 3 assumes a
continuous conditional density and does not cover this case; Hjort and Pollard's Theorem 2.1 does,
because it needs only the averaged expansion (Section 2A: "the differentiability assumption (2.2)
is applied to the process obtained by averaging out over the distribution F"). Powell's consistency
with an atom contribution is the package's own step (a box average of a function with a bounded
continuous index density). It needs the exact-law check T75-a3.

When the features are all discrete, the index takes finitely many values and can sit on an atom
with positive probability: the per-cell case A2 or A3, where `J` loses rank or the coefficient is
locally constant. R75-3 refuses the detectable form of this case: the LP solution interpolates
exactly `p` rows generically, so more than `p` at-risk atom rows with `|A_i − β_n'H̃_i| ≤ 1e-7 ·
max(1, |A_i|)` (HiGHS residuals are about 1e-9) is the sample signature of an index atom. An index
atom whose continuous coefficient is zero at `P0` has no sample signature; the contract states
`P(β0'H̃ = a_k) = 0` as a condition.

**Dose components.** At a `JointPolicy` component of a point vector treatment, and at a dose
component of a mixed longitudinal node, the shipped construction adds one derivative term per
branch that applies the tuned map, weighted by the branch probability and read at the vector the
branch assigns (`_tuned_policies.py:466-481`; the longitudinal slot sum at
`sequential.py:4821-4830`). With atoms on the component, each slot's term is the two-term formula
above with `g_c`, `p_k` and `m` conditional on the other components and the history, and R-b3's
joint form (`interventions/joint_density.py:1178-1210`) is the atom-image rule. The tuner reads the
component's marginal at-risk law, so its influence function is the scalar one (with `f_c` the
component's marginal sub-density). Witnesses T75-a6 (point vector, one held atom) and T75-a7 (mixed
node, the Q2A pattern on the component, where term 2 is nonzero) check it.

**Diagnostics.** The fit reports on `diagnostics.tuning()` (new; the tuned-cap record of each
policy) the case it read (`"continuous"` or `"atom"` for a dose quantile), `F_n(a_k−)` and
`F_n(a_k)` for the atom nearest `θ_n`, the distance of `q` to each edge in units of
`√(q(1−q)/n_r)` (`n_r` the at-risk count), and, where an atom can move onto an atom,
`min_k |θ_n − b_k|` in units of the sample tuner standard error `√(q(1−q)/n_r)/f̂_c(θ_n)`. For a boundary it reports the at-risk
share of rows whose index lies within one Powell bandwidth of each `a_k` and of each `b_k`. A
distance below 2, or a share above 5%, raises `TuningEdgeWarning` (new, a `UserWarning` subclass)
naming the condition. The warning changes no estimate and no label; the contract states the
conditions A0 to A4.

**Fold-average target at atoms.** Each fold's map at `θ_{n,v}` is a numeric cap, checked by R-b3;
Hubbard et al.'s Theorem 1 needs each fold's TMLE asymptotically linear given the training rows
(shipped at a node with atoms) and `P0(IC_{v,n} − IC_v)² → 0`. Under A1 or A2 the fold tuner
converges, so the fold curve converges to the curve at `θ0`. Under A3 the fold cap alternates
between the atom and the continuous side across draws, and condition (ii) needs a split-indexed
limit; the contract states it. The study's fold-average cell at atoms (S1 P4) is an A1 law, where
the fold caps differ from `θ0` at order `n^{-1/2}`. Its population-truth control reads coverage
`2Φ(1.96 σ_Φ/σ_Ψ) − 1` (section 5), which leaves the band only when the tuning term is large.
`SupportBoundary` with a non-parametric learner ships on the fold-average target at atoms by the
same argument; no study cell measures it, so it reads experimental.

### 2.2 Part (b): baseline strata

A stratum parameter is the marginal parameter of the law given `S = s`
(`point-treatment-tmle.md:526-528`). Applied to a tuned cap, the tuner is the stratum's own:
`θ_s = θ(P(· | S = s))`, fitted on the stratum's rows, and `Ψ_s = Φ_s(θ_s)`. By the finite-partition
step and the chain rule,

`D_s = I(S = s) / P(S = s) · {D_{Φ,s}(θ_s) + ∂Φ_s/∂θ_s' IF_{θ,s}}`, where `IF_{θ,s}` is the
conditional influence function of the stratum quantile, `−(1{A ≤ θ_s} − q) / f_s(θ_s)` with `f_s`
the dose density given `S = s`, and `∂Φ_s/∂θ_s` the kernel average over the stratum's rows divided
by the stratum's weight. The prefactor `I(S = s)/P_n(S = s)` is applied once. Calling the shipped
`tuner_influence(at_risk=stratum rows)` would divide by the share `P_n(S = s)` a second time, so
the code passes the stratum's rows as the whole sample (mutation M75-b2 is that double division).

The stratum rows use the shipped score blocks `I(S = s) H_s / P_n(S = s)` in one pooled
fluctuation (`point-treatment-tmle.md:526-535`, group "shifts"). The marginal row is the
`P_n(S = s)`-weighted mixture `Σ_s P_n(S = s) ψ_s`, which estimates `Σ_s P(S = s) Φ_s(θ_s)`, the
mean under the policy whose cap is the stratum's own quantile. That is the population target of an
unstratified fit with the stratum-indexed boundary `SupportBoundary(LinearQuantileRegression(
stratum indicators), q)`, because the population quantile regression on a saturated categorical
design is the cell quantiles (unique at a law where each cell quantile is an A1 point, as on the
witness law; the sample LP's solution is unique with probability one there). It is not the unstratified `DoseQuantile` fit's parameter, whose cap is the pooled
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
("Missingness and intermediate mechanisms multiply the density ratio when those roles are declared", `point-treatment-tmle.md:2870-2871`; probe above). The derivative `∂Φ/∂θ` is the shipped kernel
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
asks the fitted policy to stabilise as `n` grows. For a discrete choice it holds whenever the
best value is unique, because the choice is then eventually constant; at a tie the choice flips
from draw to draw and (ii) fails. The contract says so, and no check can see it.

A fitted policy meets every refusal that a fold-average tuned map meets (R75-5), because the code
asks one question, `declares_data_dependent`, at every site that now asks `declares_tuned`
(section 3 lists them). The returned policy must be a fixed known policy (R75-6).

`fit` is called with the training rows only (a mutation control fails when it is given every row,
M75-e1). The returned policy must not close over the held-out rows: the package cannot inspect a
closure, so this is a declaration of `FittedPolicy`, as `policy_kind` is for `ModifiedPolicy`.

The population target of a fitted policy needs the pathwise derivative of `fit`, which a callable
does not declare; R75-1 refuses it.

### 2.6 Part (f): targeting options on the fold-average target

Fold `v`'s estimator is a TMLE on its held-out rows. A declared rule changes when that TMLE's
solver stops, and the shipped interval adds the remaining score to the half-width
(`point-treatment-tmle.md:727-814`, `TargetContext.rule_widened`). Under `sample_size` and
`scaled_var` the remaining fold score is `o_P(n_v^{-1/2})`, so Theorem 1's remainder condition holds
per fold; the step bound and the best iterate change the walk, not the equation the final iterate
solves to within the rule.

The shipped score scale already makes the rule per fold. Scores are means over all `n` rows
(`fluctuation/_score.py:123-144`), and a fold column is zero off its fold, so
`P_n S_v = (n_v/n) P_{n,v} S_v`; the `sample_size` threshold `1/n_u` (`_score.py:441-442`) then
reads `|P_{n,v} S_v| ≤ 1/n_v`. The point fit solves its fold columns this way and needs no change.
In `LTMLE` each fold's solve receives all `n` rows with a fold mask (`sequential.py:5997-6011`), so
`_fold_fluctuations` passes the shipped all-rows context `node_stop_context(data, scaler)`
(`sequential.py:4470-4490`) and the declared `stopping`, `step_bound`, `step_search` and `iterate`
to each fold's `_fluctuate_node`. A fold-rows context would fail `unit_influence`'s length check
(`_score.py:382-386`) or loosen the rule `V`-fold. The widening is the shipped one: `|score|`, the
mean of the fold-average influence curve (`inference/influence.py:1144-1153`), which equals
`|V⁻¹ Σ_v P_{n,v} S_v|`, the exact remaining error.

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
| `interventions/tuning.py` | `tuner_influence` (539-593): `atoms=` argument; for a dose quantile, case A2 when `θ_n` equals an atom (influence zero), else the sub-density `f̂_c` of 2.1 (non-atom rows, all at-risk weight, Silverman scale on non-atom doses); for a boundary, Powell's `J` unchanged (it already includes atom rows) plus the R75-3 count. `cap_derivative` (632-686): `atoms=` and `atom_slots=`, which drop atom rows from the continuous kernel (keeping the all-rows normalisation) and add term 2 of 2.1 with the probes at `a_j = d(a_k)` and `a_k`. `tuned_cap_at_atoms` (804-838) is deleted with its imports in `test_point_tuned_components.py:48, 463` and `test_mtp_tuned_components.py:669-673`. New `TuningRecord` (the 2.1 diagnostics) and `TuningEdgeWarning` (exported from `cleverly.exceptions`). |
| `interventions/fitted.py` (new; joins the policies area of `tests/docs_map.py`) | `FittedPolicy(name, fit, target)`, frozen dataclass; `fit_policy(fitted, frame, rows) -> policy` with the declaration checks; R75-1 at construction for `target="population"`, and R-e1's pattern for `target=None` |
| `interventions/policy.py` | `_POLICY_DECLARATION.estimated` (215-238) becomes R75-2, `api_redirection`, no roadmap. `declares_tuned` gains a sibling `declares_fitted` and a helper `declares_data_dependent = declares_tuned or declares_fitted`. The outcome refusal R-e3 (`tuning.py:769-802`) names `FittedPolicy` in its alternative |
| callers of `declares_tuned` and `tuned_maps(` | each site of `grep -rn "declares_tuned\|tuned_maps(" src/cleverly` at `197a7f5c`, with its decision. **`declares_data_dependent`** (a fitted policy behaves as a fold-average tuned map): `validation/refute.py:2390, 5279`; `_support.py:1319` (the support key: the `fitted_policy` option value); `longitudinal/hazard.py:4853` (H16); `longitudinal/estimator.py:2000, 6359, 7062`; `estimators/tmle.py:2781, 2798` (the preview's policy list) and `5674` (the gate of `refuse_tuned_compositions`, so R75-5's point refusals apply); `estimators/_tuned_policies.py:767` (`resolve_point_policies`). **The regimen gate**: `longitudinal.regimen.declares_tuned` (`regimen.py:1360-1375`), which every longitudinal and refute caller above imports (`estimator.py:369`, `hazard.py:122`, `refute.py:2375, 5271`), is `any(_tuned(regimen))`. A new regimen-level `declares_data_dependent(regimens)` (a tuned map or a `FittedPolicy` node) replaces it at those callers, and `_data_dependent(regimen)` replaces `_tuned` at `resolve_tuned_plans` (`regimen.py:1435`), so a regimen whose only data-dependent node is fitted reaches the fitted branch of `_resolve_tuned_plan` instead of `_resolve_plan(..., collapse=True)`, and at `plan_tuned_fits` (1479), which counts a fitted node's `V` calls beside the tuner count. `_tuned` then has no reader and is deleted. **Target sites, given a `FittedPolicy` branch**: `_policy_target` (`_tuned_policies.py:270-280`) and `_regimen_target` (`regimen.py:1383-1391`) return `"fold_average"` for a `FittedPolicy` (or a regimen with a fitted node) and include it in the one-target rule, so a regimen that mixes a fitted node with a population-target tuned node raises the shipped `invalid_declaration` text, and every reader of the target (the bootstrap and `repeats` refusals at `_tuned_policies.py:216`, R-e4 at 702, the fold-average plan at `regimen.py:1482, 1533`) sees the fitted policy. **The classifier-route preview**: `expanded_branches` (`_tuned_policies.py:706-733`) cannot count a fitted policy's branches before `fit` runs, because each fold's returned policy has its own. A fitted policy marks the preview `PlannedFits.unpreviewed`, as a learner-backed tuner does (`tmle.py:5677-5679`), and the fit counts the expanded branches after the per-fold `fit` calls. In `_plan_policies` (`tmle.py:2454-2480`) the gate at 2466 gains a fitted branch: when any policy declares a `FittedPolicy`, the preview adds `plan_fitted_policies` (`V` calls of `fit` per fitted policy) and the tuner count, and returns `(0, ())` without calling `_tuned_policies` (2476), so a preview never calls the user's `fit`; the classifier fits and the fold-map checks of every tuned policy declared beside it are left to the fit. `_plan_deferred` (`tmle.py:2255-2261`), the one writer of `PlannedFits.unpreviewed`, moves its gate at 2258 to `declares_data_dependent` and names the checks a fitted policy leaves to the fit (`fit_policy`, R75-6, the preflight of each returned policy); `unpreviewed_point_checks` and the profiler witness in `tests/unit/test_planned_fits_parity.py` follow. **The in-sample map**: a `FittedPolicy` has none. At `tmle.py:5687` and `5711` a fitted policy sets `deferred`, and the fit runs `preflight_vector_policies` or `preflight_point_policies` on each fold's returned policy after the per-fold `fit` calls and before the first nuisance learner. **Stored fold policies**: the fit's `PolicySet` (`interventions/policy.py:4220-`) gains a field `fold_policies`, a tuple with one entry per declared policy: `None` for a fixed policy, the in-sample map for a population-target tuned policy, and the `V` fold maps (in fold order) for a fold-average tuned or fitted policy; under strata each map is the stratified map (one cap per stratum, as part (b) resolves it), so the entry is one map for the population target and `V` for the fold-average target. The `PolicySet` docstring (`policy.py:4219-4223`, "Holds arrays and no callables") is rewritten to say it holds the resolved maps, which may carry a declared callable, with a Parameters entry for the field. Post-fit readers read it, because the result holds no policy objects otherwise (`finish`, `_tuned_policies.py:415-493`, keeps only `shifted`, `moved`, `component_rows` and labels). At `refute.py:5246` the support check applies each stored map to the band extremes on every pooled row (`bands.pool`), as the fit checks every fold map over every row (`tmle.py:6100-6110`), not `in_sample_policies` (no refit of a tuner or a call of `fit`). A new point round-trip test (`tests/unit/test_point_tuned_caps.py`) saves and loads a fold-average tuned fit and a fitted fit with `dumps` and `loads`, and asserts that `fold_policies` survives and that the support check and the `simulated_confounding` metadata check run on the loaded result; a fitted policy's maps are known policies (R75-6), so they serialize as declared policies do. **Kept as `declares_tuned` or `tuned_maps`**, because they read tuner caps that a fitted policy does not have: `estimators/tmle.py:2413, 2466, 2766` (the learner-backed tuner preview and counts, with 2466's fitted branch above; a fitted policy adds its own count, `plan_fitted_policies`, beside them), `estimators/_tuned_policies.py:153, 241, 643, 698, 787, 884, 929`, `longitudinal/regimen.py:1486, 1541`, and the tuner-label sites `longitudinal/estimator.py:2017` (`_tuner_label` of a regimen) and `estimators/tmle.py:2405` (`_plan_tuner_label`), where a fitted policy adds the label `"fitted policy <name>"` beside the tuner labels |
| `estimators/_tuned_policies.py` | `refuse_tuned_compositions` (130-233): drop the strata, missing-outcome and intermediate refusals and the atom refusal (215, 263-267); delete the unreachable `has_missing_treatment` clause. `resolve_point_policies` (736-862): stratum tuners per stratum (each stratum's `FittedTuner`, influence and kernel term over its rows), one tuning slot per intermediate level, fitted policies per fold, atoms passed to the tuner and the kernel. `PointTunedPolicies.finish` (442-493): stratum and level curve terms; the marginal mixture label |
| `estimators/tmle.py` | the policy target group's stratum blocks read the stratum tuned maps; the probe doses at each intermediate level (`probe_doses`, `_tuned_policies.py:405-413`, gains the level). The point declared-rule solve is unchanged (2.6) |
| `longitudinal/regimen.py` | `_tuner_source` atom refusals (1650-1654 at a mixed-node component, 1674-1676 at a continuous node) removed, with the derivation and witnesses of 2.1 ("Dose components", T75-a6, T75-a7); atoms passed to `fit_tuner`, `tuner_influence` and `tuned_cap_parts`; `FittedPolicy` nodes resolve one plan per fold (`_resolve_tuned_plan` 1530-1600 grows a fitted branch; `fold_average=True` plans as now) |
| `longitudinal/sequential.py` | `_fold_fluctuations` (5972-6035) takes `stopping`, `stop`, `step_bound`, `step_search`, `iterate` and passes them, with the shipped all-rows `stop` of `node_stop_context` (4470-4490), to each fold's `_fluctuate_node`; the caller (5925-5937) passes them; the atom term in the node's derivative |
| `longitudinal/sdr.py` | `_fold_average_sdr` (921-) reads a fitted plan; the atom term in the SDR curve |
| `longitudinal/estimator.py` | the `repeats` refusal (7062-7071) narrows to fold-average plans and becomes R75-4; `_refuse_fold_average_compositions` (9527-9580) drops the options refusal (9559-9575) |
| `sensitivity/_simulated_confounding_request.py` | `_validate_continuous_policy_state` (827-960), for a data-dependent policy: the expected assignment is built from `PolicySet.fold_policies` (the in-sample map, including stratum maps under strata, for a population target; each fold map applied to every row, column by column as `shifted` stores them, for a fold-average or fitted policy) in place of `branch.assign` on the declared policy at 903; each declared name is mapped to the fit's label (`FOLD_AVERAGE_SUFFIX`, `regimen.py:1357`, and the `stratum caps` label) before the name and description checks at 915-916, the reference check at 917 and the selection `declared_names.index(key.value)` at 954; and the shape check reads the expanded column count at 918. The expected `shifted` has one column per fold map and branch, each fold map applied to every row, as `shifted` stores them (section 6) |
| `_support_rows.py` | new rows for the S1 and S2 cells (section 5) with the `tuned_cap` option axis and new option values `fitted_policy`, `tuned_atoms`; the point rows add `strata`, `missing` and `intermediate` values on their axes |

## 4. Tests

### 4.1 Exact-law witnesses (fast tier)

Each witness has a nonzero size check on its law (the term's SD at least 0.1 of `SD(D_Φ)`,
measured in the test as X40's T-e4 does, `test_point_tuned_caps.py:156`), and its mutation control
monkeypatches the one component and must move the checked quantity by more than `CAUGHT = 1e-4`.

| id | law and check | mutation control |
| --- | --- | --- |
| T75-a1 | point and two-node law Q with an atom of mass 0.25 at dose 0 at the tuned node (`tests/law_q_atoms.py`, new, quadrature for `f_c` and the atom masses, no `cleverly` import), `DoseQuantile(0.6)` with `θ0` in the continuous part (A1): pathwise derivative along three exponential tilts equals `E[D_Ψ s]` to 1e-6 | M75-a1: the density in `IF_θ` read over every at-risk row, atoms included; M75-a1b: `f̂_c` normalised by the non-atom weight |
| T75-a2 | the same law, `DoseQuantile(q)` with `q` inside the atom's jump (A2): `θ_n = 0` and the curve equals the declared-cap curve at cap 0 | M75-a2: the A1 form at `θ_n = 0` |
| T75-a3 | law Q2A (`tests/law_q_atoms.py`): declared atoms at 0 and 1 of masses 0.15 each at the tuned node, `Shift(1.0)`, `LinearQuantileRegression(["W"])` with `W` bounded so that `c(H)` crosses `b_0 = 1` and stays below `b_1 = 2` (atom 0 moves onto atom 1 where `c ≥ 1`; R-b3 holds on every row): the identity of T75-a1 with term 2 nonzero (its SD at least 0.1 of `SD(D_Φ)`, checked), and Powell's `J`, evaluated at the quadrature `β0` on a sample of 200,000 without the LP, against the quadrature `J` within 4 Monte Carlo SDs of the atom block (about 5% relative, computed in the test) | M75-a3: term 2 dropped; M75-a3b: the atom rows dropped from Powell's `J` |
| T75-a4 | law Q2A with `DoseQuantile(q)` at the `q` that puts `θ0 = b_0 + 4` tuner SEs at n = 2,000 (`SE = √(q(1−q)/n_r)/f_c(θ0)`; atom 0 moves onto atom 1 on every row, atom 1 held; 4 SEs keeps the sample tuner off atom 1's edge, A3, with probability above 0.9999): (i) the pathwise identity of T75-a1 along three tilts to 1e-6; (ii) on a fixed-seed sample of n = 2,000, the reported term 2 is exactly 0 and the fit forms no kernel at `b_k` (no `DataError` from `kernel_bandwidth`); (iii) the reported `min_k |θ_n − b_k|` equals the longhand in the sample tuner SE, `√(q(1−q)/n_r)/f̂_c(θ_n)` with `f̂_c` of 2.1, and no `TuningEdgeWarning` is raised on that sample; (iv) on the same law with `θ0 = b_0 + 1` SE and a fixed-seed sample where the reported distance is below 2 (asserted), `TuningEdgeWarning` is raised and names condition A4 | M75-a4: a kernel term 2 at the tuner's Silverman dose bandwidth on the n = 2,000 sample added, which must break (i) by more than `CAUGHT` (the added term is `K((θ0 − b_0)/h)/h` times a nonzero atom contrast); M75-a4b: the distance reported in dose units, which breaks (iii) (the value, and the warning fires at about 0.07 dose units) |
| T75-a5 | R75-3 on a law with a binary boundary feature whose cell quantile is the atom | none (a refusal test) |
| T75-a6 | point vector treatment `(A, B)` with an atom at 0 on dose component `A` (`tests/law_q_atoms.py`), a `JointPolicy` with two branches that apply the tuned map with probabilities 0.3 and 0.7: the curve is the pathwise derivative, each slot's term read at its branch's vector | M75-a6: atom rows kept in the component's continuous kernel (term 1); M75-a6b: the component's `f̂_c` normalised by the non-atom weight |
| T75-a7 | a two-node law with a mixed node (categorical `B_2`, dose `A_2` with the Q2A pattern: atoms at 0 and 1, `Shift(1.0)`, `LinearQuantileRegression(["W"])` on `A_2` with `c(H)` crossing `b_0 = 1` and staying below 2): the identity of T75-a1 for `LTMLE` and `SDR`, with term 2 at the component nonzero (its SD at least 0.1 of `SD(D_Φ)`, checked as in T75-a3) | M75-a7: term 2 dropped at the component; M75-a7b: atom rows kept in the component's continuous kernel |
| T75-a8 | law Q with one atom at 0, `target="population"`, a fixed seed, and `DoseQuantile(q)` at a `q` where `θ_n ≥ b_0 = 1` on that draw (asserted in the test): the fit raises R-b3 before any learner. The same on the fold-average target with five folds, at a `q` and seed where one fold's `θ_{n,v} ≥ 1` and the full-sample `θ_n < 1` (both asserted, so the refusal comes from the fold map and not from the in-sample preflight at `tmle.py:5711`): `_tuned_policies` preflights each fold map (`tmle.py:6100-6110`) before `fit_nuisances` (6002), so it also raises before any learner | none (a refusal test) |
| T75-b1 | point law Q with `S` in three strata and a stratum-dependent dose law (`tests/law_q_point.py` extended): each stratum row's curve is the pathwise derivative of `Φ_s(θ_s)`; the marginal mixture equals the unstratified fit's population target with `SupportBoundary(LinearQuantileRegression(stratum indicators))` to 1e-6 by quadrature (a nonzero cross-check: it differs from the pooled `DoseQuantile` target by more than 0.01 on this law) | M75-b1: the pooled tuner in every stratum; M75-b2: the stratum `IF_θ` divided by `P_n(S = s)` twice (2.2) |
| T75-b2 | the fold-average target with strata: each fold's stratum maps read that fold's training rows of the stratum (as T-e2, `test_point_tuned_caps.py:339`) | M75-b3: a full-sample stratum tuner |
| T75-c1 | point law Q with response depending on `A` and `W`: the curve is the pathwise derivative; the tuner reads all rows | M75-c1: the tuner fitted on respondents only (moves the target by more than `CAUGHT` because response depends on `A`) |
| T75-d1 | point law Q with a binary `Z` after `A`: each level's curve is the pathwise derivative of `Φ_z(θ)`; the level terms differ | M75-d1: the probes at the observed `Z` in place of the level |
| T75-e1 | fold-average `FittedPolicy` on two copies of the exact grid law (as T-e1, `test_point_tuned_caps.py:485`): the estimate is the average of the exact fold functionals; the fitter reads the outcome and picks `δ` from a grid | M75-e1: `fit` called on every row; M75-e2: one fold's policy used everywhere |
| T75-e2 | longitudinal fitted node: each fold's plan reads its training rows (as T-e7) | M75-e3: the classifier stacks the full-sample policy |
| T75-e3 | R75-5 and R75-6 for a point and a longitudinal `FittedPolicy`, before any learner; a regimen mixing a fitted node with a population-target tuned node raises the one-target refusal of `_regimen_target`; a point `FittedPolicy` with `n_bootstrap=50` and with `repeats=2` raises the fold-average refusals through `_policy_target`; the classifier-route preview of a fitted policy is `unpreviewed`, and the fitted run's branch count equals `V ×` the returned policies' branches; a point preview of a `FittedPolicy` whose `fit` raises if called completes and reports the fitted count; a regimen whose only data-dependent node is a `FittedPolicy` resolves one plan per fold, each reading its training rows (as T75-e2) | none (refusal and preview tests) |
| T75-f1 | `LTMLE` fold-average under `sample_size` and `scaled_var`: each fold's statistic `|P_{n,v} S_v|` is at most `1/n_v` longhand; under `scaled_var` each fold's all-rows score is at most the shipped threshold, the SD over all `n` units of the fold-masked score column divided by `√n · min(log n, 10)` (`_score.py:441-445`), longhand; the reported widening equals `|V⁻¹ Σ_v P_{n,v} S_v|`; under `step_bound` and `iterate="best"` each fold's walk matches a SciPy walk from its pseudo-outcome (as `test_step_bound.py`) | M75-f1: `rule_thresholds` monkeypatched to `1/n_v` in place of `1/n` per fold (the all-rows scores against the fold-rows count, which loosens the rule `V`-fold); the ruled walk must differ from the shipped one on the crafted node of `test_stopping_rule_longitudinal.py:497-516` |
| T75-g1 | `LTMLE` population target with `repeats=3`: the estimate is the median of three single-split fits with the three seeds, refitted longhand | M75-g1: the tuner fitted once and reused across splits on the classifier route |
| T75-s1 | `simulated_confounding` on `shift+tuned` (both targets), `shift+tuned+atoms`, `shift+tuned+strata`, `shift+tuned+missing` with `observation_reads=` declared, `shift+fitted` (point), and `ltmle_tuned_atoms`, `ltmle_fitted` on a panel built for it (`_fixed_panel` of `tests/unit/test_mtp_route_operations.py:134-155`, made cross-fitted with five folds, and no time-varying covariate after node 1; for `ltmle_tuned_atoms`, 15% of node 2's doses each are set to 0 and to 1 by a fixed-seed draw, both declared as atoms, the node-2 map is `Shift(1.0)` with `DoseQuantile(q)` at a `q` chosen on the fixture's fixed seed so that `θ_n` and every fold's `θ_{n,v}` lie in `(1, 2)` (asserted; the fixture is deterministic, so this is a property of the test data, not a probability), so atom 0 moves onto atom 1 and atom 1 is held and R-b3 holds on every fold): each cell equals an independent complete refit of the declared estimator on that cell's perturbed data; the shipped fold-average tuned fit passes the metadata check unmutated | M75-s1: the metadata check reads the declared tuned policy at the full-sample cap for a fold-average fit (must raise the inconsistency error); M75-s1b: the replay reuses the fitted tuner across cells (a cell then differs from its complete refit) |

### 4.2 Refusal tests

R75-1 to R75-6 pinned with their codes and texts before any learner (`_Raises` learners, as
`test_point_tuned_caps.py:598`). `tests/unit/test_scope_tuned_caps.py` checks the rewritten tables of
`scope-and-refusals.md`. Shared tests that change, each because this row lifts or moves the
refusal it pins, named in the PR body: the X75 expectations at `test_mtp_tuned_caps.py:322-324,
1319` (the options refusal and the atom text) and `test_point_tuned_caps.py:648, 665-688, 814` are
replaced by the shipping tests above; the `tuned_cap_at_atoms` imports and checks at
`test_point_tuned_components.py:48, 463` and `test_mtp_tuned_components.py:669-673` become the
component witnesses T75-a6 and T75-a7.

## 5. Studies

Both studies follow `mtp-tuning`'s harness (`tests/studies/mtp_tuning_properties.py`,
`tests/law_q_tuned.py` quadrature truths, oracle density bins, the declared margins of
`method-evidence/mtp-tuning.md`: calibration SE-ratio band [0.93, 1.07], coverage band
[0.92, 0.98], 99% bootstrap intervals). Each positive has the shrunken-SE control (factor 0.7) and
the noise control, plus the targeted controls listed. A study design review (Opus medium) checks
each before any run (project instructions).

**Sizing.** With `c = 0.756` fitted to the guide's R = 2,400 point (the SE ratio's sampling SD is
`c/√R`; a row passes when its 99% interval lies in the band; the fit under-predicts the guide's
0.16 at R = 800 and 0.80 at R = 1,600, so it is conservative below 2,400), the pass probability at
SE ratio 1 is `2Φ((0.07√R/c) − 2.576) − 1`. Every gated calibration row counts in its study's
family. S1 gates 7 rows (one per cell): the per-row target `0.95^{1/7} = 0.9927` needs `R ≥ 3,226`,
so R = 3,600 (P = 0.9971 per row, family 0.980). S2 gates 10 rows: Q1, Q3, Q5 and Q6 one each, Q2
its three stratum rows and the marginal mixture, Q4 both levels; the per-row target
`0.95^{1/10} = 0.9949` needs `R ≥ 3,371`, so R = 3,600 (family `0.9971^{10} = 0.971`). The stratum
rows rest on about 667 rows each at n = 2,000, so the design test estimates `c` per row from pilots
of 800 per arm and sizes with the arm-pooled predictive rule; it may raise or lower R and never
copies these numbers. Primaries at 1,000 replications, n = 2,000. A replicate whose fit refuses counts as a failure (2.1, law Q2A).

**Control power.** The design test measures each targeted control's expected reading on the exact
law (as X40's `lawQ.log`) and keeps a control only above a declared floor; a control below its floor
has its law changed before the declaration, never its margin.

| control kind | reading | floor |
| --- | --- | --- |
| below-band SE ratio (term-dropped, atom-term-dropped, density-with-atoms) | `se_ratio_leaves_band(..., "below")` | expected ratio at most 0.85, so its 99% interval at R = 3,600 (half-width about 0.032) lies below 0.93 with power above 0.99 |
| above-band SE ratio (P2's A1-form term added) | `se_ratio_leaves_band(..., "above")` | expected ratio at least 1.15 (the plan review's rough one-node reading on law Q with the atom is 1.14 to 1.45; the design test computes it) |
| fixed-bias truth substitution (Q2's pooled-tuner truth, Q3's respondent-tuner truth) | coverage of the substituted truth | expected coverage at most 0.88, the one declared floor, computed from the fixed bias in SEs `b` as `Φ(1.96 − b) − Φ(−1.96 − b)` (so `b ≥ 0.77`); at R = 3,600 the coverage's 99% interval has half-width about 0.014, so it lies below 0.92 with power above 0.99 |
| fold-average population-truth substitution (P4) | coverage of the population truth `Φ(θ0)` by the fold-average interval | expected coverage at most 0.88, computed as `2Φ(1.96 σ_Φ/σ_Ψ) − 1`, where `σ_Φ` is the SD of the reported fold-average curve and `σ_Ψ` that of the population curve `D_Φ + Φ' IF_θ`, both by quadrature, and checked against pilot replicates scored at `Φ(θ0)`. To first order `V⁻¹ Σ_v Φ(θ_{n,v}) − Φ(θ0) ≈ Φ' P_n IF_θ`, because each row lies in `V − 1` of the `V` training sets, so the fold-average estimate is centred on `Φ(θ0)` with spread `σ_Ψ/√n` while its interval is built from `σ_Φ`. The control reads below the band only when `σ_Φ/σ_Ψ ≤ 0.79`; the design test sets P4's law so that it is, or drops the control with its reading recorded |

### 5.1 S1 `mtp-tuning-extensions` (longitudinal)

Law Q of `mtp-tuning` with declared atoms in the node-2 dose given the history
(`tests/law_q_atoms.py`): law QA with one atom of mass 0.25 at 0 (P1, P2, P4), and law Q2A with atoms
at 0 and 1 of mass 0.15 each and a bounded `W` (P3; 2.1). Policy `Shift(1.0, cap=...)` at both
nodes.

| cell | construction | targeted controls |
| --- | --- | --- |
| P1 `population_quantile_atoms` | law QA, `LTMLE`, one fold, `DoseQuantile(0.6)` (A1, the atom held) | term-dropped; atom-rows-in-density (M75-a1 as a derived SE) |
| P2 `population_quantile_in_jump` | law QA, `LTMLE`, one fold, `DoseQuantile(q)` inside the jump (A2) | A1-form term added (above the band) |
| P3 `population_regression_atoms` | law Q2A, `LTMLE`, one fold, `LinearQuantileRegression(["W"])`, `c(H)` crossing `b_0 = 1` | term-dropped; atom-term-dropped |
| P4 `fold_average_quantile_atoms` | law QA, `LTMLE`, five folds, `DoseQuantile(0.6)` (A1) | population-truth (the fold-average row of the floor table) |
| P5 `fold_average_fitted` | law Q, `LTMLE`, five folds, a `FittedPolicy` that reads the outcome: `δ_v` solves the training rows' plug-in equation `mean Q_v(min(A + δ, cap), H) = τ` for a declared `τ`, a root rather than an optimum, so the fold policies differ at order `n^{-1/2}` | fold-map substitution: coverage of the mean under the full-sample fitted policy `Φ(δ_n)` with `δ_n` refitted on all rows, read as a fixed-bias control only if the pilots show expected coverage at most 0.88; otherwise none beyond the two standard ones. No population-truth control: the population target `Φ(δ(P)) = τ` is constant in `P`, so its curve is zero and the estimate is within `o_P(SE)` of `τ` (a toy check: with OLS `Q_v` and `δ_v = τ − mean_{−v}(Y)`, equal folds give `ψ̂ = τ` exactly). Scored at `τ` the control over-covers and cannot fail |
| P6 `fold_average_stopping` | law Q, `LTMLE`, five folds, `DoseQuantile(0.5)`, `stopping="sample_size"`, `step_bound=0.1` | none beyond the two standard ones (the rule moves no limit) |
| P7 `population_quantile_repeats` | law Q, `LTMLE`, five folds, classifier route, `DoseQuantile(0.5)`, `repeats=3` | none beyond the two standard ones |

Primary scenarios: P1 for `LTMLE` and `SDR`, 1,000 each. Truths by quadrature; P4 and P5 per
replicate.

Red-cell reading, declared before the run: a positive below the band on a cell whose term-dropped
control reads its expected ratio points to an under-counted term (atom term, density
normalisation); one above the band on P2 points to a nonzero A2 influence; a failing P6 or P7 points
to the per-fold rule or the repeat aggregate. The row's thread diagnoses cheaply on the committed
replicates and fixes code, never the band, under a fresh declaration (guide/studies.md, red cells).

CPU budget. `mtp-tuning`'s 22 CPU-h covered its primaries and 6 arms at R = 7,200, about 45,200 fits,
or 1.75 CPU-s per fit averaged over arms of which 4 of 6 were cross-fitted. Taking 1.0 CPU-s per
one-fold fit and 2.2 CPU-s per five-fold fit from that mix: P1 to P3 about 3 CPU-h, P4 to P6 about
7 CPU-h, P7 (three repeats) about 7 CPU-h, primaries about 0.6 CPU-h, pilots (7 × 800) about 3 CPU-h:
about 21 CPU-h. The pilots measure the per-fit seconds, and the brief restates the budget from them.

### 5.2 S2 `point-mtp-tuning` (point treatment)

Point law Q (`tests/law_q_point.py`) extended with three strata, a dose-dependent response, a
binary intermediate and the atom, each in its own scenario so that every other cell is the shipped
law. Q5's atom law keeps `θ0 < b_0`, so the atom is held (R-b3).

| cell | gated rows | construction | targeted controls |
| --- | --- | --- | --- |
| Q1 `population_quantile` | 1 | `TMLE`, one fold, `DoseQuantile(0.5)` (the base point fit, now covered) | term-dropped |
| Q2 `population_quantile_strata` | 4 | three strata, the stratum rows and the marginal mixture | term-dropped (each row); pooled-tuner truth (stratum rows, kept only where the fixed-bias floor of the control-power table holds, coverage at most 0.88) |
| Q3 `population_quantile_missing` | 1 | `delta=` with response depending on `A` | term-dropped; respondent-tuner truth |
| Q4 `population_quantile_intermediate` | 2 | `intermediate=Z`, both levels | term-dropped (each level) |
| Q5 `population_quantile_atoms` | 1 | an atom at the dose, A1 | term-dropped |
| Q6 `fold_average_fitted` | 1 | five folds, `FittedPolicy` with P5's root-finding fitter | none beyond the two standard ones, for P5's reason (the population target is the constant `τ`); the fold-map substitution of P5 only if its pilot reading meets the floor |

Red-cell reading, declared before the run: as S1's, and a stratum row failing alone points to the
stratum normalisation (M75-b2) or a thin stratum, read against its pilot `c`.

CPU budget: point fits about 0.4 CPU-s one-fold and 1.5 CPU-s five-fold, measured in the pilot;
6 arms at 3,600 about 4 CPU-h, primaries and pilots about 2 CPU-h: about 6 CPU-h.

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
| the support check | point: each stored map of `PolicySet.fold_policies` on every pooled row (section 3); the population target as shipped, through the stored in-sample map. A tuned or fitted regimen keeps the per-draw check |
| omitted-variable sensitivity | the "fold-tuned" refusal (`omitted_variable.py:516-544`) extends to a fitted policy set |
| `validation` on the fold-average target | unchanged (the shipped fold-average refusals) |
| `evalue` | as on the same composition with a declared cap: it reads the reported estimate and interval, which have the shipped shapes. Each new kind's row in the capability sweep pins its outcome |
| `marginal_sensitivity_bounds` | refused, `different_estimand`, no roadmap, by the shipped dose and policy refusal (`sensitivity/marginal.py:420-425`), unchanged |
| `simulated_confounding` (point) | supported, after a fix this row makes. At `197a7f5c` the shipped tuned fit meets an unplanned error on both targets (probe5): the metadata check `_validate_continuous_policy_state` (`sensitivity/_simulated_confounding_request.py:886-905`) re-derives the stored assignment with `branch.assign` on the declared policies, and an unresolved tuned cap raises. The check builds the expected assignment from the stored `PolicySet.fold_policies` (section 3): the in-sample map, with stratum maps under strata, for a population target, and each fold map applied to every row, one column per fold map and branch as `shifted` stores them, for a fold-average tuned or fitted policy; it maps each declared name to the fit's label at every read of the declared names (915-917, 954) and takes the expanded column count. It never refits a tuner or calls `fit`. Each cell's replay refits the declared estimator, so the tuner or `fit` is refitted on the perturbed data, with the same split, and the cell estimates the same kind of parameter on the perturbed law. Test T75-s1: the cells equal independent complete refits (as `test_simulated_confounding_policies.py:66`) for `shift+tuned`, `shift+tuned+atoms` and `shift+fitted`. `shift+tuned+strata` is supported as the shipped stratified policy cells are (`test_simulated_confounding_policies.py:58, 62`), with each stratum's tuner refitted per cell. `shift+tuned+missing` is supported with `observation_reads=` declared (the tuner reads every row, whose dose is observed) and meets `_MISSING_OUTCOME_REFUSAL` (F12) without it, unchanged. `cde+tuned` meets `_INTERMEDIATE_REFUSAL` (F15) on a treatment strength, unchanged |
| `simulated_confounding` (longitudinal) | the longitudinal rules (`_simulated_confounding_longitudinal.py:261`) read no regimen plan, and the replay refits the declared estimator with its regimen, so a tuned or fitted node is refitted per cell. The shipped panel refusals apply unchanged (a later covariate, `_LATER_COVARIATE_REFUSAL`; a mixed node, `_NODE_LAW_REFUSAL`, X66). T75-s1 runs `ltmle_tuned_atoms` and `ltmle_fitted` on a cross-fitted variant of the fixed panel the MTP sweep replays (`tests/unit/test_mtp_route_operations.py:134-155`; the shipped one is one-fold, where a fitted policy meets R-e4, and has no atoms); a failure there is a defect fixed in this row |
| `missingness_tilt` (newly reachable by part (c)) | refused, `implementation_gap`, X57, by the shipped dose refusal (`sensitivity/missingness.py:205-229`), unchanged |
| `positivity_report` and the truncation curves | the shipped dose answer: the curve refuses a policy fit whose ratio no `g(W)` bound reaches (`sensitivity/positivity.py:1347-1356`, `invalid_declaration`), unchanged; `positivity_report` reads the fitted ratio as now |
| `covariate_balance` | refused by the shipped continuous-treatment `DataError` (`sensitivity/balance.py:520`, "no treatment groups to compare"), unchanged, for every new kind (probe4) |
| `variable_importance` | not reachable: it fits each candidate as `treatment_kind="discrete"` (`variable_importance.py:588`), so no dose policy enters it. Its fold-policy refusals run first (`_refuse_fold_policy`, 546), unchanged |
| the full-refit bootstrap | population target: refits the tuner on each resample (shipped T-e8, `test_point_tuned_caps.py:563`), extended to strata, `delta=`, `intermediate=` and atoms by the sweep kinds; fold-average target and `FittedPolicy`: refused (R75-5, the shipped `inference_gap`) |
| `simultaneous=True` bands | supported: the shipped tuned fit returns `SimultaneousBands` on both targets (probe3), because the band reads the joint curve, which carries the tuning terms. The new kinds' curves carry their terms in the same matrix, and the sweep pins each kind |
| `diagnostics.tuning()` | new, supported; `tests/unit/test_tuning_diagnostics.py` |

Where a row says "the sweep pins", `tests/unit/test_capability_sweep.py` runs the operation on each
new kind and records supported or the refusal's code; the implementation writes the observed
answer into this table's docs counterpart (`scope-and-refusals.md`), and a refusal there must carry
its code, text and, for a gap code, its roadmap id.

New kinds in `KINDS` (`tests/unit/_capability_sweep_support.py:3199`): `shift+tuned`,
`shift+tuned+strata`, `shift+tuned+missing`, `cde+tuned`, `shift+tuned+atoms`, `shift+fitted`,
`ltmle_tuned_atoms`, `ltmle_fitted`, `ltmle_fold_average_stopping`, `ltmle_tuned_repeats`, each in
the plot result matrix (`tests/unit/test_plotting_result_matrix.py`) beside the `mtp/*` kinds.

## 7. Docs

| page | change |
| --- | --- |
| `docs/roadmap.md` | X75 leaves (delivered): its section at 1464-1480, the priority line at 74 and the index row at 105; the delivered-items page gains it, with part (c) narrowed to the missing outcome. X11's and X82's references to tuned maps re-read for fitted policies |
| `technical-reference/validation-methods.md:935, 3455, 3723` | the frozen-map and fold-tuned rows name fitted policies |
| `technical-reference/scope-and-refusals.md:171` | the omitted-variable "fold-tuned" row names fitted policies |
| `technical-reference/method-evidence/validation-grid.md`, `technical-reference/index.md:30` | the new support rows and the continuous-policy row |
| `technical-reference/scope-and-refusals.md:892-930` | the two tuned-cap tables: rows for atoms, strata, missing outcome, intermediate, `repeats` deleted or rewritten; R75-1 to R75-6; R-b3 named as the condition a tuned cap at atoms meets on each draw; the missing-treatment row points at the identification refusal |
| `technical-reference/longitudinal-tmle.md` "Modified treatment policies at a node" | atoms (2.1 with its conditions A3 and A4 and the diagnostic), fitted policies (2.5), targeting options (2.6), repeats (2.7) |
| `technical-reference/point-treatment-tmle.md` "Modified treatment policies", "Weights, strata, and clusters", "Missing outcomes and controlled direct effects" | the point parts, the stratum-caps marginal row and its label, the strata table row |
| `technical-reference/method-evidence/` | two new pages for S1 and S2, `index.md`, `evidence.md`, the red-cell ledger as results require |
| `user-guide/policies.md:110-126` | a tuned cap at a dose with atoms, with strata, missing outcomes and an intermediate; `FittedPolicy` in one paragraph with its fold-average meaning |
| `api/interventions.md`, `api/object-index.rst` | `FittedPolicy`, `TuningEdgeWarning` |
| `references.md` | Hjort and Pollard (arXiv:1107.3806) entry; the Hubbard entry gains Section 2.1's "arbitrarily dependent" locator |
| `interventions/tuning.py` and `_tuned_policies.py` module docstrings | the atom rule and the new compositions |

Run `python -m tests.docs_impact --worktree --body-file <draft>` before the PR (process step 6).

## 8. Order of work and dependencies

1. Part (a) core in `tuning.py` with T75-a1 to a8 (the other parts reuse its `atoms=` plumbing).
2. Parts (b), (c), (d) on the point path; (f) and (g) on the longitudinal path; (e) last, since it
   reuses the fold-plan machinery of both.
3. Implementation review; then S1 and S2 design review, pilots, declaration, runs; then the docs
   review and one cleverly-tmle PR.

No dependency on X80 or X81 (other estimators' files). Fix-18 (ratio default) touches the
classifier route's ratio learner; P7 runs on the classifier route, so if Fix-18's default change
merges first, P7 declares on the new default.

## 9. Open questions, with recommended answers

1. **The marginal row under strata.** Mixture of the stratum-cap parameters (recommended, 2.2;
   the plan review agreed), or the pooled-cap marginal parameter. The mixture is what the stratum
   construction means and is a well-defined policy; the pooled-cap row would need the stratum
   blocks to read a cap other than their own.
2. **May a fitted policy read the outcome?** Yes on the fold-average target (recommended; the plan
   review agreed): Hubbard et al., Sections 2 and 2.1, allow arbitrary dependence on the training
   rows, and condition (ii) is stated with its failure at a tie. R-e3 keeps refusing
   outcome-reading tuners, and its alternative names `FittedPolicy`.
3. **Edge cases (A3, A4).** Warn and report (recommended; the plan review agreed), not refuse: they
   are conditions on `P0`, like positivity, and a sample rule that refuses near an edge would be a
   data-dependent selection without a coverage result. A0 (R-b3) is a refusal on the draw, as
   shipped.
4. **`SupportBoundary` with a non-parametric learner at a dose with atoms, fold-average target.**
   Ships with part (a), reading experimental (2.1, last paragraph).
