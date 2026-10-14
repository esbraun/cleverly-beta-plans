# X32b plan: repeated-outcome curves for `SDR` and `IPSI`

Base: `origin/main` plus the X32a branch `claude/project-thread-hk5ncx` (not merged when this
plan was written). Every line number below is a line on that branch. Every number in this plan
comes from a script in `reviews/x32/x32b-scripts/`, and section 12 lists the scripts.

## 0. Summary

| item | decision |
| --- | --- |
| reduction | Each horizon `h` of `SDR` and `IPSI` is the end-of-study fit of the panel truncated after node `h`, with `Y_h` the outcome and `Y_s` (`s < h`) covariates. X32a already wired the seed (`seed_carried(..., horizon=h)`) into `sdr._recursion` and `ipsi._recursion`. A probe that lifts the refusal and fixes one keying bug reproduces the truncated fits bitwise: \|Δψ\| = 0 and \|ΔIC\| = 0, at 1 and 5 folds (`probe_reduction.py`). |
| code | One bug fix (the fit keying in `_run_sdr` and `_run_ipsi`), an allowlist in place of the refusal, a per-horizon range in the one-step range warning, `horizons` on `IncrementalMean` and `IncrementalEffect`, `_sequential_methods` reading the allowlist, and docstrings. No estimator algorithm changes. |
| IPSI theory | Kim, Kennedy and Naimi (2021) Theorem 3.1 at `t = h` is the truncated end-of-study functional. Theorem 4.1 is the X19 influence function on the prefix. Theorem 5.1 gives the joint Gaussian process over `(δ, t)`. The shipped band covers the declared finite grid of `δ` times the declared horizons. |
| SDR theory | Díaz et al. (2023) Equation (4), Lemmas 3 and 4 and Theorem 4 apply per horizon to the prefix. The joint band over plans × horizons follows from the stacked influence curves (Cramér–Wold, fixed dimension). |
| SDR study | `longitudinal-repeated-sdr`. Primary rows are paired with `lmtp` 1.5.4 `cf_sdr` per horizon on the truncated prefix. Ratios are supplied, folds are injected, and the pairing learner is cell means keyed on `Y_{<t}` among followers (lmtp side: `(Y_{<t}, A_{≤t})`). Truth-calibrated property families run on the X32a law. |
| IPSI study | `longitudinal-repeated-ipsi`. Truth-calibrated and unpaired. `δ ∈ {0.5, 1, 2}`, horizons 1 to 3, dropout informative given history. `npcausal` is not used as a comparator (section 5.5). |
| law | Reuse the X32a law (`tests/studies/ltmle_repeated_law.py`), extended with tilt functionals, Kim's influence function, and one-step limit functionals. Section 5.1 gives the reasons. |
| PRs | Two PRs in sequence. PR A: shared code, `IPSI` and its study. PR B: `SDR` and its study (the R phase runs on the owner's machine). Section 10 gives the reasons. |
| open decisions | None. Section 11 lists one source check that needs network access. |

## 1. Findings from the code survey

| # | finding | evidence | consequence |
| --- | --- | --- | --- |
| F1 | `_run_sdr` (estimator.py:2685) and `_run_ipsi` (estimator.py:2753) key each fit with `_fit_key(cell.label, cell.cause, cell.horizon, data.is_survival)`. A repeated outcome is not survival, so every horizon gets the same key. `_run_recursion` (2617, 2634) uses `data.reports_curve`. | Unpatched SDR on a repeated outcome raised `KeyError: 'never @ t=3'` in `_estimates` (`probe_reduction.py`). | Fix: `data.reports_curve` in both places. On an MSM fit the same collision silently drops per-cell fits from `result.fits` (the `by_cell` projection uses tuple keys and is not affected). |
| F2 | `tests/unit/test_repeated_outcome_subclasses.py` enumerates the subclasses of `LTMLE`. `SDR` and `IPSI` subclass `_SequentialEstimator`, not `LTMLE`. | `issubclass(SDR, LTMLE)` is `False`. | The X32a acceptance test is vacuous for both estimators. It must enumerate `_SequentialEstimator`. |
| F3 | `CausalStudy._sequential_methods` (study.py:3265) reports `sdr` and `ipsi` as available for every non-tilt longitudinal plan set. It does not read the outcome kind, so on the X32a branch it offers two methods that the fit refuses. | study.py:3274–3276. | `_sequential_methods` reads one allowlist shared with the fit. |
| F4 | `_warn_parameter_space` (estimator.py:266) uses `(scaler.lower, scaler.upper)` for a continuous outcome. On a repeated outcome that scaler pools every node (`observed_outcomes()`, W14). A level of `E[Y_2^d]` outside `Y_2`'s range but inside `Y_1`'s range gets no warning. The exact `CONTINUOUS` law has `Y_1 ∈ {-0.5, 0.5, 2.0}` and `Y_2 ∈ {0, 0.5, 1}`. | estimator.py:278; `tests/discrete_law_repeated.py` docstring. | Per-horizon range (section 3, C3). |
| F5 | `IncrementalMean` and `IncrementalEffect` (study.py:1572, 1592) have no `horizons` field. The longitudinal route sets `horizons = None` for them (study.py:2891). `RegimeMean`, `RegimeContrast` and `MSMProjection` carry `horizons`. | study.py:2889–2894. | Add the field and route it. |
| F6 | The docstrings of `SDR` and `IPSI` describe `horizons` as "the survival horizons". | estimator.py `SDR` (4232) and `IPSI` (4452). | Rewrite them. |
| F7 | `bootstrap_design_kind` returns `None` on a repeated outcome (estimator.py:4790), so the bootstrap is a diagnostic. This holds for every kind. | estimator.py:4784–4790. | No change. A witness extends W11 to both estimators. |
| F8 | `project_sdr_cells` (msm.py:1105) serves `SDR` and `IPSI` and reads each cell's `φ_1`. The caller builds one cell per `(plan, horizon)`, each from its own seed. | estimator.py `_run_sdr` and `_run_ipsi`, `by_cell`. | A working model over horizons works once the refusal goes. Witnesses W7s and W7i (section 4) cover it. |
| F9 | `CellMeans.predict` loops over keys. | `timing.py`. | Optional result-neutral speedup, its own commit, declared in `tests/canonical/provenance-revisions.md` if any committed study imports it. |

## 2. Theory

### 2.1 Data and estimands

The node order is `W, L_1, A_1, C_1, Y_1, L_2, A_2, C_2, Y_2, …, L_T, A_T, C_T, Y_T`. `Y_s` is the
first covariate of block `s + 1`. `H_t` is everything before `A_t`. `C_t = 1` means "still
observed after node `t`". The outcome is non-absorbing: `Y_s = 1` does not force `Y_{s+1} = 1`.

| estimator | estimand at horizon `h` | identification |
| --- | --- | --- |
| `SDR` | `ψ_h(d) = E[Y_h^{d, c = 1}]` for a static, dynamic (a rule can read `Y_s`, `s < t`), known stochastic, or modified treatment policy plan `d`; contrasts `ψ_h(d) − ψ_h(d_ref)`. | Consistency, sequential exchangeability of `(A_t, C_t)` given `H_t`, and positivity for `t ≤ h`. The g-formula at `h` reads nodes `≤ h` only. So it is the end-of-study g-formula of the prefix (the truncation identity of X32a). |
| `IPSI` | `ψ_h(δ) = E[Y_h^{Q(δ)}]`, where `Q(δ)` draws `A_t` from `q_t(1 \| H_t) = δπ_t / (δπ_t + 1 − π_t)` at every `t ≤ h` and sets dropout off; contrasts against a reference plan (the natural course `δ = 1` in the study). | Kim et al. (2021), Theorem 3.1 at `t = h`, under consistency, exchangeability with dropout missing at random (A2-M), and dropout positivity (A3). Treatment positivity is not needed for `δ ∈ (0, ∞)` (Kennedy 2019). `_LONGITUDINAL_TILT_IDENTIFICATION` already cites A2-M and A3. |

Notation map to Kim et al.: Kim's `X_t` is cleverly's `(Y_{t−1}, L_t)`. Kim's dropout
indicator `R_{t+1}` (after `A_t`, before `Y_t`) is cleverly's `C_t`. Kim's
`π_t(h_t) = P(A_t = 1 | H_t, R_t = 1)` is the treatment mechanism fitted on rows uncensored through
`t − 1`. Kim's `ω_t` is the censoring mechanism `P(C_t = 1 | H_t, A_t, C_{t−1} = 1)`.

### 2.2 Constructions for a repeated outcome

One recursion runs per `(plan, cause, horizon)` cell. It is the end-of-study recursion of the
prefix, with three facts specific to the repeated outcome:

1. The seed is `Z_{h+1} = scale(Y_h)` on rows uncensored through `h`, and a filler elsewhere
   (`seed_carried(data, scaler, horizon=h)`, sequential.py:1390). Every weight carries
   `∏_{s ≤ h} 1{C_s = 1}`, and the node-`h` regression is fitted on rows uncensored through `h`.
   So the filler reaches no result (X32a witness M5).
2. `Y_s` for `s < h` enters only through `H_{s+1}`, as a covariate, a rule input, and an input
   of `π_{s+1}` and `ω_{s+1}`.
3. One scaler covers every node (W14). The scale map is affine. So a level maps back by
   `lower + range · value` and a curve by `range · value`, at every horizon.

**SDR** (sdr.py docstring, Díaz et al. 2023, Equation (4)):

`φ_t = v_t + Σ_{s=t}^{h} W_{t,s} (Z_s − m̌_s)`, with
`W_{t,s} = ∏_{k=t}^{s} π_k / bound(∏_{k=t}^{s} p_k)` on the rows that follow the plan through `s`.
The regression at node `t < h` is fitted to `φ_{t+1}`. The estimate is `P_n φ_1`, and the curve is
`w(φ_1 − ψ̂)`. Lemma 4 gives sequential double robustness at each horizon: `ψ̂_h` is consistent
when, at each node `t ≤ h`, the ratio `r_t` or the sequential regression `m_t` is consistent.
Theorem 4 gives asymptotic linearity with the efficient influence function when the
products of the ratio and regression errors are `o_P(n^{-1/2})`. With fold-free ratios (known
or declared), the training-fold recursion equals `lmtp::cf_sdr` (sdr.py docstring). That is the
pairing contract of section 5.3.

**IPSI** (ipsi.py docstring):

`φ = m̄_1(H_1) + Σ_{t=1}^{h} W_t {Z_{t+1} − m_t(H_t, A_t)} + Σ_{t ∈ tilt} W_{t−1} δ_t {m_t(H_t,1) − m_t(H_t,0)} (A_t − π_t) / (δ_t π_t + 1 − π_t)^2`,
with `m̄_t = Σ_a q_t(a | H_t) m_t(H_t, a)` and `W_t` the product of the cancelled tilt factors
`(δA_s + 1 − A_s)/(δπ_s + 1 − π_s)` and the censoring factors `1{C_s = 1}/ω_s` for `s ≤ t`. The
estimate is `P_n φ`. Nothing is fluctuated.

`IPSI` is **singly robust**. It is consistent when `π` and `ω` are consistent, whatever `m` is.
It is not doubly robust: the remainder holds a `(π̂ − π)^2` term, and a wrong `π` with a correct
`m` leaves a bias. The X32a law shows both facts exactly (section 5.4): with `W`-only `m` and
correct mechanisms, the limit equals the truth to rounding; with `W`-only `π` and `ω` and a
correct `m`, the limit misses by 0.0028 at `δ = 0.5, h = 3`.

### 2.3 Kim et al. (2021) mapped to code

Locators are arXiv v3. Section 11 records why the published version was not checked.

| source | statement | code | witness |
| --- | --- | --- | --- |
| Theorem 3.1 | `ψ_t(δ) = ∫ μ(h_t, a_t, R_{t+1}=1) ∏_{s ≤ t} q_s(a_s \| h_s, R_s=1) dP(x_s \| h_{s−1}, a_{s−1}, R_s = 1)`, `μ = E[Y_t \| H_t, A_t, R_{t+1}=1]` | `tilt_propensities` (`q_t`), `ipsi._recursion` (`m̄_t`), `seed_carried(horizon=h)` (`μ` reads `Y_h`), fit rows uncensored through `t` | E4: the law functional equals forward composition (5.6e-17 on the X32a law, `ipsi_law_check.py`) |
| Theorem 4.1 | the uncentered influence function, a sum over `s ≤ t` of weighted residual and mechanism terms | `ipsi._weights` (`W_t`), `ipsi._recursion` (residual and mechanism terms) | E5: the fitted curve equals the complex-step Gateaux derivative on the exact law. The X19 review showed that Kim's sum telescopes to the ipsi.py form. On the X32a law the telescoped function has mean `ψ` and matches a central-difference Gateaux derivative to 3.1e-8 over 60 path directions. |
| Theorem 5.1 | Conditions 1 to 4. Condition 4 is `(sup ‖m̂ − m‖ + ‖π̂ − π‖)(‖π̂_r − π_r‖ + ‖ω̂_r − ω_r‖) = o_P(n^{-1/2})` for `r ≤ s ≤ t`. The conclusion is a Gaussian process `G(δ, t)` with covariance `E[φ̃(δ_1,t_1) φ̃(δ_2,t_2)]`, uniform over `δ ∈ D` and `1 ≤ t ≤ T`. | `_estimates` (per-cell Wald), `_bands` (multiplier band over the stacked curves of every reported estimate) | E8 and C4 |
| Appendix A, Algorithm 1 | the cross-fitted estimator with dropout; it averages fold means | `fit_cells_ipsi`: training-fold recursion with a pooled mean; equal to the fold-mean average at equal fold sizes (ipsi.py docstring) | X19 S2 |

arXiv v3 has four typographical errors that the docs already note or must note (re-read
2026-10-14 against arXiv v3):

| location in arXiv v3 | as printed | intended |
| --- | --- | --- |
| Appendix A, Algorithm 1, step 4b | `ω_s(H_t, A_t)` in a step indexed by `t` | `ω_t(H_t, A_t)` |
| Theorem 5.1, condition 3 | `\|σ̂²/σ² 1\|` and `φ(Z; η, δ, t) φ(Z; η̂_{-S}, δ, t)` | two minus signs |
| Theorem 5.1, conclusion | `σ̂(t, δ)/n` | `σ̂(t, δ)/√n` |
| Section 5.2, pointwise interval | `z_{1-α/2} σ̂²(δ, t)/√n` | `σ̂(δ, t)`, not `σ̂²` |

### 2.4 What the joint band covers

The band is the default `simultaneous=True` band of `_bands`. It covers the vector `θ` of every
reported parameter of one fit. For `SDR` that is every plan × horizon mean and every contrast.
For `IPSI` it is every declared `δ` × horizon mean and every contrast against the reference.

| claim | condition | source |
| --- | --- | --- |
| `√n(θ̂ − θ)` is jointly normal with covariance `E[D D^⊤]`, `D` the stacked influence curves | Each component is asymptotically linear with its efficient influence function. `SDR`: Díaz et al. Theorem 4 at every plan and horizon, with positivity. `IPSI`: Kim conditions 1 to 4 at every declared `(δ, h)`. The dimension is fixed, so Cramér–Wold applies. | Theorem 4 (SDR); Theorem 5.1 restricted to a finite grid (IPSI) |
| the multiplier critical value is consistent | the stacked curves estimate `D` consistently, which the same conditions give | `_bands`; X32a W3 |
| horizons are dependent | The horizons share units and mechanisms, so the band must use the joint covariance. On the X32a law for `δ = 2`, the cross-horizon correlations are 0.007, 0.25 and 0.001 (`ipsi_law_check.log`). Means and contrasts against `δ = 1` correlate much more. | X32a M7 |
| no band over a continuum of `δ` | The band covers the declared grid only. Kim's process over a continuum `D` needs a fine grid, and a band on a finite grid does not cover the points between its nodes. The docs state this. No API offers a continuum, so there is nothing to refuse. | Theorem 5.1 |
| not claimed under one-sided misspecification | `SDR` with only sequential double robustness and `IPSI` with an inconsistent `m` are still consistent. Their stacked curve is then not the influence function of `ψ̂`, so neither the Wald interval nor the band is claimed. The docs say this, and the study gates calibration only where every nuisance is consistent (section 5). | Theorem 4; condition 4 |

## 3. Code changes, by file (on top of main + X32a)

| id | file | change |
| --- | --- | --- |
| C1 | `src/cleverly/longitudinal/estimator.py` (`_run_sdr`, `_run_ipsi`) | `_fit_key(cell.label, cell.cause, cell.horizon, data.reports_curve)` in both `fits` comprehensions. |
| C2 | same (`refuse_repeated_outcome`, line 542) | Add `REPEATED_OUTCOME_KINDS: frozenset[str]`. PR A sets `{"tmle", "ipsi"}` and PR B adds `"sdr"`. `refuse_repeated_outcome` raises `CapabilityError` only for a kind outside the set. The message names the missing piece and no roadmap row: "`{name}` has no per-horizon reduction for a repeated outcome. `LTMLE`, `SDR` and `IPSI` fit one; each horizon is the end-of-study fit of the panel truncated after it." Rewrite the docstring. It cites `tests/unit/test_repeated_outcome_subclasses.py` over `_SequentialEstimator`. The call site at line 3415 does not change. |
| C3 | same (`_warn_parameter_space`, line 266, and its call at 3614) | Pass a range per reported level instead of one range. Binary or survival outcome: `[0, 1]`, as now. Continuous end-of-study outcome: `(scaler.lower, scaler.upper)`, as now. Continuous repeated outcome: `q_bounds` when declared, else the range of `OutcomeScaler.from_outcome(Y_h on uncensored_through(h))`, with the same padding as the derived scaler. The caller builds a `{name: (low, high)}` map from `fits` (each `RegimenFit` carries its horizon) and passes it. The message prints the range of each level that leaves its own range. `refuse_sdr_scale` checks sign and the unit interval, not the range, so it does not change. |
| C4 | same (`SDR`, `IPSI` class and `fit` docstrings) | `horizons`: "the horizons of a survival or repeated outcome; `None` reports every node". State that `outcome=Repeated([...])` reports one mean per horizon, each from the truncated end-of-study fit. `IPSI` cites Kim Theorems 3.1, 4.1 and 5.1. `SDR` cites Díaz Theorem 4 per horizon. Numpydoc `name : type` form. |
| C5 | `src/cleverly/study.py` (`IncrementalMean`, `IncrementalEffect`) | Add `horizons: Sequence[int] \| None = None` with a `Parameters` entry. The longitudinal route (line ~2891) sets `horizons = estimand.horizons` for both. The point-treatment check (line ~2822) reads `getattr(actual, "horizons")` and already refuses. The `IncrementalEffect` example stays valid. |
| C6 | `src/cleverly/study.py` (`_sequential_methods`, line 3265) | On a repeated-outcome design, mark each of `tmle`, `sdr` and `ipsi` available only when its kind is in `REPEATED_OUTCOME_KINDS`. The reason string is the C2 message. PR B needs no edit here. |
| C7 | `src/cleverly/longitudinal/ipsi.py`, `sdr.py` (module docstrings) | One paragraph each: on a repeated outcome the recursion of horizon `h` is the end-of-study recursion of the prefix (Kim Theorem 3.1 at `t = h` for `IPSI`). No code change. |
| C8 | `tests/studies/repeated_sizing.py` (new) | Move the sizing machinery out of `ltmle_repeated_properties.py`: `PILOT_LEVEL`, `BUDGET_STEP`, `FAMILY_WISE_PASS`, `PRIMARY_*` constants, `PilotGroup`, `heterogeneity_bound`, `pooled_pass_probability`, `effective_cells` (taking a correlation function), `bias_equivalent_probability`, `bias_discriminated_probability`, `coverage_floor_pass_probability`, `calibration_pass_probability`, `primary_replicates`, `calibration_replicates`, `property_bias_replicates`. Parameterize each by the study's `Margins` and its label-correlation function. X32a's module imports them. This is a refactor and needs no regeneration (CLAUDE.md). Add the new module to X32a's `StudyRecord` module list (`test_study_provenance.py` checks completeness). |
| C9 | `tests/studies/ltmle_repeated_law.py` | Add: `tilt_functional(delta, horizon, *, history, absorbing, mechanisms)` (Theorem 3.1 by iterated conditional means over the paths); `tilt_counterfactual(delta, horizon)` (forward composition); `ipsi_eif(delta, horizon, *, reference)` (telescoped form) and `ipsi_eif_sd`; `ipsi_limit(delta, horizon, *, m_kind, pi_kind)` (population limit of the one-step estimator); `ipsi_plug_in_limit`; `sdr_limit(plan, horizon, q, g)` and `sdr_plug_in_limit`. Port them from `ipsi_law_check.py`, `ipsi_limits.py` and `sdr_limits.py`. Fast tests pin every value used below. |
| C10 | `tests/discrete_law_repeated.py` | Add `RepeatedLaw.tilt_functional(delta, horizon)` on the cell probabilities (so the complex-step Gateaux derivative applies), `tilt_counterfactual_value` by forward composition, and the known-mechanism tables the witnesses declare. |
| C11 | study modules (section 5) | `tests/studies/canonical_ipsi_repeated.py`, `tests/studies/ipsi_repeated_properties.py`, `tests/canonical/ipsi_repeated/` (PR A). `tests/studies/canonical_sdr_repeated.py`, `tests/studies/sdr_repeated_properties.py`, `tests/canonical/sdr_repeated/` (PR B). Register both in the study registry and add their rows to the implementation validation grid. |
| C12 | R (PR B) | `tests/canonical/lmtp_sdr_repeated_adapter.R` (new) sources `lmtp_sdr_adapter.R` unchanged, so the gated hash of `longitudinal-sdr` does not move. It adds `SL.cellmeans.outcomes`, which keys on the design columns named `^Y[0-9]+$` and `^A[0-9]+$` and returns `NA` on an unseen cell, through the same `run_ensemble` dispatch. `tests/canonical/longitudinal_repeated_sdr_runner.R` (new) calls `lmtp_sdr_with_folds` once per `(plan, horizon)` on the truncated frame. The container is `tests/canonical/lmtp_crossfit/Dockerfile`, unchanged. |

## 4. Witnesses and mutation controls (fast tier)

### 4.1 Witnesses

The exact laws are the `T = 2` laws `BINARY` and `CONTINUOUS` of `tests/discrete_law_repeated.py`
(`N = 2·4^7` rows realize the law exactly). There, `Y_2 = 0` given `Y_1 = 1` with probability
≥ 0.3, the declared absorbing gap is 0.05, and the declared history gap is 0.02. The sampled
witnesses use the `T = 3` `panel()` of `tests/unit/test_repeated_outcome.py`.

| id | file | statement | why it is not vacuous |
| --- | --- | --- | --- |
| W1 | `test_repeated_outcome.py` | Parametrize the existing W1 over kind ∈ {`LTMLE`, `SDR`, `IPSI`} × the 13 `COMPOSITIONS`, plus two `IPSI` compositions: `incremental` (tilts `δ ∈ {0.5, 2}` and `Incremental(1.0)`) and `incremental_folds`. For each horizon, the repeated fit's estimate and curve equal the truncated end-of-study fit's to 1e-12. Where the end-of-study fit of a kind refuses a composition, the repeated fit raises the same exception type and message. | `probe_reduction.py`: bitwise equality at 1 and 5 folds. Without C1, `SDR` raises `KeyError`. |
| W8 | same | `horizons=[T]` equals the end-of-study fit, for each kind. | |
| W13 | same | A permuted `outcome` field moves no estimate, for each kind. | |
| WK | same (new) | `result.fits` has one key per `(plan, horizon)`, with and without `msm=`, for `SDR` and `IPSI`. | Fails under C1's bug, with or without an MSM. |
| WS | `test_repeated_outcome_subclasses.py` (rewrite) | Enumerate every concrete subclass of `_SequentialEstimator`, recursively. A kind in `REPEATED_OUTCOME_KINDS` reduces (W1 at one composition). A test-local subclass with `_estimator = "x"` refuses with the C2 message. | F2. The test-local class fails if the allowlist goes. |
| E1 | `test_influence_gateaux_repeated.py` (extend) | `SDR` with saturated cell means and estimated mechanisms on the exact law: estimate = g-formula, and curve = complex-step Gateaux derivative, at every horizon and contrast. | Checks the curve. The point check is vacuous for the correction, so E2 exists. |
| E2 | same | `SDR` with `W`-only outcome regressions and the law's mechanisms declared known: the estimate equals the truth at every horizon, and the `W`-only plug-in misses the truth by at least the declared gap. The law module states the gap, and a precondition test asserts it is nonzero. | The correction carries the whole gap (`sdr_empirical_check.py`). |
| E3 | same | `SDR`'s curve under E2 equals an independent law-side transform `φ_1(m̄, r) − ψ`. | Not the efficient influence function, so a wrong correction term moves it. |
| E4 | same | `RepeatedLaw.tilt_functional` equals forward composition. For `δ ≠ 1` it differs from the absorbing tilt functional by at least `ABSORBING_GAP` at `h = 2`. | Return-to-zero precondition. |
| E5 | same | `IPSI` with saturated `m` and estimated `π`, `ω` on the exact law: estimate = tilt functional; curve = complex-step Gateaux derivative of `tilt_functional`, for `δ ∈ {0.5, 2}`, the natural course, both horizons, and contrasts. | The mechanism term carries 1% to 3% of the curve variance on the X32a law (`mech_share`), so dropping it fails the derivative check. |
| E6 | same | `IPSI` with `W`-only `m` and estimated saturated mechanisms (exact in sample): estimate = truth. The `W`-only plug-in misses by a declared nonzero gap. With the treatment mechanism declared known, the mechanism term is absent, and the estimate is still the truth. | Single robustness. The gap is the one-step necessity witness. |
| E7 | same | Not doubly robust: `IPSI` with saturated `m` and `W`-only `π`, `ω` reaches its law-side limit, which differs from the truth by a declared nonzero amount. Markov mechanisms do the same on the X32a law (`ipsi_limits.py`: +0.0025 at `δ = 0.5`, `h = 3`). | Records a claim that a sampled family cannot power (section 5.4). |
| E8 | same | The band of an `SDR` fit and of an `IPSI` fit is built from the stacked curves of every reported parameter. Its critical value equals an independent recomputation from the stacked curves with the same multiplier seed. The horizons' curves are correlated (nonzero off-diagonal). | Extends X32a's `test_the_band_is_built_from_the_stacked_curves`. Deterministic, so a small change in the critical value fails it. |
| W7s, W7i | `test_repeated_outcome_container.py` | A saturated MSM over `(plan, horizon)` (SDR) and over `(δ, horizon)` (IPSI) reproduces each per-horizon cell estimate and curve. A trend model is the weighted least-squares projection of the cells. | X32a M6 (MSM seeds at the last horizon) must fail it. |
| W11 | same | The bootstrap of an `SDR` and an `IPSI` repeated fit is a diagnostic. | |
| W12 | same | The truncation replay reproduces the `SDR` and `IPSI` fits. | |
| W16 | same (new) | On `CONTINUOUS`, a level of `E[Y_2^d]` outside `[0, 1]` but inside `[-0.5, 2.0]` warns, and names the range `[0, 1]` (padded when derived). Built directly on `_warn_parameter_space` with constructed estimates and the exact panel. With declared `q_bounds`, the declared range is used. | F4. Fails under the pooled range. |
| WR | `test_repeated_outcome_refusals.py` | Parametrize the `result` fixture over the three kinds: every survival functional, `view="survival"`, `incidence_total`, and an odds ratio on a continuous repeated outcome refuse with the X32a messages. | |
| WC | `test_repeated_outcome_study_route.py` (new) | `CausalStudy` on a repeated design. `IncrementalMean(horizons=[1, 3])` reports exactly those horizons and equals the direct `IPSI` fit. `RegimeMean(..., method="sdr")` equals the direct `SDR` fit. `_sequential_methods` follows `REPEATED_OUTCOME_KINDS` (in PR A, `sdr` is unavailable with the C2 reason). | F3, F5. |

### 4.2 Mutation controls

Each control is applied by a monkeypatch, run in the fast tier, and must fail every listed
witness. The PR body records each run, as X19 and X32a did.

| id | mutation | must fail |
| --- | --- | --- |
| X32a M1 | the seed reads `max_{s ≤ h} Y_s` (absorbing reading) | E2 (SDR), E4/E6 (IPSI), W1 |
| X32a M2 | every horizon is seeded at `Y_T` | W1 at `h < T`, E2, E6 |
| X32a M3 | `covariate_history` omits `Y_s` | W1, E1, E5 |
| X32a M5' | the node-`h` fit mask reads `uncensored_through(h − 1)` | W1, E1, E5 |
| X32a M6 | the MSM seeds every cell at the last horizon | W7s, W7i |
| X32a M7 | the band treats horizons as independent | E8 |
| X32a M8 | block `t` includes `Y_t` (leak into the node-`t` regression and mechanisms) | E1, E5 |
| X32a M9 | the scaler reads `Y_T` only | W14 (parametrized), W16 |
| N1 | `_run_sdr` and `_run_ipsi` key by `is_survival` | WK, W1 |
| N2 | the allowlist accepts every kind | WS |
| N3 | the `IPSI` mechanism term is dropped | E5 |
| N4 | the `SDR` correction is dropped (`φ_1 = v_1`) | E2 |
| N5 | the `IPSI` weights run through `n_times` instead of the horizon | W1, E5 (the law censors after `h`) |
| N6 | the range warning uses the pooled scaler range | W16 |
| N7 | `CausalStudy` drops `IncrementalMean.horizons` | WC |
| N8 | the cleverly side of the SDR pairing reports its first-node plug-in, or a correction shortened by 10% | the parity-ratio gate on the committed rows (section 5.3) |

## 5. Study design

### 5.1 The law: reuse X32a's

Both studies sample `cleverly.datasets.make_longitudinal_repeated`, enumerated by
`tests/studies/ltmle_repeated_law.py` (`BINARY`, `CONTINUOUS`).

| requirement | X32a law | number |
| --- | --- | --- |
| non-absorbing outcome | yes | minimum return-to-zero probability 0.154; the absorbing gap is 22.8 to 36 EIF-SE at n = 8,000 for every `δ` at `h ≥ 2` |
| history beyond first order | `Y_t` reads `Y_{t−1}` and `Y_{t−2}`; `L_t` reads `L_{t−1}` | SDR N3 gaps −1.61, +0.97, −1.07, +1.86 EIF-SE at n = 2,000 (never, always, rule, always vs never) |
| informative dropout given history | `C_t` reads `(W, A_t, Y_{t−1}, Y_{t−2}, L_t)` and never `Y_t` | the history-free tilt limit misses by −1.79 (`δ = 0.5`) and +0.88 (`δ = 2`) EIF-SE at n = 8,000, `h = 3` |
| correct parametric mechanisms | main-terms logistic `π_t` and `ω_t` | the GLM mechanism learner of X32a is correctly specified (X32a `test_the_known_mechanisms_read_the_declared_history_design`). So Kim condition 4 holds with any consistent `m` |
| non-degenerate tilt contrasts | yes | 5.3 to 6.7 EIF-SE at n = 2,000 |
| positivity for deterministic plans | yes (X32a test) | needed by `SDR`, not by `IPSI` |
| exact truths and limits | the paths enumerate every node | `ipsi_law_check.py`: Theorem 3.1 functional = forward composition to 5.6e-17 |

A new law would add power only to two claims, and neither needs a sampled family. "IPSI is not
doubly robust" gives ≤ 0.21 EIF-SE at n = 2,000. "Second-order mechanisms matter" gives
0.32 to 0.39 EIF-SE at n = 8,000. The exact-law witness E7 records both.

The IPSI truths at `h = 1, 2, 3`:

| `δ` | `h = 1` | `h = 2` | `h = 3` | EIF SD (`h = 1, 2, 3`) |
| --- | --- | --- | --- | --- |
| 0.5 | 0.1756 | 0.2253 | 0.3085 | 0.432, 0.497, 0.574 |
| 1 (natural course) | 0.1594 | 0.1999 | 0.2712 | 0.381, 0.422, 0.476 |
| 2 | 0.1452 | 0.1735 | 0.2348 | 0.374, 0.420, 0.499 |

### 5.2 Rules that apply to both studies

- Margins: the `Margins` defaults (standardized bias margin 0.25, coverage floor 0.90,
  calibration SE ratio band [0.93, 1.07], calibration coverage band [0.92, 0.98], confidence
  level 0.99).
- Sizes come from the declared rules of `tests/studies/repeated_sizing.py` (C8), applied to
  pilots on the stream `stream_seed(STUDY, "pilot", ...)`. No published cell reads that stream.
  - Primary: `primary_replicates`. Each cell passes its coverage floor with probability ≥ 0.99 at
    coverage 0.93. The family passes with probability ≥ 0.95 at the one-sided 80% lower bound
    of the pilot coverage. A cell at the bias margin 0.15 passes its bias gate with probability
    ≥ 0.90.
  - Calibration: `calibration_replicates`. The pooled predictive family-wise pass probability
    must be ≥ 0.95, with each arm a group and `τ` at its 80% upper bound.
  - Properties: `property_bias_replicates`. Each family reaches `0.95^{1/F}`, so the product
    over `F` families is ≥ 0.95.
- Every gated control must clear the margin with probability ≥ 0.999 at its size
  (`bias_discriminated_probability`, as X32a `test_every_control_is_powered`). It must also
  reach its own exact limit within the margin.
- Calibration is gated only where every nuisance is consistent, so that the influence curve is
  the efficient one (section 2.4). The outcome learner is `CellMeansBackoff` (cell means on seen
  cells, a quasi-binomial GLM on unseen ones). The mechanism learner is X32a's main-terms GLM.
  The booster arm (C5) is reported, not gated. Section 5.6 gives the reason.
- Red-cell route, declared before any run, copied from X32a: a red primary row blocks the merge
  and gets a diagnosis. A finite-sample shortfall gets the `n` that a pilot shows removes it,
  re-declared and re-run on fresh seeds. No budget, margin, law, learner, fold count or seed
  moves after a verdict is seen. No red row is deferred to a later roadmap item.

### 5.3 `longitudinal-repeated-sdr` (PR B)

**Primary, paired with `lmtp` 1.5.4.**

| item | declaration |
| --- | --- |
| scenarios | `repeated_folds_1`, `repeated_folds_5` |
| plans and estimands | never, always, and the X32a rule (treat at node 1, then treat after `Y_{t−1} = 1`); horizons 1 to 3. 13 distinct estimands: 8 means (the rule equals always at `t = 1`) and 5 contrasts (always vs never at 3 horizons, rule vs never at `t = 2, 3`). |
| ratios | from `KnownRepeatedMechanism` (X32a), written beside each replicate as `ratio__<plan>__<node>`, supplied to both sides. Fold-free ratios make the training-fold recursion equal `lmtp::cf_sdr` (sdr.py docstring). |
| folds | cleverly's assignment, injected as `task$folds` |
| how lmtp runs | One call of `lmtp_sdr_with_folds` per `(plan, horizon)`, on the frame truncated after node `h`: `trt = A_1..A_h`, `cens = C_1..C_h`, `outcome = Y_h`, `outcome_type = "binomial"`, `baseline = W`, time-varying blocks `[[], [Y_1, L_2], [Y_2, L_3]]` up to `h`, `k = Inf`, `.trim = 1`, shifted values from cleverly's plan. lmtp's `"survival"` outcome type is the absorbing reading, so it is not used. |
| pairing learner | cleverly: `CellMeansOn("outcomes", CellMeans())`, a new kind that keys on `Y_{<t}` (the design columns `Y_1..Y_{t−1}`), fitted on the plan's followers through `t`. lmtp: `SL.cellmeans.outcomes` keyed on `(Y_{<t}, A_{≤t})`, fitted on every row uncensored at `t`. At the prediction point `A_{≤t} = d_{≤t}(Y_{<t})`, the lmtp cell is the set of followers with that `Y_{<t}`, which is the cleverly cell. The key must hold `Y_{<t}`, because a rule follower is defined by `Y_{<t}` and `A_{≤t}` together. |
| why this learner | It omits `W` and `L`, so the outcome regression is wrong and the correction is nonzero in every replicate, at both fold counts. Saturated cell means would make the in-sample correction vanish, and the pairing would test nothing. With known ratios, `SDR` is consistent and its curve is exact to first order (`E[φ_1(m̄, r)] = ψ` for any `m̄`). So the truth and coverage gates are valid. The population limit is the truth in every plan (`sdr_limits.py`, "pairing" row). |
| size `n` | Declared rule, computed from the law: the smallest multiple of 1,000 at which the expected number of unseen-cell fits over the run is ≤ 0.01. An unseen cell makes lmtp return `NA`. The smallest cell has mass 0.0016 (always and rule at `t = 3`, `Y_1 = Y_2 = 1`). At R = 2,400 the expected count is 0.065 at n = 10,000, 0.018 at 11,000, and 0.005 at 12,000 (`pairing_n.py`). So `PRIMARY_N = 12,000`. A fast test recomputes it at the final R. |
| replicates | `primary_replicates(..., implementations=2)` from pilot P1. X32a needed 2,400 on the same law. |
| gates | G1r, before declaration: on 20 replicates of each scenario, \|ψ_cleverly − ψ_lmtp\| ≤ 1e-10 and max \|IC difference\| ≤ 1e-10 in every cell. Truth: the bias gate and the coverage floor for both implementations. Parity ratio on the committed rows (fast tier): \|cleverly − lmtp\| ≤ 1% of the RMS of lmtp's correction (estimate minus the first-node plug-in that the adapter returns), in every cell. Mutation N8 must fail it. |
| truth-gate necessity | The pairing learner's plug-in misses the truth at `h = 3` by −1.62 (never) and +1.22 (always) EIF-SE at n = 12,000 (`pairing_gap.py`, scaled from n = 2,000). A fit that skipped the correction would fail the bias gate in those cells. A fast test pins both gaps. The rule's gap (−0.24) is too small to count, and the test says so. |

**Property families** (cleverly only, Python, cloud). `n = 8,000` for calibration, as X32a
measured on this law.

| family | cells | fitted | role |
| --- | --- | --- | --- |
| C1 `interval_calibration` | every label, `__in_sample` | one fold, `CellMeansBackoff` outcome, GLM mechanisms. The derived `shrunken_se_control` and `noise_control` arms read these rows. | gated |
| C3 `interval_calibration` | `*_t3__crossfit` | five folds, same learners | gated |
| C6 `interval_calibration` | `*_t3__continuous` | the `CONTINUOUS` law, `q_bounds = (0, 1)`, `CellMeansBackoff` | gated |
| C5 | `*_t3__crossfit_boosted` | five folds, X32a's booster | reported (section 5.6) |
| C4 `simultaneous_coverage` | `all_reported` | the C1 band over 15 reported parameters, and its pointwise joint control. The control's exact limit is the joint coverage of 15 pointwise intervals under the law's correlation. | gated |
| `small_sample_calibration` | C1 and C6 at n = 2,000 | | reported |
| C2 `double_robustness` | five `*_t3` labels, n = 2,000 | `mechanism_correct` (`W`-only outcome, GLM mechanisms), `outcome_correct` (`CellMeansBackoff`, `W`-only mechanisms), `both_wrong` control (`W`-only outcome, intercept mechanisms). The control limit is `sdr_limit`: −1.82, +1.03, −0.76 and +2.07 EIF-SE at n = 2,000 (never, always, rule, always vs never; `sdr_both_wrong.py`). | gated |
| `correction_necessity` | five `*_t3` labels, n = 2,000 | positive: the `mechanism_correct` fit. Control: the same sequential regression with no correction, written in the study module without cleverly. Plug-in limit −1.82, +1.03, −0.79 (`pairing_gap.py`, `W`-only key). | gated |
| C7 `rule_necessity` | `rule_t{2,3}`, n = 2,000 | declared rule against the reversed rule (X32a `REVERSED_TRUTH`) | gated |
| N1 `repeated_outcome_necessity` | `{plan}_t{2,3}`, n = 2,000 | control: an end-of-study `SDR` fit of `max_{s ≤ h} Y_s`, earlier outcomes in the history, GLM mechanisms, `CellMeansBackoff`. GLM mechanisms are correct, so the limit is the absorbing g-formula whatever the outcome fit (Lemma 4). | gated |
| N2 `outcome_history_necessity` | `{never, always, always_vs_never}_t3`, n = 2,000 | control: every `Y_s` dropped from every history, cell means on `[W, L_2, …, L_t]` (correct for that history). Limit: X32a `HISTORY_FREE_LIMIT`. The rule reads `Y`, so its history-free reading is refused (X32a). | gated |
| N3 `full_history_necessity` | five `*_t3` labels, n = 8,000 | intercept mechanisms. Positive: full-history `CellMeansBackoff`. Control: Markov `[W, Y_{t−1}, L_t]`. Control limit `sdr_limit` with Markov regressions: −1.61, +0.97, −1.07, +1.86 EIF-SE at n = 2,000, doubled at 8,000. | gated |

No mixed sequential-DR family: `SDR` and `LTMLE` differ by at most 0.34 EIF-SE at n = 2,000 on
this law in such patterns (`sdr_limits.py`, `P_D2` and `P_D1`). The family would have nothing to
measure. The `longitudinal-sdr` study owns that property, and W1 carries it to every horizon
exactly.

### 5.4 `longitudinal-repeated-ipsi` (PR A)

**Primary, truth-calibrated, no comparator** (Kim's code has no pinned release).

| item | declaration |
| --- | --- |
| scenarios | `repeated_folds_5` (Algorithm 1) and `repeated_folds_1` |
| plans and estimands | `Incremental(0.5)`, `Incremental(1.0)` (the natural course, reference), `Incremental(2.0)`; horizons 1 to 3. 15 estimands: 9 means and 6 contrasts against the natural course. |
| learners | outcome `CellMeansBackoff`; treatment and censoring: X32a's GLM, correctly specified |
| why `n = 8,000` and not X19's 24,000 | X19 S2 needed 24,000 because its `π` was saturated cell means. That gives a second-order bias of order (cells)/n, from the tilt's nonlinearity in `π̂`, and a large fallback-read mass. Here `π̂` and `ω̂` are parametric and correct, so the `(π̂ − π)^2` term is of order p/n with p ≈ 6. The `(π̂ − π)(m̂ − m)` term is the product of an `n^{-1/2}` error and a small one. The saturated outcome fit reads its GLM backoff on 0.5% to 0.9% of node-3 rows at n = 8,000 (`fallback_mass.py`). By single robustness, that backoff error enters only through the product term. |
| escalation rule for `n` (declared before pilot P4) | If the 80% upper bound of \|standardized bias\| in any primary cell of pilot P4 exceeds 0.10, `n` doubles and P4 repeats on fresh pilot seeds, up to 32,000. |
| replicates | `primary_replicates(..., implementations=1)` from P4 |
| gates | bias and coverage floor on every cell |
| one-step necessity | Carried by the `single_robustness` family below. With a consistent `m`, the plug-in is consistent too, so the primary rows cannot show it. |

**Property families.**

| family | cells | fitted | role |
| --- | --- | --- | --- |
| C1 `interval_calibration` | every label, `__in_sample`, n = 8,000 | one fold, primary learners. Derived shrunken-SE and noise controls. | gated |
| C3 | `*_t3__crossfit` (5 labels: 3 means, 2 contrasts) | five folds | gated |
| C6 | `*_t3__continuous` | `CONTINUOUS`, `q_bounds = (0, 1)` | gated |
| C5 | `*_t3__crossfit_boosted` | booster outcome | reported |
| C4 `simultaneous_coverage` | `all_reported` (15) | C1 band and the pointwise joint control | gated |
| `small_sample_calibration` | C1 and C6 at n = 2,000 | | reported |
| `single_robustness` | `{0.5, 2}_t3` and their contrasts, n = 2,000 | positive: `W`-only `m`, GLM mechanisms; limit = truth (exact 0, `ipsi_limits.py`). Control `one_step_necessity`: the tilt plug-in with the same `W`-only `m` and `π̂`, written without cleverly. Limit: −2.23 (`δ = 0.5`), +1.94 (`δ = 2`) EIF-SE at n = 2,000. | gated |
| N1 `repeated_outcome_necessity` | `δ ∈ {0.5, 1, 2}` at `h ∈ {2, 3}`, n = 2,000 | control: an end-of-study `IPSI` fit of `max_{s ≤ h} Y_s`, earlier outcomes in the history. The mechanisms are correct, so by single robustness the limit is the absorbing tilt functional, whatever `m` is. Gap 11 to 18 EIF-SE at n = 2,000. | gated |
| N2 `outcome_history_necessity` | `{0.5, 2}_t3`, n = 8,000 | control: every `Y_s` dropped from every history. Cell means for `m`, `π` and `ω` on the coarse key (at most 96 cells at node 3, with the arm history), so every nuisance is the coarse projection and the limit is the coarse tilt functional exactly. Gaps −1.79 and +0.88 EIF-SE. Escalation: if pilot P6 shows the control's bias around its own limit above 0.15 at the 80% bound (the (cells)/n term of X19 S2), `n` doubles before declaration. | gated |

No N3 family for `IPSI`. Markov outcome regressions leave the limit at the truth when `π` and
`ω` are correct (exact 0), so the family would measure nothing. Markov mechanisms move it by at
most 0.39 EIF-SE at n = 8,000. E7 records that limit exactly.

### 5.5 Comparators

| estimator | comparator | decision |
| --- | --- | --- |
| `SDR` | `lmtp` 1.5.4 at `f04a2b47`, `cf_sdr` and `theta_dr(is_sdr = TRUE)` | Paired, as section 5.3 states. lmtp has no non-absorbing repeated-outcome mode, so the pairing runs one call per horizon on the truncated prefix. This is the X32a reduction, applied by the study and not by lmtp. Pairing tests the recursion, the seed and the per-horizon composition. It does not test the reduction itself, which W1 proves exactly. |
| `IPSI` | none | Kim's research code (`kwangho-joshua-kim/Incremental-dropout` at `6dc23fb4`) has no package and no tag. `npcausal::ipsi` has no dropout, reads an end-of-study `y`, and pools its treatment fit over `(id, time)`. A dropout-free pairing at each horizon would re-test what S1 already pairs at 1e-10, because W1 reduces each horizon to that end-of-study fit bitwise. It would not test dropout, which is where the repeated-outcome law matters. So it would add no measurement. This is the reason for omitting it, not study time. |

### 5.6 Why the booster arm is reported, not gated

With correct parametric mechanisms and an inconsistent outcome fit, `SDR`'s Wald variance is
asymptotically conservative (the mechanism scores are projected out). It is not calibrated, so
the two-sided calibration band would test a claim the theory does not make. For `IPSI`, condition
4 of Theorem 5.1 needs `sup ‖m̂ − m‖ · ‖π̂ − π‖ = o_P(n^{-1/2})`. With a parametric `π̂` and an
inconsistent `m̂`, the product is of order `n^{-1/2}`, so the interval is not covered at all. A
depth-2, 50-round booster has no established consistency on the 192 history-arm cells at node 3.
The cells report coverage and SE ratio with the reason on the evidence page.

### 5.7 Pilots

| pilot | study | what | size | sets |
| --- | --- | --- | --- | --- |
| P0 | SDR | lmtp timing on the owner's machine | 5 replicates at n = 12,000 | the parallel plan of the R phase |
| P1 | SDR | primary, paired | 400 replicates | `PRIMARY_REPLICATES` (rule) |
| P2 | SDR | C1, C3, C6 | 2,000 replicates per arm (X32a's R0) | `CALIBRATION_REPLICATES` |
| P3 | SDR | every property family | 400 replicates per family | each family's replicates |
| P4 | IPSI | primary, both scenarios | 400 replicates | `n` (escalation rule), `PRIMARY_REPLICATES` |
| P5 | IPSI | C1, C3, C6 | 2,000 replicates per arm | `CALIBRATION_REPLICATES` |
| P6 | IPSI | every property family | 400 replicates per family | each family's replicates; N2 `n` (escalation rule) |

The fast tier pins each pilot number and recomputes each size from it
(`test_*_budget_is_the_declared_rule_applied_to_the_pilot`, as X32a).

### 5.8 Compute budget

Single-thread fit times measured on the cloud container (`timing.py`), each one fit of every
cell: SDR 0.15 s at n = 2,000 (one fold), 0.51 s at 8,000 (one fold), 1.52 s at 8,000 (five
folds, backoff), 3.47 s (booster). IPSI 0.47 s, 1.78 s, 8.49 s and 5.46 s. The replicate counts
below are planning ceilings taken from X32a. The rules set the final counts.

| phase | where | estimate |
| --- | --- | --- |
| IPSI pilots P4 to P6 | cloud | ≈ 9 CPU-h |
| IPSI primary (2 scenarios, R ≈ 2,400, n = 8,000) | cloud | ≈ 7 CPU-h |
| IPSI C1, C3, C6 (R ≈ 8,000) | cloud | ≈ 30 CPU-h |
| IPSI reported arms and property families | cloud | ≈ 6 CPU-h |
| SDR pilots P2, P3 and P1's cleverly side | cloud | ≈ 3 CPU-h |
| SDR primary, cleverly side (R ≈ 2,400, n = 12,000) | cloud | ≈ 2 CPU-h |
| SDR C1, C3, C6 and reported arms | cloud | ≈ 10 CPU-h |
| SDR property families | cloud | ≈ 1.5 CPU-h |
| SDR P0, G1r, P1 and primary, lmtp side (18 calls a replicate) | owner's machine (R) | P0 measures it. The planning range is 1 to 3 s a call, so 12 to 36 CPU-h for the primary and 2 to 6 for P1 |

Total: about 69 CPU-h of Python, which runs in the cloud or in threads, and 15 to 45 CPU-h of R
on the owner's machine. The optional `CellMeans.predict` vectorization (F9) lands first, if at
all, and only as a result-neutral commit with a bitwise check.

## 6. Refusals

| case | behaviour | where |
| --- | --- | --- |
| an estimator kind outside `REPEATED_OUTCOME_KINDS` on a repeated outcome | `CapabilityError` before any learner, naming the missing per-horizon reduction (C2) | `refuse_repeated_outcome`; WS |
| `SDR` on an `IPSI` tilt plan | unchanged (`SDR_TILT_REFUSAL`) | |
| survival functionals, `view="survival"`, `incidence_total` and RMST on a repeated fit | unchanged X32a messages, now for all three kinds | WR |
| an odds ratio on a continuous repeated outcome | unchanged | WR |
| `horizons=` on an end-of-study fit, and `IncrementalMean(horizons=...)` on a point-treatment design | unchanged messages | existing tests; WC |
| a ratio or log functional of a level outside the outcome range | unchanged `refuse_sdr_scale` | |
| bootstrap on a repeated fit | diagnostic, no verdict | W11 |
| linear-remainder screen | not exposed for either estimator; unchanged | |

No new well-posed composition is left unsupported. W1 checks every composition the
end-of-study estimators accept, and every refusal they raise is the same on the repeated
outcome.

## 7. Documentation changes

Follow STE, the documentation procedure, `python -m tests.prose`, `python -m tests.prose --update`,
judged ledger rows in `tests/prose-report.md`, and `nox -s docs` before each handoff.

| file | change |
| --- | --- |
| `docs/technical-reference/longitudinal-tmle.md` | Line 254: `SDR` and `IPSI` fit a repeated outcome; each horizon is the truncated end-of-study fit. Around line 1149: replace the hand-truncation paragraph with the `IPSI` curve, the Theorem 3.1/4.1/5.1 mapping table, single robustness, dropout, and the band table of section 2.4. Add an `SDR` paragraph with Lemma 4 and Theorem 4 per horizon. In the repeated-outcomes section, add the estimator table and the per-horizon range warning. |
| `docs/technical-reference/scope-and-refusals.md` | Line 63: remove the row. Add the allowlist row. |
| `docs/technical-reference/natural-extension-verdicts.md` | Row (z) (line 57): `SDR` and `IPSI` ship. `IPSI` has published support (Kim Theorems 3.1, 4.1 and 5.1). `SDR` applies Díaz et al. per prefix. No new extension. |
| `docs/technical-reference/evidence.md` | Line 376: add the E1 to E8 instruments and the two studies. |
| `docs/references.md` (~1700) | Kim entry: `IPSI`'s repeated-outcome curve rests on Theorems 3.1, 4.1 and 5.1. Keep the arXiv locators and the code-provenance note. |
| `docs/technical-reference/method-evidence/repeated-outcome-sdr.md`, `repeated-outcome-ipsi.md` (new) | Evidence pages: law, families, controls and limits, sizes and pilots, verdicts, red-cell notes. Rows in `index.md` and `validation-grid.md`. |
| `docs/roadmap.md` | Remove X32b (line 711) and table row 1.13. F3 (line ~1099): "The mean of a repeated outcome at each horizon ships for `LTMLE`, `SDR` and `IPSI`." In PR A, the X32b section keeps part (a) only. |
| docstrings | C4, C5, C7 |

## 8. Order of work

| step | where | content | exit |
| --- | --- | --- | --- |
| 0 | — | X32a merged, or PR A rebased onto its branch | |
| 1 | cloud | **Pre-queue design review** by an independent reviewer: section 2's claims against the sources, the reuse of the law, every limit in sections 5.3 and 5.4 recomputed from the law module, the sizing rules, the C5 role, and the IPSI `n` argument. | review file with every finding closed |
| 2 | cloud | C8 refactor (X32a's tests stay green and its pilot-derived sizes reproduce exactly); C9, C10 and their pin tests | fast suite green |
| 3 | cloud | PR A code: C1 (both kinds), C2 with `{"tmle", "ipsi"}`, C3, C5, C6, C7 for `IPSI`; witnesses W1 (IPSI), W8, W13, WK, WS, E4 to E8, W7i, W11, W12, W16, WR, WC; mutations X32a M1–M9 and N1–N7 | every mutation fails its witnesses |
| 4 | cloud | IPSI study modules; smoke run; pilots P4, P5, P6; rules applied; sizes and pilot numbers written into the module docstrings ("declared before any run") | |
| 5 | cloud | second design review of the declared IPSI study | |
| 6 | cloud | IPSI full run, verdicts, evidence page, docs, prose ledger, `nox -s docs`, fast suite | PR A ready |
| 7 | cloud | PR B code: add `"sdr"`, the `SDR` docstrings, W1 (SDR), E1 to E3, W7s, N4; SDR study modules; R adapter and runner | |
| 8 | owner | P0, G1r (20 replicates per scenario at 1e-10), P1 | |
| 9 | cloud | P2, P3; rules applied; declared | |
| 10 | cloud + owner | second design review; full runs (Python in the cloud, lmtp on the owner's machine) | |
| 11 | cloud | verdicts, parity-ratio gate, N8, evidence page, docs, prose ledger, `nox -s docs`, fast suite | PR B ready |

## 9. Sizing of the change

| part | PR A (shared + IPSI) | PR B (SDR) |
| --- | --- | --- |
| `src/` | ~150 changed lines in 4 files | ~40 lines in 3 files |
| witnesses and mutations | ~900 lines | ~400 lines |
| law and sizing support | ~600 lines (C8, C9, C10) | ~150 lines |
| study modules and method tests | ~1,800 lines | ~2,000 lines, R ~150 lines |
| artifacts | CSVs and a manifest | CSVs and a manifest |
| docs | ~250 lines | ~150 lines |

## 10. Why two PRs

The project validates a shipped method by its rows in the validation grid. So each estimator
ships with its own study. `IPSI` is Python only, and its phases all run in the cloud. `SDR`'s
primary needs the R phase on the owner's machine. One PR would hold the `IPSI` evidence
until the R phase ends, with no gain in what either study measures. C1 fixes both kinds in PR A
because it is a defect in shared dispatch. `SDR` stays refused through the allowlist until PR B,
and C6 keeps `CausalStudy` consistent with the refusal in the meantime.

## 11. Open decisions and open checks

Open decisions: none.

Open check: the published version of Kim, Kennedy and Naimi (2021), *J Causal Inference*
9(1):302–344, was not read. The degruyter page fetch returned a client error, and the doi.org
resolver returned a proxy 429. I did not retry. Every locator in this plan and in the docs is
arXiv v3. Step 1's reviewer, or any session with access, confirms that Theorems 3.1, 4.1 and 5.1,
condition 4, and Algorithm 1 keep their numbers and statements in the published version, and
whether the publisher fixed the typographical errors listed in section 2.3.

A second attempt on 2026-10-14 confirmed every locator and all four errors in arXiv v3. It could
not reach the published text: doi.org and Europe PMC returned 429, degruyter and Semantic Scholar
returned client errors, and the proxy refused direct PDF downloads. arXiv v3 (posted 2021-11-25,
text dated 2020-11-18) carries the journal DOI but no journal reference. The docs cite arXiv v3
locators until a reader confirms the published numbering.

## 12. Scripts behind the numbers (`reviews/x32/x32b-scripts/`)

| script | result |
| --- | --- |
| `probe_reduction.py` | refusal lifted plus C1: bitwise reduction for `SDR` (never, always) and `IPSI` (`δ = 0.5, 2`) at 1 and 5 folds |
| `ipsi_law_check.py`, `ipsi_law_check.log` | IPSI truths, EIF SDs, mean check, mechanism-term share, absorbing and history-free gaps, contrast sizes, cross-horizon correlations, Gateaux check (3.1e-8) |
| `ipsi_empirical_check.py` | cleverly `IPSI` equals the empirical Kim functional (6e-17) and its curve equals the EIF (3e-14) at n = 40,000 |
| `sdr_empirical_check.py` | cleverly `SDR` equals the empirical functional (6e-17) |
| `ipsi_limits.py` | single robustness, not-DR, intercept, Markov and plug-in limits for `IPSI` |
| `sdr_limits.py`, `sdr_both_wrong.py` | `SDR` and `LTMLE` limits under every pattern, and the `both_wrong` limit |
| `pairing_gap.py`, `pairing_cells.py`, `pairing_n.py` | plug-in gaps by learner key; pairing cell masses; the declared `n` rule |
| `fallback_mass.py` | fallback-read mass of saturated cell means under a tilt |
| `timing.py` | single-thread fit times |
