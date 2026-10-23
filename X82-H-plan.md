# X82 part H plan: marginal sensitivity model (Γ) bounds for the point-treatment ATE and arm means (rev 2.6)

- Row: X82 part H (TRACKER row 31). Thread "Gamma sensitivity bounds (X82 part H)"
  (cmsg_01SGEzGjUnRawkmyRzYxJfL92srm2Wwou2fjop7Tmi2BH4), started 2026-10-22 19:30Z.
- Parent plan: `X82-plan.md` rev 5, sections 3.2 (Γ row), 5.12, 5.13, 7.1 (part H), 7.2 (SH),
  8.3 (coverage threshold), 10 (R4, R8), 11 (comparator).
- Contract source: `docs/roadmap.md` X82 table, row H, at cleverly-tmle main 67f86fd6.
- Branch: `claude/project-thread-8khsvc` in both repos.
- Downstream: X86 item (a2), the Γ bounds in the point-treatment notebook, waits on H and SH.

## 0. Rules that bind part H

| rule | source | consequence here |
| --- | --- | --- |
| code merges without waiting on studies | Eric 2026-10-22 00:26Z; parent 7 | H merges on fast tests, witnesses, mutation controls and review. Its interval prints descriptively until SH registers a row |
| a check over 20 refits is opt-in | Eric 01:51Z | H refits no estimator. It fits its own quantile and pseudo-outcome regressions once per Γ value, side and arm (section 3.4) |
| docs cite only the published version, read | parent 5.12, R8; AGENT-BRIEF "Citations" | until R8 lands, the docs cite Tan (2006) for the model and describe the estimator by its formulas, with no Dorn, Guo and Kallus locator. R8 lands as a docs-only edit, in H if it arrives before the merge, else in SH |
| refuse unsupported compositions by name | CLAUDE.md | section 4 lists each refusal and its owner |
| a nonzero witness or mutation control for each sign, mask, guard or block | CLAUDE.md | section 5 |
| linear-remainder audit | AGENT-BRIEF | section 3.6: no reduced regression on an estimated index, so no linear term |

## 1. Sources and read status

| source | status | used for |
| --- | --- | --- |
| Tan (2006), *JASA* 101(476), Section 4.2, eq. (9) | published, read (parent 5.12) | the model, cited in docs |
| Dorn and Guo (2023), *JASA* 118(544) | preprint read only (R4) | the sharp conditional bound (their Thm 1) as the quantile-balancing weight; plan reasoning only |
| Dorn, Guo and Kallus (2025), *JASA* 120(549), doi:10.1080/01621459.2024.2335588 | preprint read only (R4, arXiv v2) | the estimator of section 3; plan reasoning only, uncitable until R8 |
| R8: the DOI version of Dorn, Guo and Kallus | answered 2026-10-22 19:38Z by the local research session: the JASA version is closed access and no accepted manuscript was found, so it stays unread. From arXiv v2 (preprint, plan reasoning only): Def 1 the model; Prop 1 eqs (3)-(4) the sharp arm bound with `τ = Λ/(1+Λ)`; Prop 2 plug-in validity at any `Q̂`; Algorithm 1 the cross-fitted estimator; Eq 9 binary nuisances in closed form from `μ̂`; Thm 1 double sharpness/validity (Conditions 1-2: `E|Y|^q < ∞` for some `q > 2`, `η < e < 1 - η`); Cor 1 binary explicitly; Thm 3 eq (14) one-sided Wald, two-sided by intersecting `1 - α/2` regions; Thm 4 eq (15) validity without normality. General discrete `Y` (more than two values) is not covered | docs cite no DGK locator; they cite Tan (2006) and the authors' code as software, and state the conditions in their own words |
| the authors' code, `CausalML/DoublyValidDoublySharpSensitivity` @ 26cbbf6e (2024-03-22), files `simplified_dvds.R`, `DVDS.R` | read 2026-10-22 (public, cloned read-only) | confirms the formulas of 3.1 term by term (below), ships the binary branch, and is the comparator (section 7) |

The cloud session cannot reach arXiv or the publisher (proxy 403). Every formula below is
derived in this plan from standard steps (linear-programming duality, the AIPW influence function
of a mean of a fixed regression), so the code and tests do not depend on a locator.

The authors' replication code agrees with every formula here:

