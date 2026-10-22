# X82 part G plan: E-value, omitted-variable bound and missingness tilt (rev 2)

- Row: X82 part G (TRACKER row 31). Thread "E-value and sensitivity bounds (X82 part G)"
  (cmsg_01SGEzGjUnRawkmyRzYxJfL9SNbmS1VGqTQkywVxNhruX6), started 2026-10-22 07:46Z.
- Parent plan: `X82-plan.md` rev 5, sections 5.9 to 5.11, 5.13, 6 (E-value, OVB and tilt rows),
  7.1 (part G), 7.2 (follow-up SG).
- Contract source: `docs/roadmap.md` X82 "Part G" tables at cleverly-tmle main cc213462 (#390).
- Branch: `claude/project-thread-2bgycm` in both repos.
- Absorbs: X9 (other linear functionals), X49 (CDE E-value), X50 (e), X51 (f), X65 (a) to (i).
- Rev 2 (2026-10-22): applies the review `X82-G-plan-review.md` (plans #335): B1, M1 to M4, m1 to
  m7, and the answers to section 7. Section 2 records G1 as built. The change log is section 8.

## 0. Rules that bind every sub-PR

| rule | source | consequence here |
| --- | --- | --- |
| code merges without waiting on studies | Eric 2026-10-22 00:26Z; plan 7 | each sub-PR merges on fast tests, witnesses, mutation controls and review |
| every study-backed rule stays descriptive until its study lands | plan 5.9, 7.1 | every *new* confidence-limit reading resolves through the A1 registry (0.1). With no row it prints `DESCRIPTIVE_SENTENCE`. The point readings are L1 by theorem and print as today |
| a check needing more than 20 refits stays opt-in | Eric 01:51Z | nothing in part G refits more than once by default (2.5 fits one extra outcome regression; the DR-TMLE and C-TMLE bound of section 3 refits one mechanism) |
| no compatibility code | CLAUDE.md | field additions and refusal removals change callers, tests and docs in the same PR |
| a nonzero witness or mutation control for each sign, mask, guard or block | CLAUDE.md | listed per item below |
| refused requests keep a refusal that names their real owner | plan 7.3 | (d) names X61, (g) names X63, ATT/ATC on binomial and longitudinal contrasts stay F34/F16 |

### 0.1 How "descriptive limit" is represented (B1)

Each new confidence-limit reading calls `_interpretation.resolve(instrument, rule, fit)`. The
registry row's sentence is the only interpretation text the reading prints.

| sub-PR | instrument | rules (one per configuration; two on one fit join with `+`) |
| --- | --- | --- |
| G1 | `evalue_limit` | `cde`, `stratum`, `response_sd`, `derived_collaborative_tmle`, `derived_drtmle`, `time_to_event` |
| G2 | `ovb_limit` | `response`, `missing_treatment`, `intermediate`, `regime`, `shift`, `msm`, `stratum`, `repeats` |
| G3 | `tilt_limit` | none: G3 claims no interval at `gamma != 0` (section 4) |

The shipped branches do not call `resolve`, so they keep today's output. With no row, a reading
prints `DESCRIPTIVE_SENTENCE` and the result says so (`EValue.limit_reading`,
`EValue.limit_descriptive`; the OVB result gets the same pair). SG adds rows only. The
empty-registry test covers every rule above, and a patched row flips exactly its own rule.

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
| conditions printed | `Y_az ⊥ A | W, U`, `Y_az ⊥ Z | A, W, U`, `U` a baseline latent not affected by `A`, positivity given `(W, U)`, no confounder of `Z` and `Y` that `A` affects (m1) |
| composition (M4) | first the shipped scale conversion, then the per-arm square root: `rr` inverts `sqrt(RR)`; a common-outcome `or` inverts `OR^{1/4}`; a Gaussian `ate` inverts `exp(0.905 d)^{1/2}`. The shipped OR branch has no rare-outcome path in code (only the docstring names one), so G1 tests the common path |
| limit | `evalue_limit` / `cde` (0.1) |
| removed | `_DIRECT_EFFECT_REFUSAL` |

Tests (`tests/unit/test_evalue_part_g.py`, as built):

| test | witness | mutation control |
| --- | --- | --- |
| product bound | a finite law (binary `U`, `A`, `Z`, `Y`, no `W`) with exact enumeration: the bias ratio `RR_obs / RR_true` exceeds the single bounding factor at the larger arm's strengths and is at most the product `BF_a · BF_a'` | the same law with arm `a'` read in the same direction as arm `a` (ratio not reciprocal) violates the bound |
| inversion | equal strengths `E` give `BF(E, E)^2 = RR` at `E = evalue_from_rr(sqrt(RR))` to `rtol=1e-12` | a second finite law explains its ratio away with every strength at most 9; the per-arm E-value is 4.76 and the single-factor inversion asks for 13.6, which contradicts the law |
| OR composition (M4) | a CDE `or` request inverts `OR^{1/4}` | one square root gives a larger E-value |
| end to end | a CDE fit returns `bias_factor="per_arm_product"` and the sqrt inversion of its reported `rr` | - |

### 2.2 Derived RR of a CDE (X65 e)

`_derived_risk_ratio` passes `intermediate_value=result.intermediate_value` to `retarget`.
Witness: the derived `rr` equals the `rr` of a same-seed fit that requested `("ate", "rr")`,
`rtol=1e-10`. Mutation control: a retarget without the level raises (today's `DataError` in
`clever_covariate_inputs`), so the test pins that the level reaches the call.

### 2.3 Derived RR for C-TMLE and DR-TMLE (X65 c)

`_risk_ratio_refusal` admits `DERIVED_METHODS = {tmle, collaborative_tmle, drtmle}`. Each method
passes a same-seed equality witness: a fit with `("ate",)` then `evalue(result)` (derived) equals a same-seed fit
with `("ate", "rr")` then `evalue(result, "rr")`, point and interval, `rtol=1e-10`. The witness
runs per C-TMLE strategy family (`greedy` selector path, per-arm `oat`, `derivative`) and per
DR-TMLE mechanism setting (estimated, known). A method or strategy that fails its witness keeps
the refusal with the reason it fails, named X82.

As built: the point equality holds for every C-TMLE strategy (greedy, ordered, discrete, lasso,
learners, derivative, shared `oat`, per-arm parametric `oat`) and for DR-TMLE. `retarget` reuses the
cached nuisances, including the selected mechanism, so it never reselects (m7). The same-seed
equality is the pin. A mutation that restores the TMLE-only gate refuses the DR-TMLE retarget.

The derived ratio inherits the inference status of the retargeted estimate. Limits:

| fit | limit reading |
| --- | --- |
| C-TMLE selector paths, shared `oat` (no interval) | refused today by `_evalue_inference_refusal`; stays |
| C-TMLE per-arm `oat` admitted by `per_arm_parametric_support`, `derivative` | `evalue_limit` / `derived_collaborative_tmle` |
| DR-TMLE, known mechanism (H2) | `evalue_limit` / `derived_drtmle` |
| DR-TMLE, estimated mechanism | `evalue_limit` / `derived_drtmle`, plus "DR-TMLE with an estimated mechanism has a linear remainder (`LINEAR-REMAINDER-AUDIT.md`), so its interval is descriptive" (plan 5.13 footnote 12) |

### 2.4 Stratum-conditional E-value and derived RR (X65 b)

A stratum-conditional key (`key.stratum is not None`) runs the marginal branch on the stratum:

| branch | in the stratum |
| --- | --- |
| reported `rr[s]` | as today, on that estimate |
| fixed-baseline `ate[s]` | reference mean `ey<ref>[s]` of the same stratum |
| Gaussian `ate[s]` | `sd(Y)` over the stratum's observed rows (weighted as today) |
| derived `rr[s]` | retarget with `estimands=("rr",)` on the fit's strata; the alias comes from `stratum_alias`. As built, `retarget` carries strata, and the derived ratio equals the reported `rr[s]` of a same-seed fit |

Witness: a fit with one stratum level holding every row reproduces the marginal E-value exactly
(the acceptance item). Nonzero witness: two strata with different `sd(Y)` give different Gaussian
E-values, and a mutation reading the marginal `sd(Y)` fails it. Limits: `evalue_limit` / `stratum`.

### 2.5 Standardized E-value with a response mechanism (X65 a)

`sd = {Ê[Y²] - Ê[Y]²}^{1/2}` with both moments untargeted cross-fitted plug-ins under MAR (M1):
`Ê[Y^k] = E_n[Δ Y^k + (1 - Δ) Q̄_k(A, W)]`. `Q̄₁` is the fit's initial outcome regression on the
outcome scale. `Q̄₂ = E[Y² | A, W, Δ = 1]` is one extra regression with the fit's outcome learner
on the fit's folds, fitted on `Y²` scaled to `[0, 1]` by the respondents' range of `Y²` and mapped
back. No fluctuation, so no `q_bounds` question arises. The value is the median over the fit's
repeats. One extra learner fit per repeat: refit-class, cost moderate, so the default assessment
defers it (Q1). The plug-in is the population form (divides by the summed weight). A non-positive
variance refuses.

Witness: with `Δ ≡ 1` the plug-in equals `np.std(Y)` (`ddof=0`) to `rtol=1e-12`. Nonzero witness:
a MAR law (`Y = 2W + ε`, binary `W`, so `E[Y² | A, W]` is linear) where the respondents' SD misses
the population SD by more than 0.1, and the plug-in is within 0.03 at `n = 4,000`. Limits:
`evalue_limit` / `response_sd`.

### 2.6 `TimeToEvent` risk ratio at a horizon (plan 5.9)

`evalue(result, estimand)` accepts a longitudinal survival result whose data came from
`TimeToEvent` (one baseline treatment node, no time-varying covariate) when `estimand` names a
pair `(numerator, denominator)` of two `risk_regimen` levels at one horizon (as built, the pair is
the only form; a bare call reports `deferred` and names the risks). The E-value reads that
ratio and its log-scale interval. The report declares the reading: "`1(T ≤ t)` is a binary
outcome; the bound needs `U` to confound treatment and event only, with censoring at random given
`(A, W)`, and `U` does not affect censoring given `(A, W)`" (m2). Cause-specific cumulative
incidence: the same reading, with "event of this cause".

Refused: any other longitudinal result (F16, R3), and `kind="or"` on a survival ratio (no
reviewed conversion; Q5, m2). Both regimens must be static (`Regimen`); a dynamic regimen refuses
and names F34. Limits: `evalue_limit` / `time_to_event`.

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
Limits resolve through `ovb_limit` (0.1) in every new configuration.

| configuration | representer `α` | `m(O, α)` | `σ²` element | extra term in the curve |
| --- | --- | --- | --- | --- |
| response mechanism (arm axis) | the clever covariate with `Δ / π(A, W)` (the shipped `h`) | as today: the counterfactual columns at each arm | `Δ (Y - Q̄)²` over every row (mean over `n`, not over respondents) | none beyond today's |
| missing treatment (composite) | `Δ_A 1{A = a} / P(A = a, Δ_A = 1 | W)` per arm, from the composite clever covariate | as today | as today | none |
| intermediate at level `z` | `1{A = a} 1{Z = z} Δ / (g_a q_z π_a)` (the shipped CDE `h`) | the counterfactual columns at `(a, z)` | `E_n[1{Z = z} Δ (Y - Q̄)²]`, mean over `n`, the representer's support (M2). `cf_y` is the share of this masked residual variance that `U` explains | none |
| `regime` axis (deterministic rule `d`) | `1{A = d(W)} / g(d(W) | W)` (clever covariate of the regime) | `α` at `A = d(W)` | as today | none |
| `shift` axis | the density ratio of the shift's clever covariate | `α` at the shifted dose | as today | none |
| `msm` axis, coefficient `j` | row `j` of `M⁻¹ h(A, V) φ(A, V) / g(A | W)`, with `M = E_n[Σ_a h(a, V) φ(a, V) φ(a, V)']` (M3) | `α` at each arm, summed with the MSM's weights | as today | the influence of `M̂` whenever `h` or `φ` reads `V`; exactly zero for a marginal MSM (witness), and a Gateaux check on a `V`-dependent design |
| stratum `s` (X65 b) | `α` restricted to `s`; the bound is the marginal one within the stratum | as the marginal | within the stratum | the share `p_s` term, as the ATT's |
| `repeats > 1` (X65 f) | per draw | per draw | per draw | the bound per draw, then the median of the bounds; the spread is the shipped repeated-cross-fitting rule, the median of `SE_r² + (θ_r - θ_med)²` (m3). One repeat reproduces the shipped bound exactly |

The joint-strength reading for the response, missing-treatment and intermediate rows is printed:
"`cf_d` measures a joint strength over the treatment mechanism and the <response | recording |
intermediate> mechanism". `benchmark` drops covariates from every mechanism the representer reads,
so it measures that same joint strength.

DR-TMLE and C-TMLE (X50 e, X51 f): a new keyword `assume_consistent_mechanism=True` on
`omitted_variable_bounds` (default `False` keeps the refusal, now with the remedy). With it, the
representer comes from a full-covariate mechanism (DR-TMLE: its primary `g`; C-TMLE: one refit of
the fit's `g` learner on every covariate), `σ²` from the fit's targeted `Q̄`, and the bound is
recentred on the fit's point. Point bound only: no limits (DR-TMLE is linear-remainder exposed;
C-TMLE has no derived `ν²` curve under selection). The report names both assumptions, and says the
representer comes from a refit full-covariate `g`, not the selected one (m4). Witness: on a fit
where greedy selects every covariate, the refit `g` equals the selected one, so the bound equals
the TMLE bound.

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
| MSM coefficient (X65 i) | the projection of the tilted counterfactual regression `Q̄_γ(a, W)`, row by row (m5) | as above |

The tilt runs on the fit's bounded scale (its scaler), so a continuous outcome tilts the scaled
regression (m6).

`tipping_gamma` keeps `use_ci=True` refused for these targets (no interval claimed at
`gamma ≠ 0`); the point search answers.

Tests: at `gamma = 0` each new curve equals the fit's reported estimate to `rtol=1e-12`; a nonzero
witness where `π < 1` on some rows and a mutation that tilts the observed rows too; the MSM
projection against a hand computation on a two-arm saturated MSM (where the coefficient equals the
arm-mean contrast), plus one `V`-dependent check; a Gaussian witness at `gamma = 0` (m6).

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

Amended at SG design (`X82-SG-plan.md` rev 2, approved by the X82 review thread): 200 trials
cannot pass the shared coverage floor, so each SG cell runs 1,600 replicates at n = 2,000. SG
also adds O5 (the `shift` limit of G2c), and E2 stays descriptive.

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

Answers (review, plans #335): Q1 default, refit-class, untargeted plug-in (M1). Q2 masked `σ²` on
the representer's support (M2). Q3 the `M̂` term is needed whenever `h` or `φ` reads `V` (M3). Q4
keep the keyword and the full-covariate `g` refit (m4). Q5 refuse `or`, name `kind="rr"` (m2).

## 8. Change log

| rev | change |
| --- | --- |
| 1 | first plan |
| 2 | B1: limits resolve through the registry (0.1), `limit_evidence` dropped. M1: untargeted cross-fitted moments (2.5). M2: masked intermediate `σ²` (3). M3: MSM representer with `V` and the `M̂` term (3). M4: CDE composition and OR test (2.1). m1 to m7 in place. G1 recorded as built (2.1 to 2.6) |
