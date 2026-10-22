# X82 part E plan: generated processes beyond the Gaussian ATE (rev 2)

Thread "Generated-outcome checks (X82 part E)", branch `claude/project-thread-uzyn34` in both
repos. Base: cleverly-tmle main `d3b76a06` (includes #397, parts C2 and C3). Parent plan:
`X82-plan.md` rev 5, sections 4.2.1 (bands), 5.5 (held design), 5.6 (plasmode), 7.1 row E.
Roadmap: `docs/roadmap.md` X82, "Parts C and E", rows E (b) to E (e).

## Rev 2: review (`X82-E-plan-review.md`, plans #346) taken in

Verdict approve. Section 9 answers: ship the identity link; a declared `phi` (printed in the
report); the DR-TMLE bias-interval fallback, with the probe numbers in the test docstring.

| item | where | how |
| --- | --- | --- |
| R1 held-design `att`/`atc` with a missing treatment | moved to E1 | refused before any refit (`IMPLEMENTATION_GAP`, X82); the plasmode reads them in E2 |
| R2 rows with an unrecorded treatment | E2 | a garbage-`Y` witness per admitted method: the estimate is bitwise unchanged; a method that reads them is refused |
| R3 longitudinal Monte Carlo truth | E4 | `N_truth` fixed in the request from a pilot and recorded; `Var_MC(T)` in the bias denominator; never resized inside a run |
| nit 1 cluster random intercept | E2 | optional `cluster_sd` (default 0) on the plasmode draw; truth unchanged |
| nit 2 registry scope | E1 | test: `rr` and `ey1` resolve to the same six rows as `ate` |
| nit 3 ratio failures | E1 | `psi <= 0` and a non-finite SE are both retained failures with their own message |
| nit 4 MTP off-support share | E3 | printed beside the reading |
| nit 5 E5 wording | E5 | the report says the perturbation acts at every node where the column appears |

E1 implementation: cleverly-tmle branch `claude/project-thread-uzyn34` (commit 5fced11e).

## 0. Rules that bind every sub-PR

| rule | source |
| --- | --- |
| Every new reading is judged by the bands of 4.2.1 and needs `R >= 400` for a verdict. Below 400 it prints at L1 | plan 4.2.1 |
| The held design reads bias for every target. It reads SE ratio and coverage only where the covariate part of the influence curve is identically 0 on the generated law. The code decides this from the generated law, not from the target name | plan 5.5.1 |
| The plasmode reads all three, because it resamples `W` | plan 5.6 |
| Every truth is a finite sum over the held rows (held design) or the support (plasmode). A Monte Carlo truth is allowed only where no finite sum exists, and then `sqrt(Var_MC(T)) <= 0.02 SD` and the bias denominator adds `Var_MC(T)` | plan 5.6, m10 |
| Each truth has a witness against an independent closed form, and each sign, mask and guard has a mutation control that fails when it is wrong | CLAUDE.md, scientific changes |
| A request that stays refused is refused before any refit, with a reason code and a roadmap id | roadmap X82 acceptance |
| No new registry row is needed: the six exact rows of Part A cover every new reading. The held-design rows keep `nodes={None}` | `_interpretation.py:596-688` |
| Opt-in: every generated-outcome and plasmode check stays outside `DEFAULT_TESTS` | plan Rev 4 |

## 1. What ships today (main `d3b76a06`)

| piece | state |
| --- | --- |
| `GaussianIndependentOutcome`, `GaussianAdjustmentOutcome` | point held design, `ate`/`att`/`atc`, binary treatment, Gaussian family, no `q_bounds`, no missing outcome, no intermediate, no MSM, no intervention axis (`refute.py:2346-2556`) |
| point plasmode (`_PlasmodeLaw`, `refute.py:3068-3152`) | the same targets; refuses clusters, missing treatment, strata, weights |
| `LogisticHazardOutcome`, `MultinomialHazardOutcome` | longitudinal held history on survival and competing fits (part C3), static regimens |
| longitudinal Gaussian held history | end-of-study and repeated, static regimens, binary 0/1 nodes (part C3) |
| longitudinal plasmode | refused (`_refuse_longitudinal_plasmode`) |
| `bootstrap_measurement_error` | point results only; strata variables refused |

Two defects found while reading, fixed in E1:

1. A ratio estimand never reaches the generated tests today (the additive guard refuses it). When
   E1 admits `rr` and `or`, the readings must use the inference scale: `log psi_r` with the
   log-scale `plugin_std_error`, against `log T`. Reading `psi_r` against a log-scale SE would
   make the SE ratio meaningless. A mutation control reads the natural scale and must fail.
2. `_covariate_part_vanishes` is called with constant arguments (`difference_contrast=True,
   effect_varies_with_covariates=False`), which was true only because the catalog had one
   process. E1 computes both arguments from the generated law.

## 2. Sub-PRs and order

| PR | content | depends on | roadmap rows closed |
| --- | --- | --- | --- |
| E1 | point families and arms: Bernoulli and bounded processes, per-arm effects, multi-arm treatment, levels (`ey`, `ey1`, `ey0`), ratios (`rr`, `or`); held design and plasmode for each; the scale fix and the covariate-part rule | - | E (b); E (c) ratios |
| E2 | observation and intermediate: missing outcome, missing treatment, controlled direct effect, `ey_obs`, `par`, `paf`, strata, clustered plasmode; the DR-TMLE non-H1 estimated-index witness | E1 | E (c) CDE; E (d) |
| E3 | interventions and MSM: point regimes, MTP (including a continuous treatment), IPSI and risk-ratio tilt (plasmode only), point MSM projection | E1 | E (c) MSM and interventions |
| E4 | longitudinal plasmode: frozen per-node kernels, every longitudinal policy, survival and competing kernels | E1 | plan 7.1 E "longitudinal plasmode" |
| E5 | `bootstrap_measurement_error` on longitudinal results and on strata variables | - | E (e) |

E2, E3 and E5 can run in parallel after E1. E4 is the largest and starts after E1. Each sub-PR
gets an Opus medium implementation review from the X82 planning thread.

## 3. E1: point families and arms

### 3.1 The catalog (`validation/outcome_processes.py`)

All point processes share one mean model `m(a, W)` and one arm term `c(a)`.

| field | meaning |
| --- | --- |
| `effect` | scalar: `c(a) = effect * code(a)`. Linear in the code, so it serves a continuous treatment too (E3) |
| `arm_effects` | optional mapping from arm label to effect: `c(a) = arm_effects[a]`. Every declared arm needs an entry; the reference arm may carry any value. Stored as a sorted tuple of pairs, so the declaration stays hashable |

New processes:

| process | law | family | mean `m(a, W)` |
| --- | --- | --- | --- |
| `BernoulliAdjustmentOutcome(intercept, effect, adjustment_scale, link, arm_effects)` | `Y ~ Bern(m(a, W))` | binomial | `link="logit"`: `expit(intercept + f(W) + c(a))`. `link="identity"`: `intercept + adjustment_scale (expit(s(W)) - 1/2) + c(a)` |
| `BoundedAdjustmentOutcome(intercept, effect, adjustment_scale, link, precision, arm_effects)` | `Y = lo + (hi - lo) Beta(m phi, (1 - m) phi)` on the fit's `q_bounds = (lo, hi)` | gaussian | `lo + (hi - lo) m(a, W)`, with `m` as in the Bernoulli row |
| `GaussianAdjustmentOutcome` | unchanged, plus `arm_effects` | gaussian | `f(W) + c(a) + mu` |

`f` is the shipped standardized sum (`standardized_sum`), and `s(W)` is the same sum with scale 1.
The identity link exists for one reason: its arm contrast is constant in `W`, so the held design
can read the SE ratio and the coverage on a binary outcome. Each identity-link draw checks that
`m(a, W_i)` lies in `[0, 1]` for every arm and every row, and refuses before any refit when it
does not (`invalid_declaration`). The Beta law has mean `m` exactly, so every truth stays a finite
sum. The independent declarations are `BernoulliAdjustmentOutcome(effect=0, adjustment_scale=0)`
and the bounded one with the same zeros; `dummy_outcome` accepts any process whose `independent`
property is true, as the hazard processes already do.

The bounded process is the generated law for a fit with `q_bounds`. Today such a fit is refused,
and every cross-fitted continuous fit must declare `q_bounds`, so this lifts the most common
refusal. The Gaussian process on a `q_bounds` fit stays refused (its support is the real line).

### 3.2 Targets and exact truths (held design)

`w_i` is the fit weight (1 when unweighted). `v` and `r` are the value and reference arms of the
parameter key.

| target | truth `T` on the held rows | covariate part 0 when |
| --- | --- | --- |
| `ate` (each arm pair) | `sum_i w_i (m(v, W_i) - m(r, W_i)) / sum_i w_i` | `m(v, W) - m(r, W)` is constant over the rows |
| `att`, `atc` | the same sum over the rows with `A_i = v` (`att`) or `A_i = r` (`atc`) | the same |
| `ey`, `ey1`, `ey0`, `ey[a]` | `sum_i w_i m(a, W_i) / sum_i w_i` | never on a nonconstant `m`; bias only |
| `rr` | `T_v / T_r`, both levels as above | never; bias only |
| `or` | `odds(T_v) / odds(T_r)` | never; bias only |

The test reads the constancy from the computed vector `m(v, W_i) - m(r, W_i)`: its range must be
at most `1e-12 * max(1, |T|)`. A logit-link process with a nonzero `effect` fails it; a Gaussian
process, an identity-link Bernoulli and the bounded identity link pass it.

Ratios read on the log scale: `log psi_r`, `se_r` (the fit's log-scale SE), `log T`. A refit with
`psi_r <= 0` is a retained failure.

### 3.3 Plasmode (`_PlasmodeLaw`)

| piece | E1 change |
| --- | --- |
| treatment model | binary: unchanged. Multi-arm: an unpenalized multinomial logistic regression of `A` on `W`, fitted once. Each probability is floored at the fit's lower `g` bound (or 0.01) and the row renormalized. The report prints the smallest probability after the floor |
| outcome | the declared process's `m(a*, W*)` and its own noise law |
| truth | the formulas of 3.2 with `W` uniform over the `n` support points. `att` weights row `i` by `g(v | W_i)`, `atc` by `g(r | W_i)` |
| readings | all three, on the inference scale |

The truth is exact: a finite sum over the support with the frozen `g`.

### 3.4 Refusals E1 keeps

| request | reason | roadmap |
| --- | --- | --- |
| a Gaussian process on a fit with `q_bounds` | its support is the real line; use the bounded process | - (`invalid_declaration`) |
| a process family that differs from the fit's family | the refit would fit another estimand | - |
| a continuous treatment on an arm target | no arm target exists; the policy targets come in E3 | X82 |
| everything E2, E3, E4 and E5 lift | unchanged until those PRs | X82 |

### 3.5 E1 tests

| test | witness | mutation control |
| --- | --- | --- |
| each truth of 3.2 | closed form: Gaussian `ate = arm_effects[v] - arm_effects[r]`; identity-link Bernoulli the same; logit link against a direct `np.mean(expit(...))` on a 3-row table worked by hand | swap `v` and `r`: the sign flips and the test fails; drop `w_i`: a weighted table fails |
| ATT and ATC populations | a 4-row table where treated and control rows have different `f(W)` under the logit link | use all rows: fails |
| covariate-part rule | identity link reads three readings; logit link reads bias only | force `True` on the logit link: the stub SE ratio leaves the band (as the B2 check) |
| ratio scale | a stub that returns the correct log-scale SE passes all three bands at `R=400` | read `psi_r` on the natural scale: the SE ratio leaves the band |
| multi-arm plasmode `g` | the floor holds and each row sums to 1 | - |
| plasmode `att` truth | exact sum with `g(v|W_i)` weights equals a Monte Carlo of 200,000 draws within 4 MC SE | weight by the empirical treated indicator: fails on a law where `g` varies |
| bounded draws | every draw lies in `[lo, hi]`; the draw mean converges to `lo + (hi-lo) m` | - |
| identity-link guard | a declaration that leaves `[0, 1]` on one row refuses before any refit | - |
| end to end | one real TMLE fit per family (binary outcome with identity link; bounded with cross-fitting; three-arm Gaussian) at `R=400`, three readings, `passed is True` | - |
| refusals | each 3.4 row refuses before any refit, with its code | - |

The end-to-end fits use GLM learners and `n <= 300`, so each costs a few seconds.

## 4. E2: observation and intermediate

| piece | held design | plasmode |
| --- | --- | --- |
| missing outcome (MAR) | keep `Delta`. The generated `Y'` reads `(W, A)` and fresh noise, so `Delta ⊥ Y' | (W, A)` holds whatever produced `Delta`. Truth on the complete law: 3.2 unchanged | `Delta*` from a frozen logistic model of `Delta` on `(W, A)`, clipped like `g` |
| missing treatment | keep the treatment-observation indicator; truth unchanged (the generated `Y'` of an unrecorded row is never read) | indicator from a frozen logistic model on `W` |
| controlled direct effect | keep `Z`. The process adds `intermediate_effect * Z`. `E[Y^{a,z}] = mean_i f(W_i) + c(a) + intermediate_effect z`, so the CDE contrast is `c(v) - c(r)`. Fresh noise keeps `Z ⊥ Y' | (W, A)` | `Z*` from a frozen logistic model of `Z` on `(W, A)` |
| `ey_obs`, `par`, `paf` | `ey_obs = sum_i w_i m(A_i, W_i) / sum w`. `par = ey_obs - ey[r]`; `paf = par / ey_obs`. Bias only (a `(W, A)` part remains) | `ey_obs` sums over arms with the frozen `g` |
| strata | each stratum's truth is the 3.2 sum over its rows | the same over the support rows of the stratum |
| clusters | held design unchanged | resample whole clusters with replacement; the frozen models are row models. Truth is the support sum weighted by how many rows each cluster holds |

**DR-TMLE witness (plan 5.13).** A plasmode on a `DRTMLE` fit can see the linear remainder only on a
generated law that is non-H1 with an estimated index. The witness uses law M of
`LINEAR-REMAINDER-AUDIT.md` section 3 rescaled to `n` small enough for the fast tier: a wrong GLM
outcome learner and a slow `g` learner with a deliberate level-set-breaking offset whose size is
chosen by a probe so that the predicted term is at least 0.5 SD at the test's `n`. The witness
asserts that the bias reading leaves its band, and its control with a known `g` passes. The probe
runs before the test is written; if the fast tier cannot afford `R = 400` refits, the test uses
the shipped `band_readings` on direct DR-TMLE fits of the plasmode draws at a smaller `R` and
asserts only the bias interval, which is valid at any `R`.

Refusals E2 keeps: a missing-outcome mechanism declared MNAR (no declaration exists; nothing to
refuse), and a weighted plasmode (rows drawn from the unweighted empirical law that keep their
weights describe a mixed law).

## 5. E3: interventions and MSM

| target | held design | plasmode |
| --- | --- | --- |
| `ey_regime`, `ate_regime` (rule reads `W`; known stochastic regime) | `sum_i w_i sum_a pi(a|W_i) m(a, W_i)`. Exact | the same over the support |
| `ey_policy`, `ate_policy` (MTP `d(A, W)`) | `sum_i w_i m(d(A_i, W_i), W_i)`: exact given the held natural `A`. `ate_policy` against the natural course has covariate part 0 when `m` is linear in `a` and `d` is a shift, so it reads all three there | binary or categorical: the frozen `g`. Continuous: a frozen Gaussian linear model of `A` on `W`. The truth is exact when `m` is linear in `a` and `d` is affine in `a`; otherwise a Monte Carlo truth with `N_truth` draws per support point, sized so `sqrt(Var_MC) <= 0.02 SD` |
| `ey_ipsi`, `ate_ipsi`, `ey_rr_tilt`, `ate_rr_tilt` | refused: the truth reads the true `g`, which the held design does not know | exact: `sum_i sum_a q_delta(a | W_i) m(a, W_i)` with the frozen `g` |
| point `msm` | the projection of the counterfactual means `m(a, W_i)` onto the working model, solved by an independent IRLS on the exact means (not the package's MSM code). Bias only | the same over the support |
| `ey_learned_rule` | stays refused here; part F's frozen-rule replay owns it (plan 7.1 F) | the same |

Witnesses: a linear MSM `beta_0 + beta_1 a` under the Gaussian process has `beta_1 = effect`
exactly; an IPSI truth on a 2-row table worked by hand; an MTP shift `a + delta` under a linear
`m` gives `ate_policy = effect * delta`. Mutation controls: use the observed `g` in place of the
tilted one (IPSI); drop the MSM weights `h(a, V)`.

**Amendment (2026-10-22, E3a review on cleverly-tmle #411).** E3 ships in two PRs. E3a (#411)
covers regimes, incremental tilts and point MSM coefficients. E3b covers modified treatment
policies, the continuous treatment and the risk-ratio tilt (plasmode only; X85 holds its typed
study requests). An MSM coefficient does not read bias only in the held design. Its rule reads the
coefficient's covariate part `e_j' M^-1 sum_a h m' phi (Q - m)` at each row, and the coefficient
reads all three readings when that part is constant. Under a Gaussian process and `MSM.linear()`
the slope's part is 0 at every row, so the slope reads all three. The intercept reads bias only.

## 6. E4: longitudinal plasmode

**Law (plan 5.6).** `W*` resampled. Each node draws `L_t` from a frozen GLM on the history
(Gaussian linear for a continuous column, logistic for binary, multinomial for categorical),
`A_t` from a frozen logistic (or multinomial) model on `H_t` clipped to the fit's `g` bounds,
`C_t` from a frozen logistic model, and the outcome from a declared process that reads
`(W, L_bar, A_bar)` with a declared treatment effect. Survival and competing fits use the hazard
processes of the catalog, extended to read `L_t` through a declared coefficient.

**Truth.** The sequential g-formula of the generated law for each declared policy (static,
dynamic, MTP, stochastic, incremental): exact enumeration when every time-varying node is
discrete; otherwise a Monte Carlo truth with `N_truth` histories per support point, sized to
`sqrt(Var_MC(T)) <= 0.02 SD` with `SD` taken from a pilot of the fit's own SE. The report prints
both bias-denominator terms.

**Witnesses.** A two-node binary panel enumerated by hand: the g-formula truth of a static and a
dynamic regimen. Mutation: a truth that ignores the `L_2` dependence on `A_1` (the naive
regression truth) differs from the g-formula truth by a declared margin, and the test fails on it.
Each policy kind gets one closed-form row.

**Registry.** The plasmode rows are unrestricted, so the readings print at L2 from merge (plan 6,
"live from the merge of the part that ships them").

## 7. E5: measurement-error bootstrap

| request | law | reading |
| --- | --- | --- |
| longitudinal result | perturb each declared node covariate column, at each node, with the declared noise; refit with frozen folds as part C1's bootstrap stability does | descriptive, as on point fits |
| strata variables | keep the reported strata at their recorded values; perturb only the other declared columns | descriptive; the report names the held strata columns |

No verdict: `bootstrap_measurement_error` stays descriptive (plan 4.2).

## 8. Docs per PR

Each PR updates `docs/technical-reference/validation-methods.md` (the generated-outcome and
plasmode tables), the `refute` docstring parameters, and `docs/roadmap.md` X82 "Parts C and E"
(remove the rows it closes). It runs `python -m tests.prose`, refreshes the ledger, and runs
`nox -s docs`. The last E PR removes "E" from the X82 parts table.

## 9. Open questions for the review

1. Is the identity-link Bernoulli worth shipping, or should a binary outcome read the SE ratio
   and coverage through the plasmode only? (Recommendation: ship it. It costs one branch, and it
   gives the held design an exact SE reference on the commonest outcome family.)
2. The bounded process uses a Beta law. Its variance depends on `phi`. Is a declared `phi`
   (default 20) enough, or should it match the fit's residual variance? (Recommendation:
   declared; the bands judge the estimator, not the resemblance.)
3. E2's DR-TMLE witness at fast-tier size: accept the bias-interval-only fallback if `R = 400`
   does not fit?