| this plan | authors' code (`simplified_dvds.R` @ 26cbbf6e) |
| --- | --- |
| curve `A Y + (1 - A) ρ + A (1 - e)/e (R(q) - ρ)` | `phi.continuous`: `Z*Y + (1-Z)*kappa + (1-e)/e*Z*(pseudo - kappa)` |
| `R(q) = q + Γ (Y - q)₊ - Γ^{-1} (Y - q)₋` | `pseudo = Y/Λ + (1 - 1/Λ) (Q + (Y - Q)₊/(1 - τ))`, the same function (`(1 - 1/Λ)(1 + Λ) = Λ - 1/Λ`) |
| `ρ = μ/Γ + (1 - 1/Γ) c(W)`, `c` the regression of the CVaR pseudo-outcome `q + (Y - q)₊/(1 - τ)` | `kappa = mu/Λ + (1 - 1/Λ) cvar` |
| lower side as the upper side of `-Y`; arm 0 with `1 - A`, `1 - e` | `phi1mins = -phi.continuous(X, -Y, Z, -mu1, e, Λ)`; `phi0plus = phi.continuous(X, Y, 1 - Z, mu0, 1 - e, Λ)` |
| binary `q = 1{μ > 1 - τ}`, `ρ = min(Γ μ, 1 - (1 - μ)/Γ)` | `dvds.binary`: `Q1plus = (mu1 > 1-tau)`, `kappa1plus = pmin(1 - 1/Λ + mu1/Λ, mu1*Λ)` |
| interval `[lower - z σ⁻, upper + z σ⁺]`, `z = Φ^{-1}(1 - α/2)` | `c = qnorm(1 - alpha/2)/sqrt(n)`, `lower.CI = mean - c sd`, `upper.CI = mean + c sd` |
| ATE upper `= ψ⁺_1 - ψ⁻_0` | `ATEplus = phi1plus - phi0mins` |

## 2. The model and the sharp bound

Binary treatment `A`, covariates `W`, outcome `Y`, and potential outcomes `Y(1)`, `Y(0)`.
`e(W) = P(A = 1 | W)`. Tan's marginal sensitivity model with parameter `Γ ≥ 1` (Λ in Tan) admits
any unobserved `U` with `(Y(1), Y(0)) ⊥ A | (W, U)` and

    Γ^{-1} ≤ [P(A = 1 | W, U) / P(A = 0 | W, U)] / [e(W) / (1 - e(W))] ≤ Γ.

The package names the parameter `gamma`. The API docstring states the Γ = Λ correspondence.

### 2.1 Arm mean of the treated arm

`E[Y(1)] = E[A Y] + E[(1 - A) Y(1)]`. Under the model, `E[Y(1) | A = 0, W] = E[w Y | A = 1, W]`
for a weight `w` with values in `[Γ^{-1}, Γ]` and `E[w | A = 1, W] = 1` (Bayes' rule on the odds
ratio). The sharp upper value is the linear program

    ρ⁺_1(W) = sup { E[w Y | A = 1, W] : Γ^{-1} ≤ w ≤ Γ, E[w | A = 1, W] = 1 }.

Its dual (standard LP duality) is

    ρ⁺_1(W) = min_q  q + E[ φ_Γ(Y - q) | A = 1, W ],   φ_Γ(u) = Γ u₊ - Γ^{-1} u₋.

Weak duality holds for every `q`: for feasible `w`, `E[wY] = q + E[w (Y - q)] ≤ q + E[φ_Γ(Y - q)]`.
The objective is convex in `q`. Its minimizer is any `τ`-quantile of `Y | A = 1, W` with
`τ = Γ / (1 + Γ)`, and the minimum equals the sup for any outcome law, discrete or continuous.

The upper bound of `E[Y(1)]` is `ψ⁺_1 = E[A Y + (1 - A) ρ⁺_1(W)]`. The lower bound applies the same
construction to `-Y` (so `τ = 1 / (1 + Γ)`). Arm 0 swaps the roles of the arms: `ψ⁺_0 = E[(1 - A) Y
+ A ρ⁺_0(W)]` with `ρ⁺_0` read from `Y | A = 0, W`. The ATE bounds are `[ψ⁻_1 - ψ⁺_0, ψ⁺_1 - ψ⁻_0]`,
the componentwise step of parent 5.12. At `Γ = 1` every bound equals the arm mean (`φ_1(u) = u`).

## 3. The estimator

### 3.1 Per side, per arm

For the treated-arm upper bound, write `R(q) = q(W) + φ_Γ(Y - q(W))` and `ρ(W) = E[R(q) | A = 1, W]`.
The estimator is cross-fitted, on the fit's folds:

    ψ̂⁺_1 = E_n[ A Y + (1 - A) ρ̂(W) + A (1 - ê(W)) / ê(W) · ( R(q̂) - ρ̂(W) ) ].

