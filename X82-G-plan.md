# X82 part G plan: E-value, omitted-variable bound and missingness tilt (rev 1)

- Row: X82 part G (TRACKER row 31). Thread "E-value and sensitivity bounds (X82 part G)"
  (cmsg_01SGEzGjUnRawkmyRzYxJfL9SNbmS1VGqTQkywVxNhruX6), started 2026-10-22 07:46Z.
- Parent plan: `X82-plan.md` rev 5, sections 5.9 to 5.11, 5.13, 6 (E-value, OVB and tilt rows),
  7.1 (part G), 7.2 (follow-up SG).
- Contract source: `docs/roadmap.md` X82 "Part G" tables at cleverly-tmle main cc213462 (#390).
- Branch: `claude/project-thread-2bgycm` in both repos.
- Absorbs: X9 (other linear functionals), X49 (CDE E-value), X50 (e), X51 (f), X65 (a) to (i).

## 0. Rules that bind every sub-PR

| rule | source | consequence here |
| --- | --- | --- |
| code merges without waiting on studies | Eric 2026-10-22 00:26Z; plan 7 | each sub-PR merges on fast tests, witnesses, mutation controls and review |
| every study-backed rule stays descriptive until its study lands | plan 5.9, 7.1 | every *new* confidence-limit reading prints at L1 with the sentence "the interval's coverage is not established for this fit; the registered coverage study is pending". The point readings are L1 by theorem and print as today |
| a check needing more than 20 refits stays opt-in | Eric 01:51Z | nothing in part G refits more than once by default (2.5 fits one extra outcome regression; the DR-TMLE and C-TMLE bound of section 3 refits one mechanism) |
| no compatibility code | CLAUDE.md | field additions and refusal removals change callers, tests and docs in the same PR |
| a nonzero witness or mutation control for each sign, mask, guard or block | CLAUDE.md | listed per item below |
| refused requests keep a refusal that names their real owner | plan 7.3 | (d) names X61, (g) names X63, ATT/ATC on binomial and longitudinal contrasts stay F34/F16 |

### 0.1 How "descriptive limit" is represented

`EValue` and `SensitivityBounds` gain one field each, `limit_evidence: str | None`.

| value | meaning | printed |
| --- | --- | --- |
| `None` | the configuration is one the shipped evidence already covers (today's branches, unchanged) | as today |
| a sentence | a part G configuration whose interval has no registered coverage cell | the limit numbers print, followed by the sentence; `to_dict()` carries it |

SG later sets the field to `None` for the configurations its cells cover. No configuration
moves from `None` to a sentence: the shipped branches keep their evidence.

## 1. Sub-PRs

Part G is three independent code areas. One PR each keeps every review under one theory topic.

| PR | content | depends on | size estimate |
| --- | --- | --- | --- |
| G1 | E-value: CDE per-arm bound (X49), derived RR for C-TMLE and DR-TMLE (X65 c) and for the CDE (X65 e), stratum-conditional E-value (X65 b), standardized E-value with a response mechanism (X65 a), point-treatment `TimeToEvent` risk-ratio E-value at a horizon (plan 5.9) | X82 A1 | medium |
| G2 | OVB: stratum-conditional bound (X65 b), `repeats > 1` (X65 f), response mechanism, missing treatment, intermediate, `regime`, `shift` and `msm` axes (X9), DR-TMLE and C-TMLE point bound (X50 e, X51 f) | X82 A1 | large. May split into G2a (b, f, DR/C-TMLE) and G2b (new representers) at review |
| G3 | tilt: natural-course mean (X65 h), ratio, regime mean and MSM coefficient (X65 i) | X82 A1 | small |

Order: G1, G3, G2 (G2 is the largest and carries the most theory). Each opens as soon as it is
green and reviewed. The roadmap edit of each PR removes the delivered rows from the X82 part G
tables, and each refusal it lifts disappears with its constant.

## 2. G1: E-value

### 2.1 CDE per-arm bound (X49)

Contract: roadmap "Controlled direct effect" table (Ding and VanderWeele 2016, eAppendix
Proposition A.2; Smith, Mathur and VanderWeele 2021, Result 1).

| item | implementation |
| --- | --- |
| scope | a point fit with `intermediate=` (binary `Z`, level `z` = `result.intermediate_value`), arm contrasts `rr` (reported), `ate` (derived RR, 2.3; else fixed-baseline), `or` (sqrt), Gaussian `ate` (standardized) |
| inversion | the branch's ratio `RR` and interval as today; then `point = evalue_from_rr(sqrt(RR))`, `limit = evalue_from_rr(sqrt(limit nearest null))`. `risk_ratio` and `risk_ratio_ci` stay the CDE ratio |
| new field | `EValue.bias_factor: Literal["single", "per_arm_product"]`; summary names the reading: "the E-value is the equal strength of four associations, two per arm: U with the cell (A = a, Z = z) and U with Y in each arm" |
| conditions printed | `Y_az ⊥ A | W, U`, `Y_az ⊥ Z | A, W, U`, `U` a baseline latent not affected by `A`, positivity given `(W, U)` |
| limit | `limit_evidence` sentence (no CDE coverage cell yet) |
| removed | `_DIRECT_EFFECT_REFUSAL` |

Tests (`tests/unit/test_evalue_direct_effect.py`):

| test | witness | mutation control |
| --- | --- | --- |
| product bound | a finite law (binary `U`, `A`, `Z`, `Y`, no `W`) with exact enumeration: the bias ratio `RR_obs / RR_true` exceeds the single bounding factor at the larger arm's strengths and is at most the product `BF_a · BF_a'` | the same law with arm `a'` read in the same direction as arm `a` (ratio not reciprocal) violates the bound |
| inversion | equal strengths `E` give `BF(E, E)^2 = sqrt(RR)^2` at `E = evalue_from_rr(sqrt(RR))` to `rtol=1e-12` | an inversion of `RR` instead of `sqrt(RR)` returns a larger E-value and fails |
| end to end | a CDE fit returns `bias_factor="per_arm_product"` and the sqrt inversion of its reported `rr` | - |

### 2.2 Derived RR of a CDE (X65 e)

`_derived_risk_ratio` passes `intermediate_value=result.intermediate_value` to `retarget`.
Witness: the derived `rr` equals the `rr` of a same-seed fit that requested `("ate", "rr")`,
`rtol=1e-10`. Mutation control: a retarget without the level raises (today's `DataError` in
`clever_covariate_inputs`), so the test pins that the level reaches the call.

### 2.3 Derived RR for C-TMLE and DR-TMLE (X65 c)

`_risk_ratio_refusal` drops the `method != "tmle"` gate for each method that passes a same-seed
equality witness: a fit with `("ate",)` then `evalue(result)` (derived) equals a same-seed fit
with `("ate", "rr")` then `evalue(result, "rr")`, point and interval, `rtol=1e-10`. The witness
runs per C-TMLE strategy family (`greedy` selector path, per-arm `oat`, `derivative`) and per
DR-TMLE mechanism setting (estimated, known). A method or strategy that fails its witness keeps
the refusal with the reason it fails, named X82.

The derived ratio inherits the inference status of the retargeted estimate. Limits:

| fit | limit reading |
| --- | --- |
| C-TMLE selector paths, shared `oat` (no interval) | refused today by `_evalue_inference_refusal`; stays |
| C-TMLE per-arm `oat` admitted by `per_arm_parametric_support`, `derivative` | `limit_evidence` sentence |
| DR-TMLE, known mechanism (H2) | `limit_evidence` sentence |
| DR-TMLE, estimated mechanism | `limit_evidence` sentence plus "DR-TMLE with an estimated mechanism has a linear remainder (`LINEAR-REMAINDER-AUDIT.md`), so its interval is descriptive" (plan 5.13 footnote 12) |

### 2.4 Stratum-conditional E-value and derived RR (X65 b)

A stratum-conditional key (`key.stratum is not None`) runs the marginal branch on the stratum:

| branch | in the stratum |
| --- | --- |
| reported `rr[s]` | as today, on that estimate |
| fixed-baseline `ate[s]` | reference mean `ey<ref>[s]` of the same stratum |
| Gaussian `ate[s]` | `sd(Y)` over the stratum's observed rows (weighted as today) |
| derived `rr[s]` | retarget with `estimands=("rr",)` on the fit's strata; the stratum alias is read from the retargeted report. If `retarget` does not carry strata, this branch keeps a refusal naming X82 and G1 records why |

Witness: a fit with one stratum level holding every row reproduces the marginal E-value exactly
(the acceptance item). Nonzero witness: two strata with different `sd(Y)` give different Gaussian
E-values, and a mutation reading the marginal `sd(Y)` fails it. Limits: `limit_evidence`.

### 2.5 Standardized E-value with a response mechanism (X65 a)

`sd = {Ê[Y²] - Ê[Y]²}^{1/2}` with both means natural-course means under MAR:
`Ê[Y] = E_n[Δ Y + (1 - Δ) Q̄*(A, W)]` from the fit's targeted regression, and `Ê[Y²]` from one
extra regression `Q̄₂(A, W) = E[Y² | A, W, Δ = 1]` fitted with the fit's outcome learner and fold
plan, then the shipped natural-course fluctuation with the fit's response mechanism and the
fixed `q_bounds` of the fit. One extra learner fit, so the call is `refit`-class in the capability
row. The plug-in variance is clipped at 0 and refused when not positive.

Witness: with no missing outcome (`Δ ≡ 1`) the plug-in equals the population SD of the rows
(`ddof=0` form noted), and the gaussian branch reports the documented `ddof` choice. Nonzero
witness: a MAR law where respondents' SD differs from the population SD by a known amount; the
plug-in recovers the population value within Monte Carlo tolerance at large `n` (`n = 20,000`,
fixed seed), and a mutation using respondents' SD fails. The note says the conversion uses a
plug-in SD whose sampling error the interval ignores, as the shipped Gaussian branch does.

### 2.6 `TimeToEvent` risk ratio at a horizon (plan 5.9)

`evalue(result, estimand)` accepts a longitudinal survival result whose data came from
`TimeToEvent` (one baseline treatment node, no time-varying covariate) when `estimand` names a
ratio estimate the caller built with `result.ratio(numerator, denominator, kind="rr")`, or the
pair `(numerator, denominator)` of two `risk_regimen` levels at one horizon. The E-value reads that
ratio and its log-scale interval. The report declares the reading: "`1(T ≤ t)` is a binary
outcome; the bound needs `U` to confound treatment and event only, with censoring at random given
`(A, W)`". Cause-specific cumulative incidence: the same reading, with "event of this cause".

Refused: any other longitudinal result (F16, R3), and `kind="or"` on a survival ratio (no
reviewed conversion; question 5). Limits:
`limit_evidence` (no registered survival risk-ratio coverage cell in this form).

Witness: on a `TimeToEvent` fit, the E-value equals `evalue_from_rr` of `result.ratio(...)` and
its lower limit. Refusal witness: a `LongitudinalTreatment` fit with a time-varying covariate
refuses and names F16.

### 2.7 Stays refused

| request | owner | reason |
| --- | --- | --- |
| derived RR after fold evaluation (X65 d) | X61 (c) | the fold-evaluated ratio does not exist until X61 (c) |
| ATT, ATC E-value on a binomial outcome | F34 | R7 |
| regime, policy, incremental, longitudinal regimen contrasts | F34, F16 | R3 |

## 3. G2: omitted-variable bound

Common structure: each new configuration supplies `(representer α, m(O, α), σ² element)` to
`_elements_for`, which keeps the doubly robust `ν²` estimator `E_n[2 m(O, α̂) - α̂²]` and its
curve. Each representer is read off the fit's own clever covariate (`build_submodel`), as today.
Limits get `limit_evidence` in every new configuration.

| configuration | representer `α` | `m(O, α)` | `σ²` element | extra term in the curve |
| --- | --- | --- | --- | --- |
| response mechanism (arm axis) | the clever covariate with `Δ / π(A, W)` (the shipped `h`) | as today: the counterfactual columns at each arm | `Δ (Y - Q̄)²` over every row (mean over `n`, not over respondents) | none beyond today's |
| missing treatment (composite) | `Δ_A 1{A = a} / P(A = a, Δ_A = 1 | W)` per arm, from the composite clever covariate | as today | as today | none |
| intermediate at level `z` | `1{A = a} 1{Z = z} Δ / (g_a q_z π_a)` (the shipped CDE `h`) | the counterfactual columns at `(a, z)` | `1{Z = z} Δ (Y - Q̄)²`? To be settled in G2 design: the theorem's `σ²` is over the long regression's residual on all rows | none |
| `regime` axis (deterministic rule `d`) | `1{A = d(W)} / g(d(W) | W)` (clever covariate of the regime) | `α` at `A = d(W)` | as today | none |
| `shift` axis | the density ratio of the shift's clever covariate | `α` at the shifted dose | as today | none |
| `msm` axis, coefficient `j` | row `j` of `M⁻¹ h(A) φ(A) / g(A | W)` (the projection's clever covariate, normalized by the fixed working-model information `M`) | `α` at each arm, summed with the MSM's weights | as today | the influence of `M̂` (a fixed-dimension stack), as the ATT's share term |
| stratum `s` (X65 b) | `α` restricted to `s`; the bound is the marginal one within the stratum | as the marginal | within the stratum | the share `p_s` term, as the ATT's |
| `repeats > 1` (X65 f) | per draw | per draw | per draw | the point is the median over draws of `σ²`, `ν²` and the bound; the curve is the mean of the per-draw curves (they share one first-order limit, the contract's condition) |

The joint-strength reading for the response, missing-treatment and intermediate rows is printed:
"`cf_d` measures a joint strength over the treatment mechanism and the <response | recording |
intermediate> mechanism". `benchmark` drops covariates from every mechanism the representer reads,
so it measures that same joint strength.

DR-TMLE and C-TMLE (X50 e, X51 f): a new keyword `assume_consistent_mechanism=True` on
`omitted_variable_bounds` (default `False` keeps the refusal, now with the remedy). With it, the
representer comes from a full-covariate mechanism (DR-TMLE: its primary `g`; C-TMLE: one refit of
the fit's `g` learner on every covariate), `σ²` from the fit's targeted `Q̄`, and the bound is
recentred on the fit's point. Point bound only: no limits (DR-TMLE is linear-remainder exposed;
C-TMLE has no derived `ν²` curve under selection). The report names both assumptions.

Stays refused: `ipsi` (estimand reads `g`), longitudinal fits (F16, R3), learned rules (X11 n),
benchmark dropping every covariate (X63 c).

Tests: per configuration, (1) an exact finite-support law where `E[m(O, α)] = E[α₀ α]` holds for
the representer to `rtol=1e-12`; (2) a nonzero witness for each weight zero off its support
(`Δ`, `1{Z = z}`, `Δ_A`, `1{A = d(W)}`) with a mutation that drops it; (3) one stratum reproduces
the marginal bound; one repeat reproduces the shipped bound; (4) the curve against a Gateaux
derivative where a new term enters (stratum share, MSM `M̂`).

## 4. G3: missingness tilt

| request | point curve | spread |
| --- | --- | --- |
| natural-course mean `ey_obs` (X65 h) | `E_n[Δ Y + (1 - Δ) Q̄_γ(A, W)]`, `Q̄_γ = expit(logit Q̄* + γ)` on the `[0, 1]` scale | `gamma = 0`: the fit's interval under the ordinary names. `gamma ≠ 0`: `plugin_std_err`, `plugin_interval_*`, centred on the tilted point, no interval claimed (X57 d) |
| ratio `rr`, `or` (X65 i) | the ratio of the tilted arm means | delta method on the tilted means with the MAR curves, under the `plugin_` names at `gamma ≠ 0` |
| regime mean (X65 i) | `E_n[Q̄_γ(d(W), W)]` with `π` at `d(W)` (indicator reduction) | as above |
| MSM coefficient (X65 i) | the fixed projection of the tilted arm means | as above |

`tipping_gamma` keeps `use_ci=True` refused for these targets (no interval claimed at
`gamma ≠ 0`); the point search answers.

Tests: at `gamma = 0` each new curve equals the fit's reported estimate to `rtol=1e-12`; a nonzero
witness where `π < 1` on some rows and a mutation that tilts the observed rows too; the MSM
projection against a hand computation on a two-arm saturated MSM (where the coefficient equals the
arm-mean contrast).

## 5. Docs per PR

`docs/technical-reference/validation-methods.md` (E-value, OVB and tilt sections),
`docs/technical-reference/evidence.md` rows, the sensitivity guide pages that print these
outputs, `docs/roadmap.md` X82 part G tables (remove delivered rows; repoint (d) to X61 and (g)
to X63 in X61/X63 text). Prose ledger per CLAUDE.md. `nox -s docs`.

## 6. Follow-up SG (after G1 to G3 merge)

One 200-trial coverage cell per new interval claim, declared in its own short study with a design
test and a design review, run by a Sonnet runner. Candidate cells (to be pruned at SG design):

| cell | claim |
| --- | --- |
| E1 | CDE E-value limit: coverage of the CDE `rr` interval, binomial, GLM nuisances |
| E2 | derived RR limit under per-arm `oat` C-TMLE |
| E3 | stratum `rr[s]` coverage |
| E4 | `TimeToEvent` risk-ratio coverage at one horizon |
| O1 to O4 | OVB limits: response, intermediate, regime, MSM (coverage of the bound's one-sided limits at a known `cf` on a latent law, as the shipped OVB study does) |

Cells whose claims an existing registered study already covers (for example the shipped CDE `rr`
coverage, if registered) are replaced by a registry pointer, not rerun.

## 7. Questions for the review

1. Section 2.5: is one extra outcome regression (refit-class, 1 learner fit) acceptable as the default, or
   should the standardized E-value with a response mechanism be opt-in? It is below the 20-refit cap.
2. Section 3, intermediate row: the right `σ²` element. The long regression is `E[Y | A, Z, W, Δ = 1]` and
   only `Z = z` rows enter the functional; is `σ²` the residual variance over the `Z = z, Δ = 1`
   rows (with the representer's support) or over all `Δ = 1` rows?
3. Section 3, MSM row: confirm the `M̂` influence term is needed when the MSM design matrix `M` is a fixed
   function of declared arm weights (then `M` is not estimated and the term is zero).
4. Section 3, DR-TMLE/C-TMLE: keyword name and whether C-TMLE's full-covariate `g` refit is the right
   representer source, versus refusing C-TMLE strategies that never fit a full-covariate `g`.
5. Section 2.6: refuse `or` on a survival ratio, or allow the sqrt conversion with its approximation note.