| nuisance | estimate | where it comes from |
| --- | --- | --- |
| `ê` | the fit's out-of-fold propensity, bounded at the fit's `g_bounds` | the fit (no refit) |
| `q̂` (continuous `Y`) | the conditional `τ`-quantile of `Y` given `W` among arm `a`, cross-fitted on the fit's folds | `quantile_learner=` (3.3) |
| `ρ̂` (continuous `Y`) | `μ̂/Γ + (1 - 1/Γ) ĉ(W)`: `μ̂` is the fit's out-of-fold initial outcome regression at arm `a` (unscaled), and `ĉ` regresses the CVaR pseudo-outcome `q̂ + (Y - q̂)₊/(1 - τ)` on `W` among arm `a`, squared loss, cross-fitted on the same folds, with `q̂` from the same training fold. This is the authors' decomposition; it reuses the fit's `μ̂`, so only the tail term is new | `pseudo_outcome_learner=` (3.3) |
| `q̂`, `ρ̂` (binary `Y`) | closed forms from the fit's out-of-fold initial `Q̂(a, W) = p̂`: `q̂ = 1{1 - p̂ < τ}`, `ρ̂ = Γ p̂` when `q̂ = 0`, `1 - (1 - p̂) / Γ` when `q̂ = 1`, i.e. `ρ̂ = min(Γ p̂, 1 - (1 - p̂)/Γ)` | the fit (no new learner) |

The influence curve of the side is the summand minus `ψ̂⁺_1`. Its standard error is
`influence_variance(curve, data.cluster)` (cluster as the unit is a standard step).

### 3.2 Why it is valid and sharp (plan reasoning; docs wait for R8)

- **Validity (any `q̄`).** For a fixed limit `q̄` of `q̂`, the summand is the AIPW function of the
  mean `E[A Y + (1 - A) E[R(q̄) | A = 1, W]]`. It is consistent if `ê` or `ρ̂` is consistent for its
  target, and that target is `≥ ψ⁺_1` by weak duality. This is the "doubly valid" property.
  Because `ρ̂ = μ̂/Γ + (1 - 1/Γ) ĉ` reuses the fit's `μ̂`, `ρ̂` is consistent only when both `μ̂`
  and `ĉ` are (review of rev 1.2).
- **Sharpness.** If `q̂` converges to the `τ`-quantile, the target equals `ψ⁺_1`. For continuous
  `Y`, `∂/∂q E[R(q) | A = 1, W] = 1 - Γ P(Y > q) - Γ^{-1} P(Y < q)` vanishes at the quantile, so the
  quantile error enters at second order (Neyman orthogonality). The remainder is
  `O(‖ê - e‖ ‖ρ̂ - ρ‖ + ‖q̂ - q‖²)`. This is the "doubly sharp" property.

### 3.3 Learners

| argument | default | reason |
| --- | --- | --- |
| `quantile_learner` | a discrete selector by cross-validated pinball loss over `QuantileRegressor(alpha=0, solver="highs")` (linear) and `HistGradientBoostingRegressor(loss="quantile", quantile=τ, max_depth=3, max_iter=200, early_stopping=True)` | sharpness needs a consistent quantile; the linear member is right on linear-location laws, the booster on others. The selector picks by the loss the quantile minimizes, so it is the standard discrete super learner with the pinball loss |
| `pseudo_outcome_learner` | the same two-member discrete selector by squared loss: `LinearRegression()` and the same `HistGradientBoostingRegressor` configuration with squared loss (review M2) | `c` is a conditional mean; the fit's own outcome learner works on the `[0, 1]` scale and the pseudo-outcome leaves it. A default super-learner library would cost about 60 fits of 30-120 s per call |

Selection: each candidate is cross-fitted on the fit's folds, the candidate with the lower
out-of-fold loss (pinball for `q`, squared for `c`) is kept, and its out-of-fold predictions are
used. The selection and its two risks are recorded in the result.

**Split quantile for the pseudo-outcome's training rows (review recommendation, adopted; rev 2.2).**
`ĉ` trains on `q̂ + (Y - q̂)₊/(1 - τ)`. For outer fold `k`, the other folds split by the parity of
their order: the quantile trains on one half and `ĉ` on the other half, with the quantile's
predictions there. Fold `k` reads that quantile and that `ĉ`. This is the authors' default split
(`DVDS.R`, `semiadaptive = FALSE`). Rev 2's `K (K - 1)` nested fits cost about 130 fits per side
at the default ten folds, which made the capability sweep too slow; the split costs `2 K` per
candidate and keeps every training pseudo-outcome out of its own quantile's training rows. A fit
with fewer than three folds gets its own five-fold split. The recording-learner test asserts the
disjointness.

A user learner is cloned per fold. The fitted quantile and pseudo-outcome learners are recorded
in the result (resolved parameters, as in A1's fingerprints).

### 3.4 API

```python
from cleverly.sensitivity import marginal_sensitivity_bounds

bounds = marginal_sensitivity_bounds(result, gamma=(1.0, 1.5, 2.0), estimand="ate", level=0.95)
bounds.rows        # one MarginalSensitivityRow per gamma
bounds.breakdown   # smallest grid gamma whose point bounds contain the null, or None
bounds.summary()
```

| object | fields |
| --- | --- |
| `MarginalSensitivityRow` (frozen) | `gamma`, `estimand`, `lower`, `upper`, `lower_std_error`, `upper_std_error`, `lower_limit`, `upper_limit`, `limit_reading` (registry sentence), `limit_descriptive` |
| `MarginalSensitivityBounds` (frozen) | `rows`, `estimand`, `level`, `null`, `breakdown` (point bounds), `limit_breakdown` (interval), `outcome_kind`, `quantile_learner`, `pseudo_outcome_learner` (resolved descriptions), `summary()` |

`estimand` takes `"ate"` and the fit's arm-mean names (`"ey1"`, `"ey0"`, or the fit's arm labels).
`gamma` accepts a float or a sequence of floats `≥ 1`; `gamma < 1` raises `ValueError`. Cost: one
set of nuisance fits per `Γ`, side and arm. `Γ = 1` needs none (the bounds equal the AIPW mean),
and the binary branch needs none at any `Γ`.

The interval is `[lower - z σ⁻, upper + z σ⁺]` with `z = Φ^{-1}(1 - (1 - level)/2)`. By the
union bound it covers the identified set `[ψ⁻, ψ⁺]` with asymptotic probability at least `level`.
The ATE side curves are the arm-side curves differenced (`ψ⁺_1 - ψ⁻_0` uses the curve of each), so
the delta step is linear.

### 3.5 Binary outcomes

The dual in 2.1 holds for any law, so the binary bound is sharp in the population. The estimator's
plug-in quantile `1{1 - p̂ < τ}` jumps where `p(a, W) = 1 - τ`. Under a margin condition
(`P(|p(a, W) - (1 - τ)| < t) = O(t)`), the plug-in threshold costs `O(‖p̂ - p‖²)`, a standard step
from the plug-in value of an optimal-rule threshold. Without that condition the bound stays valid
(any `q̄`) but may not be sharp, and the interval may cover a set wider than the sharp one.

Proposal: ship binary outcomes with the margin condition stated in the docs. The authors' code
ships the same binary branch (`dvds.binary`) and its simulations include a binary design
(`Simulations/dvds_output/binary_dvds.csv`), so the authors treat it as in scope. If R8 shows the
paper's theorem excludes discrete outcomes, the docs say the binary interval rests on the margin
argument above and on SH2, not on that theorem. Review question Q1.

### 3.6 Linear-remainder audit (M3)

No nuisance is fitted on an estimated index. `ê` is the fit's full mechanism. `q̂` and `ρ̂` regress
on `W` only, and the remainder is the product of 3.2. No linear term. One row is added to
`LINEAR-REMAINDER-AUDIT.md` with this reading.

## 4. Scope, sub-PRs and refusals

Coordinator 2026-10-22 19:36Z restated Eric's rule: fix within the row, and keep in a new row only
what has no known calculation. Every composition below with a standard step ships in part H.

| fit or request | step | sub-PR |
| --- | --- | --- |
| `TMLE` (including CV-TMLE fits) and `DRTMLE` (primary mechanism) point fits, two-arm treatment, Gaussian or binary outcome, complete data; arm means and ATE | sections 2-3 | H1 |
| clusters | the cluster-sum variance of the curve (cluster as the unit) | H1 |
| `repeats > 1` | per-draw bounds and curves, then the median rule of the other estimators (`inference.median_estimates`) per side | H1 |
| known mechanism | the declared `e`; validity then rests on `e` alone | H1 |
| multi-arm treatment: arm means, pairwise differences | indicator reduction: the model on the odds of `A = a` against `A ≠ a`, per arm. The docs state the per-arm model | H2 |
| ATT, ATC | `E[Y(0) | A = 1] = E[A ρ_0(W)] / P(A = 1)` with the arm-0 curve restricted to the conditioning arm and the share's influence (delta method) | H2 |
| RR (binary or nonnegative outcome) | the ratio of arm bounds, monotone in each arm: `RR⁺ = ψ⁺_1 / ψ⁻_0`, `RR⁻ = ψ⁻_1 / ψ⁺_0`; validity follows from the arm bounds; log-scale delta-method limits per end. No sharpness claim until R8 (as for the ATE) | H2 |
| OR (binary outcome) | the odds map is increasing, so `OR⁺ = odds(ψ⁺_1) / odds(ψ⁻_0)` and `OR⁻ = odds(ψ⁻_1) / odds(ψ⁺_0)`; log-scale delta-method limits per end; componentwise set, no sharpness claim | H2 |
| sampling weights | weighted means in every summand, weighted regressions (weighted estimating equation) | H2 |
| strata (stratum-conditional estimands) | the indicator `1{S = s}` times the curve over its share | H2 |
| missing outcome | stated assumption `Δ ⊥ Y | A, W` with `U` acting on `A` only (review of rev 1.2). The correction term reads `Δ / P(Δ = 1 | A, W)` from the fit's response mechanism; `q̂`, `ĉ` fit on observed rows | H2 |
| `CTMLE`, `AdaptiveIPTW` | their mechanism is selected or targeted, so `ê` does not estimate `e(W)`. One refit of the fit's treatment learner on every mechanism covariate, on the fit's folds, as part G2b-2 does (`omitted_variable._full_mechanism`) | H2 |
| intermediate (CDE) | refused: the model restricts `U` on `A` only; a bound for `Z`-`Y` confounding needs a second sensitivity parameter that no read source defines. `IMPLEMENTATION_GAP`, owner X87 (new, after beta) | - |
| longitudinal fits | refused: Tan (2025) gives population bounds only (parent 5.12). `IMPLEMENTATION_GAP`, owner X87 | - |
| missing treatment | refused: `U` acting on both `Δ_A` and `A` needs a joint model no read source defines. X87 | - |

**Review of rev 1.2 (2026-10-22 19:38Z).** The review accepts every H2 step above as standard,
including missing outcomes under the stated assumption, ratios and the full-mechanism refit, and
keeps X87 for CDE, missing treatment and longitudinal fits only. Ratios and multi-arm pairwise
differences are componentwise sets with no sharpness claim.
| continuous treatment, `policies=`, regimes, shifts, MSM | refused: the marginal sensitivity model is stated for a discrete treatment; a dose model is a different estimand. `DIFFERENT_ESTIMAND`, `NO_ALTERNATIVE` | - |
| fit with no inference | refused, as the E-value does | - |

Each refusal runs before any learner is fitted. H1 ships first; H2 follows in its own PR. SH's
cells use H1 configurations, so SH can run after H1.

**H2 as implemented (rev 2.6, cleverly-tmle branch `claude/x82-h2`).** Three departures from the
table above, each for review:

| item | table above | implemented | reason |
| --- | --- | --- | --- |
| `AdaptiveIPTW` | refit of the mechanism | `API_REDIRECTION` to `TMLE` (`OPERATION_REFUSALS["marginal_bounds"]`) | the fit has no outcome regression, and `ρ` needs `μ̂`. A refit of the mechanism alone does not supply it |
| ATT, ATC on more than two arms | H2 | `IMPLEMENTATION_GAP`, X87 (c) | the one-against-rest model bounds `E[Y(b) | A ≠ b, W]`. `att[a vs b]` needs `E[Y(b) | A = a, W]`, which that model does not restrict |
| a selecting `CTMLE` | refit | refit, and the bound waives the fit's `working_mechanism_plugin` or `generated_design_plugin` status | those statuses withhold the fit's interval because of its selected mechanism. The bound's curve reads the refitted mechanism and the fit's out-of-fold `μ̂`, so it does not read the selection. A per-arm outcome-adaptive fit has no learner on every covariate, so it is refused (`IMPLEMENTATION_GAP`, X82), as the omitted-variable bound refuses it |

Further choices: the summand is written once as `o_a + (1 - T_a) ρ + T_a w_Δ (1 - e)/e (R - ρ)`, with
`o_a = T_a (μ + w_Δ (Y - μ))` the observed-arm part and `w_Δ = Δ / P(Δ = 1 | A, W)` (one on
complete data). ATT is `E[o_1 - (s_0 - o_0)] / P(A = 1)`, ATC `E[(s_1 - o_1) - o_0] / P(A = 0)`.
Every mean is `E[m num] / E[m den]` with `m` the weight times the stratum indicator, and the curve
is `m (num - ψ den) / E[m den]`. A ratio's standard errors are on the log scale (`scale="log"`).
`estimand=None` on more than two arms reads the first reported contrast or mean. The limit rule
appends one feature per composition (`+multi_arm`, `+conditional`, `+ratio`, `+stratum`,
`+weighted`, `+missing_outcome`, `+refit_mechanism`), so no SH row covers a composition.

## 5. Tests (`tests/unit/test_marginal_sensitivity.py`)

| test | witness | mutation control |
| --- | --- | --- |
| LP duality | a finite law (`W` in 3 levels, `Y` in 5 levels): the dual value `min_q` over the support equals the LP optimum (scipy `linprog`) at Γ ∈ {1.3, 2, 4}, `rtol=1e-10` | `τ = 1/(1+Γ)` in the upper side gives a value below the LP optimum |
| weak duality | the dual value at the median `q` is ≥ the LP optimum, strictly at Γ = 2 | - |
| population estimator | the same finite law with exact `e`, `q`, `ρ` plugged into 3.1 with population weights reproduces `ψ⁺_1`, `ψ⁻_1`, `ψ⁺_0`, `ψ⁻_0` and the ATE bounds | weight `1/ê` in place of `(1 - ê)/ê` moves the value (nonzero gap asserted) |
| double validity | finite law, exact `e`, wrong `ρ` (constant): the population value still equals the target; exact `ρ`, wrong `e`: same | dropping the correction term with wrong `ρ` moves the value |
| orthogonality | continuous law (Gaussian `Y | A, W`, closed-form quantile): the population value at `q + δ` differs from the value at `q` by `O(δ²)` (ratio check at two `δ`) | `τ` swapped gives `O(δ)` |
| Γ = 1 | the bounds equal the cross-fitted AIPW mean computed independently, `rtol=1e-12` | - |
| binary closed form | `ρ̂ = min(Γp, 1 - (1 - p)/Γ)` equals the LP optimum for a Bernoulli law on a grid of `p` and Γ | the odds-form `Γp / (Γp + 1 - p)` differs (it is a different model) |
| monotone in Γ | on a fit, `lower` decreases and `upper` increases across a Γ grid | - |
| end to end (Gaussian, binary) | `n = 400` fits with explicit GLM learners, `estimand="ate"` and arm means; finite, ordered, interval contains bounds | - |
| clusters | a clustered fit's SE equals the cluster-sum variance of the curve | an i.i.d. SE differs on a law with cluster correlation |
| repeats | `repeats=3` applies the median rule per side | - |
| registry | with no row, `limit_descriptive` is True and the sentence is `DESCRIPTIVE_SENTENCE`; a patched row flips exactly its own rule | - |
| refusals | each row of section 4 raises `CapabilityError` with its reason before any learner fit (a learner that raises on `fit` proves the order) | - |
| capability sweep | the new instrument joins the capability sweep tables where the sweep lists sensitivity instruments | - |

Registry: instrument `msm_bound_limit`, rules `continuous` and `binary` (`+clustered` joins a
clustered fit).

## 6. Docs

- No sharpness claim for the ATE (or RR) set until R8 confirms it (review). The arm-mean bounds are
  sharp by 2.1. The docs name the Imbens and Manski (2004) interval for the parameter as the
  alternative that is not shipped.

- A new section in the sensitivity technical reference: the model (Tan 2006), the dual form, the
  estimator, the interval, the binary margin condition, the scope table, and "descriptive until
  study SH lands". Numpydoc on the new public objects, with an Example (explicit learners, `n=200`).
- `docs/roadmap.md`: X82 row H marked delivered in the part table, and the X87 row if reserved.
- Prose ledger refresh, `nox -s docs`.

## 7. Comparator

The authors' code is R (`simplified_dvds.R`, which needs `grf`, `dplyr`). H adds a parity
fixture: a shared data set and the nuisance arrays (`μ̂`, `ê`, `q̂`, `ĉ`) written by the Python test,
and the authors' `dvds.binary` and the curve of `phi.continuous` evaluated on those same arrays
(their learners replaced by the supplied arrays, so the comparison checks the estimator and not
grf). The R side runs in the R container as a queue item after H merges, and the fixture lands in
a follow-up. Until then a Python transcription of `dvds.binary` in the test, with its source
locator, is the fast-tier check. It never blocks (Theory and comparators).

## 8. Study SH (rev 2.5: declared after H1 merged as cleverly-tmle #425)

Rev 2.3 aligns SH with the SG registry design (`X82-SG-plan.md` rev 2, merged in cleverly-tmle
#417, #420, #422). A `VerdictEvidence` row names `interval_calibration` property cells, and
`tests/unit/test_sensitivity_limit_coverage_registry.py`-style tests check that each named cell
passed. A 180-of-200 count has no cell to name, so rev 2 section 8's count rule is replaced by
the shared calibration rule. That rule is stricter: it reads each end's SE ratio as well as its
coverage, on 4,000 draws per cell.

| element | rule |
| --- | --- |
| slug | `marginal-bound-limit-coverage`; code in `tests/studies/marginal_bound_{law,coverage,coverage_properties}.py`, design test `tests/unit/test_marginal_bound_coverage_design.py` |
| cells | SH1 (`continuous`), SH2 (`binary`) |
| law | `W` 20 iid standard normal columns: `W1`-`W4` carry the signal, `W5`-`W20` are weak confounders (coefficient 0.05, alternating sign) in both indices (parent 8.2 padding); `e(W) = expit(0.6 W1 - 0.4 W2 + 0.3 W3 + weak)` (99% of `e` in `[0.11, 0.89]`); SH1 `Y = 0.5 + A + eta_Y + N(0, 1)`; SH2 `Y ~ Bern(expit(-1.3 + 0.8 A + eta_Y))`, prevalence 0.33, with `eta_Y = 0.8 W1 + 0.5 W2 - 0.4 W4 + weak` |
| truth | the sharp ATE set at Γ = 1.5 from the observed law: Gaussian `rho = m ± sigma k(Γ)`, Bernoulli closed form; `(eta_A, eta_Y)` is bivariate normal, so a tensor Gauss-Legendre rule (1,000 nodes per axis on `[-9, 9]`) integrates it. The design test checks convergence (doubling the nodes moves no end by `1e-6`), agreement with 400,000 Monte Carlo draws (4 MC SE), and Γ = 1 equal to the ATE. SH1 set `[0.678, 1.322]`; SH2 set `[0.0341, 0.2508]` |
| configuration | `TMLE`, `n = 8,000` (rev 2.4, review M1), 5-fold cross-fitting, `random_state=0`; treatment `LogisticRegression(C=1e6)`; outcome `LinearRegression` with `q_bounds=(-12, 12)` (SH1) or `LogisticRegression(C=1e6)` (SH2); bounds at `(1.25, 1.5)` with the **default** quantile and tail learners. Every GLM, the conditional quantile and the tail regression are correctly specified (each is `eta_Y` plus a constant) |
| primary rows | `ate_lower`, `ate_upper` at Γ = 1.5: estimate = the end, SE = its reported SE, interval ± 1.959964 SE; 2,000 replicates per cell (rev 2.5, review S1) |
| sample size | `n = 8,000` (rev 2.5). An estimated quantile biases each end outward at second order. The bias scales like `1/sqrt(n)` in SD units: about 0.29 SD at `n = 2,000` and about 0.14 SD at `n = 8,000` in SH1 (pilot below). At 0.14 SD the expected coverage is about 0.948 |
| property family | `interval_calibration`, 6,800 draws per cell (rev 2.4, review M2); per end: `correctly_specified` (SE ratio and coverage intervals inside the calibration bands), `inflated_se_control` (SE x 1.5; SE ratio above the band), `wrong_gamma_control` (the Γ = 1.25 end read against the Γ = 1.5 truth; coverage interval below the band floor 0.92). The last kind is new: a clause in `calibration_verdicts` and in `calibration_rule` |
| control size | design test: on the first draw, each end's expected Γ = 1.25 coverage, `Φ(1.96 - d/se) - Φ(-1.96 - d/se)` with `d` the truth gap and `se` the reported SE, is below 0.5. Pilot: 0% (SH1) and 0.9% (SH2) of Γ = 1.25 set intervals covered the Γ = 1.5 set |
| joint set coverage | descriptive: the docs page reports the share of primary draws whose set interval `[lower − z se, upper + z se]` covers the sharp set |
| rule scope | the `continuous` rule covers the default learners only. `marginal_sensitivity_bounds` reads `continuous+custom_learners` when a caller passes either learner, so no row covers it. `binary` uses no extra learner |
| registry rows | `msm_bound_limit` / `continuous` and `binary`, each only if both of its `correctly_specified` cells pass; scope `TMLE`, cross-fitting `folds=5`, `n_min` 8,000, `covariates_per_row_max` 20 / 8,000 = 0.0025 (review M3), the cell's GLM learners, two arms, `ate` |
| budget | at `n = 8,000`: SH1 about 10 CPU-s per draw, SH2 about 1 CPU-s. 8,800 draws per cell (2,000 primary, 6,800 property): about 24.5 CPU-h for SH1 and 2.5 CPU-h for SH2 |
| pass probability | review M2: arm-pooled predictive family-wise pass probability of the four `correctly_specified` cells, from the pilots (SH1 at `n = 8,000`, 1,280 draws; SH2 at `n = 2,000` and `n = 8,000`, 3,000 draws), with 99% interval bands. 0.81 at 4,000 property draws, 0.94 at 6,000, 0.959 at 6,800, 0.976 at 8,000. 6,800 is the smallest multiple of 400 above 0.95 with a margin over simulation noise (6,400 gives 0.950). At the model's own truth (SE ratio 1, coverage 0.948) the pass probability is 0.999 |
| joint pass probability | review S1: the primary bias gate (99% interval of the standardized bias inside ±0.25) joins the property cells. The SH1 bias comes from the end minus the TMLE estimate on the same draw, which removes the draw error: −0.136 and +0.131 SD, with standard error 0.009 (320 draws at `n = 8,000`, per-draw SD of the difference 0.15 end SD). The SH1 SE ratio pools 1,600 draws (0.993). The family-wise pass probability of the four primary bias gates and the four `correctly_specified` cells is 0.925 at 1,600 primary replicates, 0.960 at 2,000, 0.970 at 2,400. 2,000 is the smallest multiple of 400 above 0.95 |
| red-cell reading | declared in `tests/canonical/marginal_bound_limit_coverage/regenerate.py`: a red positive cell is a defect suspect until diagnosed; an SE ratio above the band with coverage in band is conservative and leaves the rule descriptive; a control that does not detect leaves the primary verdict alone; nothing moves after a verdict is seen |

**Pilot (fresh seeds, not the study's).** SH1, 1,200 draws: SE ratio 1.006 (lower) and 0.994
(upper), coverage 0.936 and 0.935, bias −0.29 and +0.29 empirical SD (each end outward, the
second-order conservatism of weak duality). SH1 at Γ = 1: SE ratio 0.998, coverage 0.942. SH2,
2,000 draws: SE ratio 1.007 and 1.031, coverage 0.948 and 0.950. All four ends sit inside the
bands, with the SH2 upper SE ratio closest to its edge (1.07).

**Pilot at `n = 8,000` (rev 2.4, fresh seeds).** SH1, 1,280 draws: SE ratio 1.006 (lower) and
1.010 (upper), coverage 0.953 and 0.941, outward bias about 0.14 SD for each end after the shared
Γ = 1 draw error is removed. SH2, 1,000 draws: SE ratio 1.015 and 1.017, coverage 0.959 for each
end, bias −0.087 and +0.006 SD (−0.047 and +0.046 after the Γ = 1 draw error is removed). The
SH2 bias at `n = 2,000` was −0.096 and +0.126 SD.

## 9. Questions for the review

- Q1. Binary outcomes under the margin condition (3.5): ship, or refuse until R8?
- Q2. X87 (next free id, confirmed by the coordinator) holds only CDE, missing treatment and longitudinal Γ bounds. Is each of those truly without a known calculation, and is each H2 step above standard?
- Q3. The default quantile learner (3.3): is the two-member pinball selector enough, or should the
  default add a quantile forest-like member?
- Q4. Two SH cells instead of the parent's one: accepted cost (about 2 × 14 CPU-seconds per trial)?

## 10. Change log

| rev | change |
| --- | --- |
| 1.1 | authors' code read and mapped (section 1); CVaR decomposition of `ρ` |
| 1.2 | scope widened per the fix-within-row rule; H1/H2 split |
| 2.6 | H2 as implemented: AdaptiveIPTW redirected (no outcome regression), multi-arm ATT/ATC to X87 (c), selecting CTMLE status waived after the refit. Review (approve after H1-H2): closed-form Gamma = 2 witnesses for ATT and missing outcomes; a test that a selecting CTMLE's response model equals the ordinary fit's; an undefined ratio names the last defined gamma |
| 2.5 | re-review S1 (cleverly-tmle #441 comment 6353892521): 2,000 primary replicates from the joint primary and property pass probability (0.960) |
| 2.4 | design review of cleverly-tmle #427: M1 `n = 8,000` with its pilot; M2 6,800 property draws from the predictive pass probability, SH2 bias recorded; M3 `covariates_per_row_max` 0.0025 in the registry scope; M4 witness test of the `wrong_gamma_control` clause (merged in #427) |
| 2.3 | SH declared on the SG registry design: endpoint calibration cells (1,600 primary, 4,000 property draws), a wrong-gamma control kind, Gaussian-index law with quadrature truth, default learners and the `continuous+custom_learners` rule; pilot recorded |
| 2.2 | implementation: the authors' half split replaces the `K (K - 1)` nested quantile (cost); structural refusal is `different_estimand`; longitudinal refusal names F16 (which already owns Tan 2025 estimation), so X87 holds only CDE and missing treatment; H1 refusals of H2 compositions name X82; `gamma` defaults to `(1, 1.5, 2)` and `estimand` to `None` (the ATE) so the facade row needs no argument |
| 2.1 | review of rev 1.2: missing outcome (stated assumption) and OR back in H2; `μ̂` consistency note; R8 answer recorded (published version unreadable; preprint confirms binary) |
| 2 | review (plans #364 comment 6349617173, approve after M1, M2): M1 adopted with the RR and C-TMLE/AdaptiveIPTW exception argued in section 4; M2 adopted (two-member selector for `c`); nested quantile adopted; no ATE sharpness claim before R8; SH control reads the run's intervals; Imbens-Manski named in docs |
