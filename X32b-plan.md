# X32b plan: repeated-outcome curves for `SDR` and `IPSI` (rev 2.1)

Base: `origin/main` plus the X32a branch `claude/project-thread-hk5ncx` at `bc22d20c` (not merged
when this plan was written). Every line number below is a line on that commit. Rev 1 numbers come
from the scripts in `reviews/x32/x32b-scripts/`. Rev 2 and rev 2.1 numbers come from the probes
in `reviews/x32/x32b-rev2-scripts/`. That directory is flat and self-contained: it holds a copy of
each rev 1 module that a probe imports. Run any probe there as `python <probe>.py`, with the
cleverly checkout at `bc22d20c` on `PYTHONPATH`. Section 12 lists both sets, and each number
names its probe where it appears.

## Revision 2.1

Rev 2.1 fixes the seven defects that the confirmation review of rev 2 found
(`x32b-confirm/confirm-review.md`, with its probes). That review found every rev 2 finding
closed. "Review C1" to "review C7" name its findings. Plain C1 to C7 still name property
families.

| finding | sections changed | change |
| --- | --- | --- |
| review C1 (MEDIUM) | 0, 4.1 (WA), 5.2, 5.3, 5.4, 5.6, 5.7, 5.8, 11, 12 | The calibration rule has a declared cap. If no `R` up to 50,000 meets the budget, the run uses 50,000 and the gate decides. The cap is not a diagnosis. For every simulated truth with SE ratios in [0.95, 1.05], a correct implementation goes red with P ≤ 0.0092. P2 and P5 draw 8,000 per arm. The wrong sentence about ratios of 0.93 to 0.96 is corrected (`calibration_cap.py`). |
| review C2 (MEDIUM) | 0, 3 (K8), 4.1 (WN), 5.2 | Clause (d) and every `n` rule use a robust reading: X32a's pooled reading after a declared outlier test, which reads an outlying cell alone. One `IPSI` primary cell at 0.18 now fires the rule with P = 0.994, against 0.048 in rev 2 (review `single_cell.py`). In every simulated pattern, a quiet rule is followed by a red bias gate with P ≤ 0.0021. WN adds the one-cell case. A per-cell clause without the outlier test is rejected: it fired with P = 1.00 at a safe common bias of 0.10 (`n_rule.py`, `n_rule_unpooled_rejected.py`). |
| review C3 (LOW) | 0, 5.2, 5.4 | C6's `n` rule reads the gate that C6 has: the coverage half at the cap, at SE ratio 1. On 8,000-draw pilots it fires with P = 0 at zero bias and at 0.30, 0.002 at 0.40, and 0.975 at 0.45. The coverage band fails at 0.481. Rev 2's rule fired with P = 0.481 at 0.12 (`c6_coverage_rule.py`, `c6_rule_pilot4000.py`). |
| review C4 (LOW) | 0, 4.1 (WA), 5.2 | The allocation uses the union bound, which holds under any dependence: failure 0.001 for discrimination and `d = 0.016333` for each sized instrument, split `d/2`, `d/F`, and over the calibration terms. The planning sizes do not move (`allocation.py`). |
| review C5 (LOW) | header, 12 | The probe directory is flat and self-contained. Copies of the rev 1 modules that the probes import sit beside them, and no probe edits `sys.path`. The header and section 12 name `reviews/x32/x32b-rev2-scripts/`. |
| review C6 (LOW) | 3 (K11), 4.1 (WP), 8, 10, 11 | PR B has a declared fallback. If `--defer-reference` is not on `main`, PR B uses the driver's existing no-reference shape and labels the evidence as text. PR C re-runs the Python phase on the same seeds and checks its rows against PR B's to 1e-10. |
| review C7 (LOW) | 5.2, 5.3, 5.6, 12 | `allocation.py` uses the `SDR` N1 gap of 11.9 and the rev 2.1 planning sizes. The two-sided C5 figure is 11,600 with the C4 term. Section 5.2 restates from the tables which biases move `n`. |

## Revision 2

Rev 2 adopts every finding of the pre-queue design review
(`reviews/x32/x32b-design-review.md`) and the new project merge rule: a method merges once its
Python studies pass. R comparator studies block nothing and are registered when their results
arrive. The rows below record rev 2. Where rev 2.1 changes a rule or a size, the Revision 2.1
table says so, and the body of the plan holds the rev 2.1 text.

| finding | sections changed | change |
| --- | --- | --- |
| H1 | 4.1 (WN), 5.2, 5.4, 5.7, 12 | The IPSI `n` rule is now a declared predictive rule: `n` doubles when the pooled probability that every primary bias check passes at 2,400 replicates is below its share. On a 2,000-draw pilot it fired 0 times in 20,000 exactly unbiased pilots (95% bound 1.5e-4). Rev 1's rule fired with P = 0.986 (`escalation_rule.py`, `bounds.py`, `rerun_escalation.out`). |
| H2 | 0, 3, 4.2, 5.2, 5.3, 5.5, 5.7, 5.8, 7, 8, 9, 10 | The `SDR` merge reads its Python rows only. The lmtp rows, G1r, the parity-ratio gate and N8 move to registration PR C, under the `--defer-reference` mechanism and the registry's "comparator pending" state. The pairing columns stay. New fast-tier mutation N8' scales the correction by 0.9 and fails E2 and E3 without R (`exact_witnesses.py`). |
| H2, section 10 | 8, 9, 10 | Four PRs: PR 0 (shared code), PR A (`IPSI`), PR B (`SDR`) and PR C (lmtp registration). A and B run in parallel after PR 0 and merge independently. |
| M1 | 2.4, 5.3, 5.4, 5.6 | `SDR` C5 is gated one-sided: the lower halves of the calibration band. `IPSI` C5 stays reported, with the corrected reason. Section 5.6 names the X32a difference. |
| M2 | 4.1, 4.2, 5.1, 5.5 | Mutation N9 (`ω := 1`) must fail E1, E2, E3, E5 and E6. E6 gets a nonzero precondition. Sections 5.1 and 5.5 state the dropout numbers (`exact_witnesses.py`, `rerun_limits_extra.out`). |
| M3 | 5.3, 5.4, 5.7 | N1 draws `n = 8,000` in both studies with `CellMeansBackoff`, and carries the H1 `n` rule (`escalation_property.py`, `sdr_n1_gaps.py`). |
| M4 | 0, 5.2, 5.3, 5.4, 5.7, 5.8, 11, 12 | A declared allocation: discrimination checks 0.999 in all, and each of the three sized instruments 0.98338. A correct implementation passes each study with probability at least 0.95. Sizes are recomputed (`allocation.py`). The calibration pilots P2 and P5 draw 4,000 per arm. On 2,000-draw pilots, an exactly calibrated study needs more than 50,000 replicates at the 0.98338 share with P = 0.243 (`IPSI`) and 0.182 (`SDR`). On 4,000-draw pilots, P = 0.008 and 0.012 (`calibration_h0.py`, `calibration_pilot.py`). |
| L1 | 1, 3 | Anchors moved to `bc22d20c`. F3 is fixed there, and K2 and K6 rebase on `REPEATED_OUTCOME_REFUSAL`. |
| L2 | 5.3, 5.4 | Every gated control limit is stated, including the rule contrasts, the IPSI contrasts, C7 and `SDR` N2 (`rerun_limits_extra.out`, `allocation.py`). |
| L3 | 5.3 | The primary truth-gate necessity uses the declared key: 11 of 13 cells (`sdr_primary_necessity.py`). |
| L4 | 4.2 | X32a M1 must fail E2, E6 and W1. E4 reads no cleverly code. |
| L5 | 2.1, 2.3, 3, 4.1, 5.1 | Kim's `X_t` maps to `L_t`. Theorem 5.1 wording. Censoring inputs per node. Code changes are renamed K1 to K12, and the `T = 2` laws are named `T2_BINARY` and `T2_CONTINUOUS`. |
| L6 | 5.4, 5.7 | P5 reports the C6 fallback mass. C6 carries the H1 `n` rule (`c6_rule.py`, `rerun_fallback_continuous.out`). |
| L7 | 5.4, 5.7 | Every pilot that feeds a declared rule draws at least 2,000 replicates: P1, P3, P4 and P6 draw 2,000, and the calibration pilots P2 and P5 draw 4,000 (M4). |
| L8 | 4.1 | New exact witness E2b: sequential double robustness at a mixed pattern (`exact_witnesses.py`). |

## 0. Summary

| item | decision |
| --- | --- |
| reduction | Each horizon `h` of `SDR` and `IPSI` is the end-of-study fit of the panel truncated after node `h`, with `Y_h` the outcome and `Y_s` (`s < h`) covariates. X32a already wired the seed (`seed_carried(..., horizon=h)`) into `sdr._recursion` and `ipsi._recursion`. A probe that lifts the refusal and fixes one keying bug reproduces the truncated fits bitwise: \|Δψ\| = 0 and \|ΔIC\| = 0, at 1 and 5 folds (`probe_reduction.py`). |
| code | One bug fix (the fit keying in `_run_sdr` and `_run_ipsi`), an allowlist in place of the refusal, a per-horizon range in the one-step range warning, `horizons` on `IncrementalMean` and `IncrementalEffect`, `_sequential_methods` reading the allowlist, and docstrings. No estimator algorithm changes. |
| IPSI theory | Kim, Kennedy and Naimi (2021) Theorem 3.1 at `t = h` is the truncated end-of-study functional. Theorem 4.1 is the X19 influence function on the prefix. Theorem 5.1 gives the joint Gaussian process over `(δ, t)`. The shipped band covers the declared finite grid of `δ` times the declared horizons. |
| SDR theory | Díaz et al. (2023) Equation (4), Lemmas 3 and 4 and Theorem 4 apply per horizon to the prefix. The joint band over plans × horizons follows from the stacked influence curves (Cramér–Wold, fixed dimension). |
| merge rule | A method merges once its Python studies pass. The lmtp rows of `SDR` block nothing. PR C registers them when the owner's R run ends. Until then the registry holds the study as "comparator pending", and the docs label the evidence "Python property evidence, comparator run pending". |
| SDR study | `longitudinal-repeated-sdr`. The Python primary keeps the pairing design: `n = 12,000`, `ratio__<plan>__<node>` columns, injected folds, and cell means keyed on `Y_{<t}` among followers. lmtp 1.5.4 `cf_sdr` pairs on the same draws at registration. Truth-calibrated property families run on the X32a law. Fast-tier witnesses E2, E3 and mutation N8' carry the correction's exactness to the merge without R. |
| IPSI study | `longitudinal-repeated-ipsi`. Truth-calibrated and unpaired. `δ ∈ {0.5, 1, 2}`, horizons 1 to 3, dropout informative given history. `npcausal` is not a comparator (section 5.5). |
| law | Reuse the X32a law (`tests/studies/ltmle_repeated_law.py`), extended with tilt functionals, Kim's influence function, and one-step limit functionals. Section 5.1 gives the reasons. |
| family-wise pass | Each study passes with probability at least 0.95 for a correct implementation, by the union bound, which holds under any dependence. Discrimination checks may fail with probability 0.001 in all. The primary, the calibration terms and the property bias checks may fail with 0.016333 each (`allocation.py`). |
| calibration cap | If no `R` up to 50,000 meets the calibration budget, the run uses 50,000 and the gate decides. For every simulated truth with SE ratios in [0.95, 1.05], a correct implementation goes red with P ≤ 0.0092. P2 and P5 draw 8,000 per arm (`calibration_cap.py`). |
| declared `n` rules | One predictive rule for the primaries, N1 and `IPSI` N2, on a robust reading: X32a's pooled reading after a declared outlier test, so that a bias in one cell is seen. At zero bias it fires with P ≤ 0.0006 (bound 9.7e-4). In every simulated pattern, a quiet rule is followed by a red bias gate with P ≤ 0.0021 (`n_rule.py`, `bounds.py`). `IPSI` C6 has its own rule, keyed to its coverage band (`c6_coverage_rule.py`). |
| PRs | PR 0: shared code, no study. PR A: `IPSI` and its study. PR B: `SDR` and its Python study. PR C: the lmtp registration. A and B run in parallel after PR 0. Section 10 gives the reasons. |
| open decisions | None. Section 11 lists the open checks and one dependency. |

## 1. Findings from the code survey

Anchors are lines at `bc22d20c`.

| # | finding | evidence | consequence |
| --- | --- | --- | --- |
| F1 | `_run_sdr` (estimator.py:2639, key at :2682) and `_run_ipsi` (:2707, key at :2750) key each fit with `_fit_key(cell.label, cell.cause, cell.horizon, data.is_survival)`. A repeated outcome is not survival, so every horizon gets the same key. `_run_recursion` (:2489, keys at :2614 and :2631) uses `data.reports_curve`. | Unpatched `SDR` on a repeated outcome raised `KeyError: 'never @ t=3'` in `_estimates` (`probe_reduction.py`; the design review reproduced it). | Fix: `data.reports_curve` in both places (K1). On an MSM fit the same collision silently drops per-cell fits from `result.fits`. The `by_cell` projection uses tuple keys and is not affected. |
| F2 | `tests/unit/test_repeated_outcome_subclasses.py` enumerates the subclasses of `LTMLE`. `SDR` and `IPSI` subclass `_SequentialEstimator`, not `LTMLE`. | `issubclass(SDR, LTMLE)` and `issubclass(IPSI, LTMLE)` are `False`. `_SequentialEstimator.__subclasses__()` is `[LTMLE, SDR, IPSI]`. | The X32a acceptance test is vacuous for both estimators. It must enumerate `_SequentialEstimator`. |
| F3 | Fixed at `bc22d20c`. `CausalStudy._sequential_methods` (study.py:3266) returns `REPEATED_OUTCOME_REFUSAL` for `sdr` and `ipsi` on a repeated design (:3279 to :3281). The constant lives at `src/cleverly/methods.py:76` and names roadmap row X32b. `refuse_repeated_outcome` (estimator.py:543) raises it, from the call at :3413. | Commit `bc22d20c`. | K2 rewrites the constant and drops the roadmap row. K6 replaces the `is_repeated` branch with the allowlist. |
| F4 | `_warn_parameter_space` (estimator.py:267, called at :3611 for `sdr` and `ipsi` only) uses `(scaler.lower, scaler.upper)` for a continuous outcome. On a repeated outcome that scaler pools every node (`observed_outcomes()`, W14). A level of `E[Y_2^d]` outside `Y_2`'s range but inside `Y_1`'s range gets no warning. `T2_CONTINUOUS` has `Y_1 ∈ {-0.5, 0.5, 2.0}` and `Y_2 ∈ {0, 0.5, 1}`. | estimator.py:279; `tests/discrete_law_repeated.py` docstring. | Per-horizon range (K3). |
| F5 | `IncrementalMean` and `IncrementalEffect` (study.py:1573, 1593) have no `horizons` field. The longitudinal route sets `horizons = None` for them (study.py:2892). `RegimeMean`, `RegimeContrast` and `MSMProjection` carry `horizons`. | study.py:2890 to :2895. | Add the field and route it (K5). |
| F6 | The docstrings of `SDR` (estimator.py:4229) and `IPSI` (:4449) describe `horizons` as "the survival horizons". | | Rewrite them (K4). |
| F7 | `bootstrap_design_kind` (estimator.py:4752) returns `None` on a repeated outcome (:4787 to :4794), so the bootstrap is a diagnostic. This holds for every kind. | | No change. A witness extends W11 to both estimators. |
| F8 | `project_sdr_cells` (msm.py:1105) serves `SDR` and `IPSI` and reads each cell's `φ_1`. The caller builds one cell per `(plan, horizon)`, each from its own seed. | `_run_sdr`, `_run_ipsi`, `by_cell`. | A working model over horizons works once the refusal goes. Witnesses W7s and W7i cover it. |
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

Notation map to Kim et al. Kim's history is `H_t = (X̄_t, Ā_{t−1}, Ȳ_{t−1})`, and the data order
is `Z = (X_1, A_1, R_2, R_2(Y_1, X_2, A_2), …)`.

| Kim | cleverly |
| --- | --- |
| `X_t` | `L_t` (`Y_{t−1}` is a separate component of `H_t`) |
| `R_{t+1}` (after `A_t`, before `Y_t`) | `C_t` |
| `π_t(h_t) = P(A_t = 1 \| H_t, R_t = 1)` | the treatment mechanism, fitted on rows uncensored through `t − 1` |
| `ω_t(H_t, A_t) = P(R_{t+1} = 1 \| H_t, A_t, R_t = 1)` | the censoring mechanism `P(C_t = 1 \| H_t, A_t, C_{t−1} = 1)` |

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
correct `m`, the limit misses by 0.0028 at `δ = 0.5, h = 3`. Condition 4 of Theorem 5.1 at
`r = s` bounds the remainder by `‖π̂_s − π_s‖²`. The design review could not read Kim's appendix
Lemmas F.2, F.7 and F.8, so the claim that the term has a nonzero coefficient rests on E7.

### 2.3 Kim et al. (2021) mapped to code

Locators are arXiv v3. Section 11 records why the published version was not checked.

| source | statement | code | witness |
| --- | --- | --- | --- |
| Theorem 3.1 | `ψ_t(δ) = ∫ μ(h_t, a_t, R_{t+1}=1) ∏_{s ≤ t} q_s(a_s \| h_s, R_s=1) dP(x_s \| h_{s−1}, a_{s−1}, R_s = 1)`, `μ = E[Y_t \| H_t, A_t, R_{t+1}=1]` | `tilt_propensities` (`q_t`), `ipsi._recursion` (`m̄_t`), `seed_carried(horizon=h)` (`μ` reads `Y_h`), fit rows uncensored through `t` | E4: the law functional equals forward composition (5.6e-17 on the X32a law, `ipsi_law_check.py`) |
| Theorem 4.1 | the uncentered influence function, a sum over `s ≤ t` of weighted residual and mechanism terms | `ipsi._weights` (`W_t`), `ipsi._recursion` (residual and mechanism terms) | E5: the fitted curve equals the complex-step Gateaux derivative on the exact law. The X19 review showed that Kim's sum telescopes to the ipsi.py form. On the X32a law the telescoped function has mean `ψ` and matches a central-difference Gateaux derivative to 3.1e-8 over 60 path directions. |
| Theorem 5.1 | Conditions 1 to 4. Condition 4 is `(sup_δ ‖m_{δ,s} − m̂_{δ,s}‖ + ‖π_s − π̂_s‖)(‖π̂_r − π_r‖ + ‖ω̂_r − ω_r‖) = o_P(n^{-1/2})` for all `r ≤ s ≤ t`. The theorem states convergence to a Gaussian process `G` in `ℓ^∞(D)`. The covariance `E[φ̃(δ_1,t_1) φ̃(δ_2,t_2)]` and the multiplier band's supremum over `δ ∈ D, 1 ≤ t ≤ T` (Section 5.2) give the joint index `(δ, t)`. | `_estimates` (per-cell Wald), `_bands` (multiplier band over the stacked curves of every reported estimate) | E8 and C4 |
| Appendix A, Algorithm 1 | the cross-fitted estimator with dropout; it averages fold means | `fit_cells_ipsi`: training-fold recursion with a pooled mean; equal to the fold-mean average at equal fold sizes (ipsi.py docstring) | X19 S2 |

arXiv v3 has four typographical errors that the docs already note or must note (re-read
2026-10-14 against arXiv v3; the design review confirmed all four):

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
| `SDR` with correct parametric mechanisms and an inconsistent outcome fit: conservative, not calibrated | The influence function of `ψ̂` is `φ(m̄, r)` minus its projection on the mechanism scores. The Wald variance reads `Var φ(m̄, r)`, which is at least the true variance. So coverage is asymptotically at least nominal. The study gates that one-sided claim (C5, section 5.6). | projection argument for a doubly robust estimator with maximum-likelihood mechanisms |
| `IPSI` with an inconsistent `m`: no interval claim | The `(π̂ − π)(m̂ − m)` term is first order, so the influence function is not `φ`. `ψ(δ)` depends on `π`, so the projection argument does not apply, and the direction of the variance error is not known. | condition 4 |
| `SDR` with sequential double robustness only: no interval claim | The estimator is consistent (Lemma 4), but its stacked curve is not the influence function of `ψ̂`. | Theorem 4 |

## 3. Code changes, by file (on top of main + X32a)

Rev 1 called these C1 to C12. Rev 2 renames them K1 to K12, because C1 to C7 also name property
families.

| id | PR | file | change |
| --- | --- | --- | --- |
| K1 | 0 | `src/cleverly/longitudinal/estimator.py` (`_run_sdr` :2682, `_run_ipsi` :2750) | `_fit_key(cell.label, cell.cause, cell.horizon, data.reports_curve)` in both `fits` comprehensions. |
| K2 | 0, A, B | same (`refuse_repeated_outcome`, :543) and `src/cleverly/methods.py:76` | Add `REPEATED_OUTCOME_KINDS: frozenset[str]` beside `refuse_repeated_outcome`. PR 0 sets `{"tmle"}`. PR A adds `"ipsi"`, and PR B adds `"sdr"`. `refuse_repeated_outcome` raises `CapabilityError` only for a kind outside the set. Rewrite `REPEATED_OUTCOME_REFUSAL` to name the missing piece and no roadmap row. The text names the kinds of the set, so it stays true in every PR: "`{name}` has no per-horizon reduction for a repeated outcome. `{kinds}` fit one; each horizon is the end-of-study fit of the panel truncated after it." Rewrite the docstring to cite `tests/unit/test_repeated_outcome_subclasses.py` over `_SequentialEstimator`. The call site at :3413 does not change. |
| K3 | 0 | same (`_warn_parameter_space`, :267, and its call at :3611) | Pass a range per reported level instead of one range. Binary or survival outcome: `[0, 1]`, as now. Continuous end-of-study outcome: `(scaler.lower, scaler.upper)`, as now. Continuous repeated outcome: `q_bounds` when declared, else the range of `OutcomeScaler.from_outcome(Y_h on uncensored_through(h))`, with the same padding as the derived scaler. The caller builds a `{name: (low, high)}` map from `fits` (each `RegimenFit` carries its horizon) and passes it. The message prints the range of each level that leaves its own range. `refuse_sdr_scale` checks sign and the unit interval, not the range, so it does not change. |
| K4 | A, B | same (`SDR` :4229, `IPSI` :4449, class and `fit` docstrings) | `horizons`: "the horizons of a survival or repeated outcome; `None` reports every node". State that `outcome=Repeated([...])` reports one mean per horizon, each from the truncated end-of-study fit. `IPSI` cites Kim Theorems 3.1, 4.1 and 5.1. `SDR` cites Díaz Theorem 4 per horizon. Numpydoc `name : type` form. |
| K5 | A | `src/cleverly/study.py` (`IncrementalMean` :1573, `IncrementalEffect` :1593) | Add `horizons: Sequence[int] \| None = None` with a `Parameters` entry. The longitudinal route (:2892) sets `horizons = estimand.horizons` for both. The point-treatment check reads `getattr(actual, "horizons")` and already refuses. The `IncrementalEffect` example stays valid. |
| K6 | 0 | `src/cleverly/study.py` (`_sequential_methods`, :3266) | Replace the `is_repeated` branch (:3279 to :3281) with the allowlist: on a repeated design, each of `tmle`, `sdr` and `ipsi` is available only when its kind is in `REPEATED_OUTCOME_KINDS`, and the reason string is the K2 message. PR A and PR B need no edit here. |
| K7 | A, B | `src/cleverly/longitudinal/ipsi.py`, `sdr.py` (module docstrings) | One paragraph each: on a repeated outcome the recursion of horizon `h` is the end-of-study recursion of the prefix (Kim Theorem 3.1 at `t = h` for `IPSI`). No code change. |
| K8 | 0 | `tests/studies/repeated_sizing.py` (new) | Move the sizing machinery out of `ltmle_repeated_properties.py`: `PILOT_LEVEL`, `BUDGET_STEP`, `PRIMARY_*` constants, `PilotGroup`, `heterogeneity_bound`, `pooled_pass_probability`, `effective_cells` (taking a correlation function), `bias_equivalent_probability`, `bias_discriminated_probability`, `coverage_floor_pass_probability`, `calibration_pass_probability`, `primary_replicates`, `calibration_replicates`, `property_bias_replicates`. Parameterize each by the study's `Margins`, its label-correlation function and its pass targets. X32a passes its declared 0.95 targets, so its sizes reproduce exactly. Add the rev 2.1 rules of section 5.2: the union-bound allocation constants, the robust reading (`robust_probability`, with its outlier test), clause (d) of the primary rule, `n_rule_fires`, the C6 coverage rule, the calibration rule's union over terms and its cap, the one-sided C5 cell probability, the bias-aware coverage half and the C4 joint-band term. Port them from `rev21_rules.py`. This is a refactor for X32a and needs no regeneration (CLAUDE.md). Add the new module to X32a's `StudyRecord` module list (`test_study_provenance.py` checks completeness). |
| K9 | 0 | `tests/studies/ltmle_repeated_law.py` | Add: `tilt_functional(delta, horizon, *, history, absorbing, mechanisms)` (Theorem 3.1 by iterated conditional means over the paths); `tilt_counterfactual(delta, horizon)` (forward composition); `ipsi_eif(delta, horizon, *, reference)` (telescoped form) and `ipsi_eif_sd`; `ipsi_limit(delta, horizon, *, m_kind, pi_kind, omega_one)` (population limit of the one-step estimator); `ipsi_plug_in_limit`; `sdr_limit(plan, horizon, q, g)` and `sdr_plug_in_limit(plan, horizon, key)`. Port them from `ipsi_law_check.py`, `ipsi_limits.py`, `sdr_limits.py` and the rev 2 probes. Fast tests pin every value used below. |
| K10 | 0 | `tests/discrete_law_repeated.py` | Add `RepeatedLaw.tilt_functional(delta, horizon)` on the cell probabilities (so the complex-step Gateaux derivative applies), `tilt_counterfactual_value` by forward composition, the known-mechanism tables the witnesses declare, and the E2, E2b, E6 and N9 law-side values of `exact_witnesses.py`. |
| K11 | A, B | study modules (section 5) | PR A: `tests/studies/canonical_ipsi_repeated.py`, `tests/studies/ipsi_repeated_properties.py`, `tests/canonical/ipsi_repeated/`. PR B: `tests/studies/canonical_sdr_repeated.py`, `tests/studies/sdr_repeated_properties.py`, `tests/canonical/sdr_repeated/` with `regenerate.py` run under `--defer-reference`, or under the declared fallback of section 10 if that flag is not on `main`. Register both in the study registry and add their rows to the implementation validation grid. |
| K12 | C | R | `tests/canonical/lmtp_sdr_repeated_adapter.R` (new) sources `lmtp_sdr_adapter.R` unchanged, so the gated hash of `longitudinal-sdr` does not move. It adds `SL.cellmeans.outcomes`, which keys on the design columns named `^Y[0-9]+$` and `^A[0-9]+$` and returns `NA` on an unseen cell, through the same `run_ensemble` dispatch. `tests/canonical/longitudinal_repeated_sdr_runner.R` (new) calls `lmtp_sdr_with_folds` once per `(plan, horizon)` on the truncated frame. The container is `tests/canonical/lmtp_crossfit/Dockerfile`, unchanged. |

## 4. Witnesses and mutation controls (fast tier)

### 4.1 Witnesses

The exact laws are `T2_BINARY` and `T2_CONTINUOUS`, the plan's names for the `BINARY` and
`CONTINUOUS` laws of `tests/discrete_law_repeated.py` (`T = 2`, `N = 2·4^7` rows realize each law
exactly). There, `Y_2 = 0` given `Y_1 = 1` with probability ≥ 0.3, the declared absorbing gap is
0.05, and the declared history gap is 0.02. `H_1 = W` on these laws, so a `W`-only regression is
saturated at node 1, and a correction at `h = 1` is zero in sample. The sampled witnesses use the
`T = 3` `panel()` of `tests/unit/test_repeated_outcome.py`. "The X32a laws" are `BINARY` and
`CONTINUOUS` of `tests/studies/ltmle_repeated_law.py` (`T = 3`).

| id | PR | file | statement | why it is not vacuous |
| --- | --- | --- | --- | --- |
| W1 | A, B | `test_repeated_outcome.py` | Parametrize the existing W1 over kind ∈ {`LTMLE`, `SDR`, `IPSI`} × the 13 `COMPOSITIONS`, plus two `IPSI` compositions: `incremental` (tilts `δ ∈ {0.5, 2}` and `Incremental(1.0)`) and `incremental_folds`. For each horizon, the repeated fit's estimate and curve equal the truncated end-of-study fit's to 1e-12. Where the end-of-study fit of a kind refuses a composition, the repeated fit raises the same exception type and message. PR A adds the `IPSI` rows and PR B the `SDR` rows. | `probe_reduction.py`: bitwise equality at 1 and 5 folds. Without K1, `SDR` raises `KeyError`. |
| W8 | A, B | same | `horizons=[T]` equals the end-of-study fit, for each kind. | |
| W13 | A, B | same | A permuted `outcome` field moves no estimate, for each kind. | |
| WK | 0 | same (new) | `result.fits` has one key per `(plan, horizon)`, with and without `msm=`, for `SDR` and `IPSI`. In PR 0 the test adds both kinds to `REPEATED_OUTCOME_KINDS` by monkeypatch. | Fails under F1's bug, with or without an MSM. |
| WS | 0 | `test_repeated_outcome_subclasses.py` (rewrite) | Enumerate every concrete subclass of `_SequentialEstimator`, recursively. A kind in `REPEATED_OUTCOME_KINDS` reduces (W1 at one composition). Any other kind refuses with the K2 message. A test-local subclass with `_estimator = "x"` refuses. | F2. The test-local class fails if the allowlist goes. |
| E1 | B | `test_influence_gateaux_repeated.py` (extend) | `SDR` with saturated cell means and estimated mechanisms on `T2_BINARY` and `T2_CONTINUOUS`: estimate = g-formula, and curve = complex-step Gateaux derivative, at every horizon and contrast. | Checks the curve. The point check is vacuous for the correction, so E2 exists. N9 moves the curve by at least 0.33 at every cell (`exact_witnesses.py`). |
| E2 | B | same | `SDR` with `W`-only outcome regressions and the law's mechanisms declared known: the estimate equals the truth at every horizon. At `h = 2` the `W`-only plug-in misses the truth by a declared nonzero gap: +0.1141 (never), −0.1050 (always), −0.0024 (`treat_if_high`) on `T2_BINARY`; −0.0215, +0.0287, −0.0069 on `T2_CONTINUOUS` (`exact_witnesses.py`). A precondition test asserts each gap is nonzero. At `h = 1` the gap is zero by construction, and E3 carries that horizon. | The correction carries the whole gap at `h = 2`. |
| E2b | B | same (new) | Sequential double robustness at a mixed pattern. `P_mix`: the node-2 regression on `W` alone (wrong) with the true node-2 ratio, and the node-1 regression saturated in `W` (correct for its pseudo-outcome) with intercept-only node-1 mechanisms (wrong ratio). `SDR` at `P_mix` equals the truth at `h = 2` for every plan (≤ 6e-17). The non-sequential doubly robust estimator with the same nuisances, which regresses node 1 on `m_2` and not on `φ_2`, misses by a declared nonzero amount: −0.00156, −0.00182, −0.00136 (never, always, `treat_if_high`) on `T2_BINARY`; −0.00030, −0.00509, +0.00119 on `T2_CONTINUOUS` (`exact_witnesses.py`). | The control differs, so a fit that regressed node 1 on the plug-in fails. It records Díaz Lemma 4, which no sampled family can power (section 5.3). |
| E3 | B | same | `SDR`'s curve under E2 equals an independent law-side transform `φ_1(m̄, r) − ψ`, at every horizon. | Not the efficient influence function, so a wrong correction term moves it. N8' moves it by at least 0.13 and N9 by at least 0.33, at every cell including `h = 1` (`exact_witnesses.py`). |
| E4 | 0 | same | `RepeatedLaw.tilt_functional` equals forward composition. For `δ ≠ 1` it differs from the absorbing tilt functional by at least `ABSORBING_GAP` at `h = 2`. | Return-to-zero precondition. Law-side only; no mutation of cleverly code can fail it. |
| E5 | A | same | `IPSI` with saturated `m` and estimated `π`, `ω` on `T2_BINARY` and `T2_CONTINUOUS`: estimate = tilt functional; curve = complex-step Gateaux derivative of `tilt_functional`, for `δ ∈ {0.5, 2}`, the natural course, both horizons, and contrasts. | The mechanism term carries 1% to 3% of the curve variance on the X32a law (`mech_share`), so dropping it fails the derivative check. N9 leaves the estimate unchanged (single robustness in `ω`) and moves the curve by at least 0.5 at every cell (`exact_witnesses.py`). |
| E6 | A | same | `IPSI` with `W`-only `m` and estimated saturated mechanisms (exact in sample): estimate = truth. The `W`-only plug-in misses by a declared nonzero gap. With the treatment mechanism declared known, the mechanism term is absent, and the estimate is still the truth. Precondition (M2): with `ω := 1`, the `W`-only one-step misses the truth at `h = 2` by +0.0413 (`δ = 0.5`) and −0.0235 (`δ = 2`) on `T2_BINARY`, and by −0.0040 and +0.0080 on `T2_CONTINUOUS` (`exact_witnesses.py`). A test asserts each is nonzero. | Single robustness, and the dropout weights' share of it. The plug-in gap is the one-step necessity witness. |
| E7 | A | same | Not doubly robust: `IPSI` with saturated `m` and `W`-only `π`, `ω` reaches its law-side limit, which differs from the truth by a declared nonzero amount. Markov mechanisms do the same on the X32a law (`ipsi_limits.py`: +0.0025 at `δ = 0.5`, `h = 3`). | Records a claim that a sampled family cannot power (section 5.4). |
| E8 | A, B | same | The band of an `SDR` fit and of an `IPSI` fit is built from the stacked curves of every reported parameter. Its critical value equals an independent recomputation from the stacked curves with the same multiplier seed. The horizons' curves are correlated (nonzero off-diagonal). | Extends X32a's `test_the_band_is_built_from_the_stacked_curves`. Deterministic, so a small change in the critical value fails it. |
| W7s, W7i | B, A | `test_repeated_outcome_container.py` | A saturated MSM over `(plan, horizon)` (SDR) and over `(δ, horizon)` (IPSI) reproduces each per-horizon cell estimate and curve. A trend model is the weighted least-squares projection of the cells. | X32a M6 (MSM seeds at the last horizon) must fail it. |
| W11 | A, B | same | The bootstrap of an `SDR` and an `IPSI` repeated fit is a diagnostic. | |
| W12 | A, B | same | The truncation replay reproduces the `SDR` and `IPSI` fits. | |
| W16 | 0 | same (new) | On `T2_CONTINUOUS`, a level of `E[Y_2^d]` outside `[0, 1]` but inside `[-0.5, 2.0]` warns, and names the range `[0, 1]` (padded when derived). Built directly on `_warn_parameter_space` with constructed estimates and the exact panel. With declared `q_bounds`, the declared range is used. | F4. Fails under the pooled range. |
| WR | A, B | `test_repeated_outcome_refusals.py` | Parametrize the `result` fixture over the three kinds: every survival functional, `view="survival"`, `incidence_total`, and an odds ratio on a continuous repeated outcome refuse with the X32a messages. | |
| WC | 0, A | `test_repeated_outcome_study_route.py` (new) | `CausalStudy` on a repeated design. PR 0: `_sequential_methods` follows `REPEATED_OUTCOME_KINDS`, with the K2 reason. PR A: `IncrementalMean(horizons=[1, 3])` reports exactly those horizons and equals the direct `IPSI` fit. PR B: `RegimeMean(..., method="sdr")` equals the direct `SDR` fit. | F3, F5. |
| WN | 0 | `test_repeated_sizing.py` (new) | Each declared `n` rule (section 5.2), the C6 coverage rule included, fires at zero bias with a one-sided 95% Clopper-Pearson upper bound of at most 0.05. The test draws 2,000 seeded pilots under the study's influence-curve correlations, at the declared pilot size, and applies the rule. 0 fires bound the rate at 1.5e-3, and 2 fires at 3.1e-3 (`bounds.py`). Power cases, each required to fire with probability at least 0.95: every cell at a common bias of 0.15 (observed 0.991 to 1.000); one cell at 0.20 with the rest unbiased (review C2; observed 0.999 to 1.000); for C6, a common bias of 0.50 (observed 1.000). | H1 item 4 and review C2. Rev 1's rule fails the first case (0.986). Rev 2's pooled rule fails the one-cell case (0.151 `IPSI`, 0.329 `SDR`, `escalation_rule.py`). |
| WA | 0, A, B | same | The allocation: the failure shares sum to at most 0.05. Each declared size meets its share at its pinned pilot, and P2 and P5 pin 8,000 draws per arm. With every C6 pilot ratio pinned at 0.95 (8,000 draws, the other arms at 1), the calibration rule returns 50,000 and marks the cap, and the study module then runs at 50,000 and reads the gate. At 0.96 it returns 23,200 with the budget met (`calibration_cap_pinned.py`). Each discrimination check passes with probability at least `1 − 0.001/k` at its size (`k` = 74 for `SDR`, 55 for `IPSI`). | M4. Extends X32a's `test_every_control_is_powered`. |
| WP | B | `test_sdr_repeated_method_study.py` | The parity test of `repeated-outcome-sdr` skips while the registry holds the study as "comparator pending", and its skip reason names that state. The Python truth gates run in full. Under the section 10 fallback, PR B declares no parity test, and PR C adds it. | H2. PR C removes the pending state, and the parity test then runs. |

### 4.2 Mutation controls

Each control is applied by a monkeypatch, run in the fast tier, and must fail every listed
witness. The PR body records each run, as X19 and X32a did.

| id | PR | mutation | must fail |
| --- | --- | --- | --- |
| X32a M1 | A, B | the seed reads `max_{s ≤ h} Y_s` (absorbing reading) | E2 (SDR), E6 (IPSI), W1 |
| X32a M2 | A, B | every horizon is seeded at `Y_T` | W1 at `h < T`, E2, E6 |
| X32a M3 | A, B | `covariate_history` omits `Y_s` | W1, E1, E5 |
| X32a M5' | A, B | the node-`h` fit mask reads `uncensored_through(h − 1)` | W1, E1, E5 |
| X32a M6 | A, B | the MSM seeds every cell at the last horizon | W7s, W7i |
| X32a M7 | A, B | the band treats horizons as independent | E8 |
| X32a M8 | A, B | block `t` includes `Y_t` (leak into the node-`t` regression and mechanisms) | E1, E5 |
| X32a M9 | 0 | the scaler reads `Y_T` only | W14 (parametrized), W16 |
| N1 | 0 | `_run_sdr` and `_run_ipsi` key by `is_survival` | WK |
| N2 | 0 | the allowlist accepts every kind | WS |
| N3 | A | the `IPSI` mechanism term is dropped | E5 |
| N4 | B | the `SDR` correction is dropped (`φ_1 = v_1`) | E2, E3 |
| N5 | A | the `IPSI` weights run through `n_times` instead of the horizon | W1, E5 (the law censors after `h`) |
| N6 | 0 | the range warning uses the pooled scaler range | W16 |
| N7 | A | `CausalStudy` drops `IncrementalMean.horizons` | WC |
| N8' | B | the `SDR` correction is scaled by 0.9 in the transform at every node | E3 at every cell; E2 at `h = 2` (moves +0.0114, −0.0105, −0.00024 on `T2_BINARY`; −0.0022, +0.0029, −0.0007 on `T2_CONTINUOUS`; `exact_witnesses.py`) |
| N9 | A, B | the censoring factor `1/ω_s` (IPSI weights) and `1/c_s` (SDR ratio) is replaced by 1; the indicator `1{C_s = 1}` stays (X32a M5' owns it) | E1, E3 and E5 at every cell; E2 at `h = 2` (moves +0.0883, −0.0849, +0.0011 on `T2_BINARY`); E6 at `h = 2` (+0.0413, −0.0235) |
| N8 | C | the cleverly side of the SDR pairing reports its first-node plug-in, or a correction shortened by 10% | the parity-ratio gate on the committed rows (section 5.3) |

N8' carries to the merge what N8 checks at registration. Without the parity gate no sampled
merge gate sees a 10% error in the correction. On the X32a law it is 10% of the 1.82 EIF-SE
correction of the `never` cell of C2 `mechanism_correct` at `n = 2,000`, so 0.18 SE, below the
0.25 margin. The primary truth gate does not separate the full plug-in in the rule cells
(−0.15 and −0.24 EIF-SE at `n = 12,000`, `sdr_primary_necessity.py`). E2 and E3 are exact, so
they see any such error.

## 5. Study design

### 5.1 The law: reuse X32a's

Both studies sample `cleverly.datasets.make_longitudinal_repeated`, enumerated by
`tests/studies/ltmle_repeated_law.py` (`BINARY`, `CONTINUOUS`).

| requirement | X32a law | number |
| --- | --- | --- |
| non-absorbing outcome | yes | minimum return-to-zero probability 0.154. The absorbing gap is 22.8 to 36.1 EIF-SE at `n = 8,000` for every `δ` at `h ≥ 2` (`ipsi_law_check.log`), and 11.9 to 16.2 EIF-SE for the `SDR` plans (`sdr_n1_gaps.py`). |
| history beyond first order | `Y_t` reads `Y_{t−1}` and `Y_{t−2}`; `L_t` reads `L_{t−1}` | SDR N3 gaps −1.61, +0.97, −1.07, +1.86 EIF-SE at `n = 2,000` (never, always, rule, always vs never) |
| informative dropout given history | `C_1` reads `(W, A_1)`. `C_t` for `t ≥ 2` reads `(L_t, Y_{t−1}, A_t, Y_{t−2})` (`_REPEATED_C`, `src/cleverly/datasets/longitudinal.py:938`) and never `Y_t`. `P(C_1 = 1)` lies in 0.891 to 0.943 and `P(C_t = 1)` in 0.881 to 0.985 (`law_facts.py`). | With a consistent `m`, setting `ω := 1` moves the `IPSI` one-step limit by 0.00 EIF-SE: single robustness in `ω`. With `W`-only `m` it moves the limit by −0.48 (`δ = 0.5`), −0.23 (`δ = 1`) and +0.08 (`δ = 2`) EIF-SE at `n = 2,000`, `h = 3` (`rerun_limits_extra.out`, item 2). A 0.25 margin cannot power the `δ = 2` cell, so exact witnesses carry the claim (E5, E6, N9). The history-free gap (−1.79 at `δ = 0.5`, +0.88 at `δ = 2`, EIF-SE at `n = 8,000`, `h = 3`) measures `Y_s` as a confounder of treatment and dropout together, not dropout alone. |
| correct parametric mechanisms | main-terms logistic `π_t` and `ω_t` | the GLM mechanism learner of X32a is correctly specified (X32a `test_the_known_mechanisms_read_the_declared_history_design`). `history_design(3)` holds `A_1, A_2`, and the true treatment logit is linear in `(W, L_t, Y_{t−1}, A_{t−1}, Y_{t−2})`. So Kim condition 4 holds with any consistent `m` |
| non-degenerate tilt contrasts | yes | 5.26 to 6.67 EIF-SE at `n = 2,000` |
| positivity for deterministic plans | yes (X32a test) | needed by `SDR`, not by `IPSI` |
| exact truths and limits | the paths enumerate every node | `ipsi_law_check.py`: Theorem 3.1 functional = forward composition to 5.6e-17 |

A new law would add power only to two claims, and neither needs a sampled family. "IPSI is not
doubly robust" gives ≤ 0.21 EIF-SE at `n = 2,000`. "Second-order mechanisms matter" gives
0.32 to 0.39 EIF-SE at `n = 8,000`. The exact-law witness E7 records both.

The IPSI truths at `h = 1, 2, 3`:

| `δ` | `h = 1` | `h = 2` | `h = 3` | EIF SD (`h = 1, 2, 3`) |
| --- | --- | --- | --- | --- |
| 0.5 | 0.1756 | 0.2253 | 0.3085 | 0.432, 0.497, 0.574 |
| 1 (natural course) | 0.1594 | 0.1999 | 0.2712 | 0.381, 0.422, 0.476 |
| 2 | 0.1452 | 0.1735 | 0.2348 | 0.374, 0.420, 0.499 |

### 5.2 Rules that apply to both studies

**Margins.** The `Margins` defaults: standardized bias margin 0.25, coverage floor 0.90,
calibration SE ratio band [0.93, 1.07], calibration coverage band [0.92, 0.98], confidence
level 0.99.

**Allocation (M4, rev 2.1).** One study passes when every gated verdict passes. Some verdicts
share rows: a control's discrimination check and its limit check, the primary's coverage clause
and bias clause, and C4 and C1. So rev 2.1 allocates failure probability by the union bound,
which holds under any dependence. Rev 1 sized three instruments to 0.95 each, and on X32a's
pinned numbers the product of those is 0.869 (`allocation.py`). The shares are declared before
any pilot.

| instrument | verdicts | failure share | rule |
| --- | --- | --- | --- |
| discrimination | every control that must miss its truth, every paired displacement, the derived calibration controls, the C4 pointwise control | 0.001 in all. Each of `k` checks fails with probability at most `0.001/k`. `k` = 74 for `SDR` and 55 for `IPSI`. | WA checks each at its size. The smallest gap is 0.73 EIF-SE (`SDR` N2 `always_t3`, `n = 2,000`). Every check passes with probability 1 to double precision at the rev 2.1 planning sizes, with the `SDR` N1 gap at 11.9 EIF-SE (`allocation.py`). |
| primary | bias gate and coverage floor of every Python primary cell | `d = 0.049/3 = 0.016333`: the coverage clause `d/2` and the bias clause `d/2` (share 0.991833 each) | `primary_replicates` rev 2.1 and the `n` rule below |
| calibration | C1, C3, C6, `SDR` C5 (one-sided), C4 joint band | `d`, as the sum of the failure probabilities of the terms | `calibration_replicates` rev 2.1 and its cap below |
| property bias checks | every positive cell around its truth and every control around its own limit | `d`; each of `F` families `d/F` (share 0.997278 for `SDR`, `F` = 6; 0.994556 for `IPSI`, `F` = 3) | `property_bias_replicates` |
| study | all of the above | `0.001 + 3d = 0.05` | WA |

The split is equal because no pilot exists when it is declared. Inside one arm or group, X32a's
pooled reading stays: its docstring treats the product over cells that share a fit as a lower
bound. The union bound replaces only the products across parts. The planning sizes do not move
(`allocation.py`). The lmtp rows of PR C are outside the merge gate. They pair with the cleverly
rows to 1e-10, and the primary rule keeps `implementations=2`, so the same `R` sizes them.

**Sizes.** The rules of `tests/studies/repeated_sizing.py` (K8) apply to pilots on the stream
`stream_seed(STUDY, "pilot", ...)`. No published cell reads that stream.

- Primary (`primary_replicates` rev 2.1): the smallest multiple of 400 such that
  (a) a cell at standardized bias 0.15 passes the bias gate with probability ≥ 0.90;
  (b) each cell passes its coverage floor with probability ≥ 0.99 at coverage 0.93;
  (c) the product of the coverage-floor pass probabilities over every cell and implementation,
  each cell at the one-sided 80% lower bound of its pilot coverage, is ≥ 0.991833; and
  (d) the robust reading below gives a probability ≥ 0.991833 that every bias gate passes.
  Clauses (a) and (b) need no pilot, and together they set a floor of 2,400 (`rerun_sizing.out`:
  coverage floor 0.9964 at 2,400 against 0.9857 at 2,000).
- Calibration (`calibration_replicates` rev 2.1): the smallest multiple of 400 at which the sum
  over the terms of the predictive failure probability is ≤ `d`. Each arm is a term, read with
  X32a's pooled reading and `τ` at its 80% upper bound from every arm. The C4 joint band is one
  more term (exact interval inside [0.92, 0.98] at the band's pilot joint coverage). The coverage
  half reads the Wald coverage at the cell's pilot SE ratio `r` and pilot standardized bias `b`,
  `c(r, b) = Φ(1.96 r − b) − Φ(−1.96 r − b)`. The cap is declared below.
- Properties (`property_bias_replicates`): X32a's rule, with `τ` read from every family of the
  study together, at the family share `1 − d/F`.

**The robust reading (review C2, declared before any pilot).** Clause (d) and every `n` rule read the
pilot biases this way.

| item | declaration |
| --- | --- |
| pooled reading | X32a's: one group per scenario (primary) or per family (property). Pilot-noise covariance is the influence-curve correlation divided by the pilot size. `τ` is the 80% upper bound (`heterogeneity_bound`), read from the primary's two scenarios together, or from every property family of the study together. |
| outlier test | In each judged group, the candidate is the cell with the largest \|`b_i` − mean of the other cells\| in pilot-noise units. Its standardized residual uses the residual's pilot-noise variance plus `τ_{−i}²(1 + 1/(m − 1))`, with `τ_{−i}` re-read without the candidate. The candidate is an outlier when the residual exceeds `Φ^{-1}(1 − 0.01/(2m))` for a group of `m` cells (two-sided, Bonferroni, level 0.01 per group). |
| outlier reading | An outlier leaves the pooled reading and is read alone: its true bias is `N(b_i, σ_i²)`, with `σ_i²` its own pilot-noise variance and no pooling. |
| probability | 1 minus the pooled failure probability of the remaining cells (`τ` re-read without the outliers) minus each outlier's own failure probability (union bound). With no outlier it is X32a's pooled reading. |
| code | `rev21_rules.robust_probability`, ported to K8 |

The pooled reading assumes exchangeable cells. One outlying cell moves the group mean and `τ`
only a little, so rev 2's rule fired with P = 0.163 on one `IPSI` primary cell at 0.20, and the
gate then failed at 2,400 with P = 0.55 (confirmation review, `single_cell.py`). A per-cell
clause without the outlier test was tried and rejected. It reads the maximum of 30 noisy cells as
a bias. It fired with P = 0.81 at a common bias of 0.08 and 1.00 at 0.10 (`IPSI` primary,
`n_rule_unpooled_rejected.py`), where every cell passes at 2,400 with P > 0.9999.

**The `n` rule (H1 and review C2, declared before any pilot).** One rule serves every declared `n`
escalation of a bias check: the primaries, N1 and `IPSI` N2. C6 has its own rule (below).

| item | declaration |
| --- | --- |
| statistic | The robust reading's probability that every bias check of the group passes at `R_ref = 2,400` replicates, with the cell probability `bias_equivalent_probability(·, 2,400)`. The primary reads clause (d). A property family is the judged group, and every family of the study feeds `τ`. |
| fires | when the statistic is below the group's share: 0.991833 for a primary, `1 − d/F` for a property family |
| action | `n` doubles, and the pilot repeats on fresh pilot seeds. Two doublings at most. If the rule still fires, the cause is a defect or a wrong `n` argument: a diagnosis follows, and nothing is declared. |
| why `R_ref = 2,400` | It is the pilot-free floor of clauses (a) and (b). A bias check passes more often as `R` grows when the true bias is below 0.25, so a rule that holds at 2,400 holds at every larger `R`. |
| pilot size | 2,000 draws per scenario or family |
| fast test | WN (section 4.1) |

Firing probability, every cell exactly unbiased, two independent scenarios for a primary:

| rule | pilot | P(fire), 0 bias | source |
| --- | --- | --- | --- |
| rev 1: 80% bound of any \|bias\| > 0.10 | 400 | 0.986 | `rerun_escalation.out` |
| `IPSI` primary, rev 2.1 | 2,000 | 0 of 20,000 (bound 1.5e-4) | `n_rule.py`, `bounds.py` |
| `SDR` primary, rev 2.1 | 2,000 | 0 of 20,000 (bound 1.5e-4) | same |
| `IPSI` N1, rev 2.1 | 2,000 | 0.0006 (bound 9.7e-4) | same |
| `IPSI` N2, rev 2.1 | 2,000 | 0.0006 (bound 9.7e-4) | same |
| `SDR` N1, rev 2.1 | 2,000 | 0 of 20,000 (bound 1.5e-4) | same |
| primaries, rev 2 pooled rule | 400 | 0.2006 (`IPSI`), 0.1666 (`SDR`) | `escalation_rule.py` |
| property families at 400 draws, rev 2, `τ` joint | 400 | 0.16 to 0.63 | `escalation_property.py` |
| property families, rev 2, `τ` per family | 2,000 | 0.0022 to 0.1090 | `escalation_rule.py` |

The last three rows are options the plan rejects. A small family read alone gives a noisy `τ`
bound, and a 400-draw pilot gives noisy means, and both fire the rule on noise. So every property
family pilots 2,000 draws, and `τ` is read from the whole study, as X32a's property rule reads it.
The outlier test flags a cell in at most 0.0015 of the zero-bias and common-bias pilots
(`n_rule.py`).

Firing probability when every cell of the group shares a true bias, 2,000-draw pilots
(`n_rule.py`):

| common bias | `IPSI` primary | `SDR` primary | `IPSI` N1 | `IPSI` N2 | `SDR` N1 |
| --- | --- | --- | --- | --- | --- |
| 0.05 | 0.002 | 0.002 | 0.023 | 0.021 | 0.002 |
| 0.08 | 0.061 | 0.056 | 0.165 | 0.177 | 0.044 |
| 0.10 | 0.341 | 0.286 | 0.490 | 0.474 | 0.311 |
| 0.12 | 0.857 | 0.778 | 0.851 | 0.776 | 0.816 |
| 0.15 | 1.000 | 1.000 | 0.998 | 0.991 | 1.000 |

Firing probability when one cell carries the bias and the rest are unbiased, and the probability
that the rule stays quiet and the bias gate then fails at 2,400 (union bound over cells,
`n_rule.py`):

| one cell at | `IPSI` primary: fire, quiet and red | `SDR` primary: fire, quiet and red | `IPSI` N1 | `IPSI` N2 | `SDR` N1 |
| --- | --- | --- | --- | --- | --- |
| 0.10 | 0.134, 0.0000 | 0.136, 0.0000 | not run | not run | not run |
| 0.12 | 0.392, 0.0000 | 0.406, 0.0000 | not run | not run | not run |
| 0.13 | 0.571, 0.0002 | 0.575, 0.0002 | not run | not run | not run |
| 0.15 | 0.864, 0.0014 | 0.848, 0.0015 | 0.896, 0.0010 | 0.893, 0.0011 | 0.948, 0.0005 |
| 0.18 | 0.994, 0.0013 | 0.990, 0.0021 | not run | not run | not run |
| 0.20 | 1.000, 0.0000 | 0.999, 0.0006 | 1.000, 0.0000 | 1.000, 0.0000 | 1.000, 0.0000 |
| 0.25 | 1.000, 0.0000 | 1.000, 0.0000 | not run | not run | not run |
| two correlated cells at 0.20 | 0.9995, 0.0005 | 0.9985, 0.0015 | not run | not run | not run |

What the tables show (review C7):

- In every simulated pattern, the probability that the rule stays quiet and a bias gate then
  fails at 2,400 is at most 0.0021. That is below the bias clause's share of failure, 0.0082.
- The rule fires on biases that pass at 2,400. At a common bias of 0.10 it fires with P = 0.34
  (`IPSI` primary), 0.29 (`SDR` primary) and 0.49 (`IPSI` N1), although every cell then passes
  with P > 0.99999 (`n_rule.out`). One primary cell at 0.10 or 0.12 fires it with P = 0.13 to 0.41. The
  predictive reading prices the pilot's noise. That costs one doubling of `n` and no gate risk.
- One cell at 0.15 fires it with P = 0.85 to 0.95. That is the share at work: a cell at 0.15 fails
  the gate at 2,400 with P = 0.0101 by itself (`bias_pass` in `n_rule.out`), more than 0.0082.

**Calibration cap (review C1, declared before P2 and P5).** The calibration rule searches `R` up to
50,000. If no `R` meets the budget, the run uses `R = 50,000`, and the gate gives the verdict.
Reaching the cap is not a diagnosis. Only a red verdict leads to a diagnosis, by the red-cell
route below.

The gate accepts any SE ratio inside [0.93, 1.07]. The predictive rule cannot exclude the band's
edge when the true ratio sits a few hundredths from 1, so it reaches the cap even when the gate
would pass. At the cap, one cell at a true ratio of 0.96 fails its gate with P = 1.4e-13, and one
at 0.95 with P = 2.2e-5 (`calibration_cap.py`). Rev 2 said that a C6 ratio of 0.93 to 0.96 is a
calibration failure. That was wrong: the gate passes a ratio of 0.96, and the rule alone sent it
to diagnosis (confirmation review, `calibration_offset.py`).

The table reads the rev 2.1 rule with the cap, on the X32a law, at bias 0, for 400 seeded pilots
per row (`calibration_cap.py IPSI`, `calibration_cap.py SDR`). `IPSI` reads C1, C3 and C6 with Kim's
influence-curve correlations, and `SDR` reads C1, C3 and C6 with X32a's. The C4 term and `SDR`'s
one-sided C5 are left out, because they pass more easily than a two-sided arm. P(red) is the mean
over pilots of the union bound, over the gated cells, of the probability that a cell fails its
gate at the chosen `R`. The cost is the pilot plus the expected run, in CPU-h.

| true SE ratios | `IPSI` P(cap), P(red), cost: pilot 8,000 | pilot 4,000 | `SDR` P(cap), P(red), cost: pilot 8,000 | pilot 4,000 |
| --- | --- | --- | --- | --- |
| every ratio 1 | 0.000, 0.0006, 46.9 | 0.005, 0.0001, 44.0 | 0.000, 0.0009, 23.1 | 0.003, 0.0001, 20.2 |
| C6 at 0.95, others 1 | 0.940, 0.0047, 202.6 | 0.965, 0.0049, 189.6 | 0.877, 0.0038, 100.6 | 0.943, 0.0031, 95.0 |
| C6 at 0.96 | 0.410, 0.0043, 160.2 | 0.748, 0.0043, 172.8 | 0.333, 0.0048, 75.3 | 0.637, 0.0036, 82.4 |
| C6 at 0.97 | 0.060, 0.0044, 93.5 | 0.352, 0.0027, 123.8 | 0.048, 0.0055, 42.4 | 0.268, 0.0035, 56.1 |
| C6 at 0.98 | 0.000, 0.0035, 59.6 | 0.105, 0.0011, 75.5 | 0.003, 0.0049, 28.8 | 0.060, 0.0022, 31.8 |
| C6 at 1.03 | 0.083, 0.0072, 101.3 | 0.383, 0.0055, 127.7 | 0.040, 0.0057, 48.3 | 0.338, 0.0040, 62.8 |
| C6 at 1.05 | 0.920, 0.0092, 202.4 | 0.960, 0.0083, 189.4 | 0.910, 0.0053, 101.9 | 0.955, 0.0043, 95.5 |
| every ratio 0.96 | 0.630, 0.0004, 184.5 | 0.890, 0.0003, 187.6 | 0.525, 0.0002, 89.0 | 0.855, 0.0000, 93.3 |
| every ratio 1.04 | 0.770, 0.0001, 196.5 | 0.963, 0.0000, 190.3 | 0.765, 0.0002, 97.5 | 0.930, 0.0000, 94.9 |
| X32a's pilot ratios, half their spread around 1 | | | 0.000, 0.0015, 28.0 | 0.045, 0.0006, 31.4 |
| X32a's pilot ratios (0.974 to 1.028) | | | 0.600, 0.0000, 86.7 | 0.672, 0.0003, 82.6 |
| C6 at 0.94 or 1.06 | 1.000, 1.0000 (bound) | same | 1.000, 1.0000 (bound) | same |

Declared claim: for every simulated truth with every SE ratio in [0.95, 1.05], a correct
implementation goes red with P ≤ 0.0092, inside the calibration budget `d` = 0.016333. A ratio
within 0.02 of the band's edge is outside the claim. At `R = 50,000` the 99% interval of the SE
ratio has a half-width of 0.0081 times the ratio. So a cell at 0.94 fails with P = 0.215, and
five such cells give a union bound above 1. That is the gate's resolution at the cap, and no
`R` up to the cap changes it.

Pilot size. Both pilot sizes meet the claim. The 8,000-draw pilot reaches the cap less often in
every row. It costs less where the truth lies 0.02 to 0.04 from 1 (C6 at 0.96 to 0.98 and 1.03,
and half of X32a's spread). It costs at most 13.0 CPU-h more where both pilots mostly reach the
cap, and 2.9 more at ratio 1. Finite-sample Wald ratios lie off 1: X32a's pilot ratios span 0.974
to 1.028. The larger pilot reads such a truth well enough to size `R` below the cap, so P2 and P5
draw 8,000 per arm. If the rule reaches the cap, the calibration run costs 177.8 CPU-h for
`IPSI` and 89.4 for `SDR` (`budget.py`).

**The C6 `n` rule (review C3, declared before P5).** C6 has no bias gate. Its gates are the SE-ratio
band and the coverage band. Rev 2 keyed C6's rule to the 0.25 bias margin at 2,400 replicates, so
it fired on biases that no C6 gate fails: P = 0.481 at 0.12 and 1.000 at 0.15
(`c6_rule_pilot4000.py`). Rev 2.1 keys the rule to the coverage band. A standardized bias `b`
lowers the Wald coverage to `Φ(1.96 − b) − Φ(−1.96 − b)`. More replicates cure every bias at
which that coverage lies inside the band, and the calibration rule prices it. Only a larger `n`
cures a bias that fails the band at the cap.

| item | declaration |
| --- | --- |
| statistic | The robust reading's probability that every C6 cell passes the coverage half of the gate at `R = 50,000`, at SE ratio 1 and the cell's own bias. C6 is the judged group, and the bias pilots of C1, C3 and C6 feed `τ`. |
| fires | when the statistic is below `1 − d/4 = 0.995917` (`IPSI` has four calibration terms) |
| action | as the `n` rule |
| pilot | P5, 8,000 draws per arm |

On this law, the coverage half at the cap passes with P = 0.5 at a bias of 0.481, and with
P = 1.000 at 0.40 (`c6_coverage_rule.py`). Firing probability on 8,000-draw pilots:

| C6 bias | 0 (10,000 pilots) | common 0.12 | common 0.30 | common 0.40 | common 0.45 | common 0.50 to 0.60 | one cell at 0.45 | one cell at 0.50 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P(fire) | 0 | 0.000 | 0.000 | 0.002 | 0.975 | 1.000 | 0.808 | 1.000 |

The C6 rule reads biases only. An SE ratio inside the band is not a failure. The calibration rule
sizes `R` for it, up to the cap, and the gate reads it.

**Coverage route.** If clause (c) needs more than 50,000 replicates, `n` doubles, as in X32a's P1
route. A coverage shortfall of a fit falls with `n`, and replicates do not cure it.

**Controls.** Every gated control must clear the margin with its discrimination share and reach
its own exact limit within the margin. The limit check is a bias check of the property instrument.

**Calibration scope.** Calibration is gated two-sided only where every nuisance is consistent,
so that the influence curve is the efficient one (section 2.4). `SDR` C5 is gated one-sided
(section 5.6). The outcome learner is `CellMeansBackoff` (cell means on seen cells, a
quasi-binomial GLM on unseen ones). The mechanism learner is X32a's main-terms GLM.

**Red-cell route (H2), declared before any run.** Only Python rows block a merge: the Python
primary rows and the Python property rows. A red Python row gets a diagnosis. A finite-sample
shortfall gets the `n` that a pilot shows removes it, re-declared and re-run on fresh seeds. No
budget, margin, law, learner, fold count or seed moves after a verdict is seen. No red Python row
is deferred to a later roadmap item. A red lmtp row at registration (PR C) gets a diagnosis on the
evidence page and blocks nothing.

### 5.3 `longitudinal-repeated-sdr` (PR B, registration in PR C)

**Primary: Python rows gate the merge, and lmtp pairs on the same draws at registration.**

| item | declaration |
| --- | --- |
| scenarios | `repeated_folds_1`, `repeated_folds_5`. Independent draws (no seed owner), so clause (d) reads one group per scenario. |
| plans and estimands | never, always, and the X32a rule (treat at node 1, then treat after `Y_{t−1} = 1`); horizons 1 to 3. 13 distinct estimands: 8 means (the rule equals always at `t = 1`) and 5 contrasts (always vs never at 3 horizons, rule vs never at `t = 2, 3`). |
| ratios | from `KnownRepeatedMechanism` (X32a), written beside each replicate as `ratio__<plan>__<node>`. PR B uses them on the cleverly side, and PR C supplies the same columns to lmtp. Fold-free ratios make the training-fold recursion equal `lmtp::cf_sdr` (sdr.py docstring). |
| folds | cleverly's assignment, written beside each replicate and injected as `task$folds` in PR C |
| how lmtp runs (PR C) | One call of `lmtp_sdr_with_folds` per `(plan, horizon)`, on the frame truncated after node `h`: `trt = A_1..A_h`, `cens = C_1..C_h`, `outcome = Y_h`, `outcome_type = "binomial"`, `baseline = W`, time-varying blocks `[[], [Y_1, L_2], [Y_2, L_3]]` up to `h`, `k = Inf`, `.trim = 1`, shifted values from cleverly's plan. lmtp's `"survival"` outcome type is the absorbing reading, so it is not used. |
| pairing learner | cleverly: `CellMeansOn("outcomes", CellMeans())`, a new kind that keys on `Y_{<t}` (the design columns `Y_1..Y_{t−1}`), fitted on the plan's followers through `t`. lmtp (PR C): `SL.cellmeans.outcomes` keyed on `(Y_{<t}, A_{≤t})`, fitted on every row uncensored at `t`. At the prediction point `A_{≤t} = d_{≤t}(Y_{<t})`, the lmtp cell is the set of followers with that `Y_{<t}`, which is the cleverly cell. The key must hold `Y_{<t}`, because a rule follower is defined by `Y_{<t}` and `A_{≤t}` together. |
| why this learner | It omits `W` and `L`, so the outcome regression is wrong and the correction is nonzero in every replicate, at both fold counts. Saturated cell means would make the in-sample correction vanish, and the pairing would test nothing. With known ratios, `SDR` is consistent and its curve is exact to first order (`E[φ_1(m̄, r)] = ψ` for any `m̄`). So the truth and coverage gates are valid. The population limit is the truth in every plan for any key. |
| size `n` | Declared rule, computed from the law: the smallest multiple of 1,000 at which the expected number of unseen-cell fits over the run is ≤ 0.01. An unseen cell makes lmtp return `NA`. The smallest cell has mass 0.0016 (always and rule at `t = 3`, `Y_1 = Y_2 = 1`). At `R = 2,400` the expected count is 0.018 at `n = 11,000` and 0.005 at 12,000. At `R = 3,600` it is 0.0075 at 12,000, and at `R = 5,200` it is 0.0108, which would move `n` to 13,000 (`sdr_primary_necessity.py`). So `PRIMARY_N = 12,000`, recomputed by a fast test at the final `R`. The `n` rule may double it. The lmtp side then still meets the count. |
| replicates | `primary_replicates` rev 2 with `implementations=2` from pilot P1 (cleverly side, cloud, 2,000 draws per scenario). The lmtp rows of PR C fit the same `R`. The two implementations agree to 1e-10, so the square is conservative. |
| `n` rule | section 5.2, at the primary share. `n`: 12,000, then 24,000, then 48,000. |
| merge gates (PR B) | Truth: the bias gate and the coverage floor on the 26 cleverly cells. Fast tier: E2, E3, N8' (the correction), WP (the pending parity test). |
| registration gates (PR C) | G1r: on 20 replicates of each scenario, \|ψ_cleverly − ψ_lmtp\| ≤ 1e-10 and max \|IC difference\| ≤ 1e-10 in every cell. Truth gates for the lmtp rows. Parity ratio on the committed rows (fast tier): \|cleverly − lmtp\| ≤ 1% of the RMS of lmtp's correction (estimate minus the first-node plug-in that the adapter returns), in every cell. Mutation N8 must fail it. If G1r fails, PR C diagnoses the pairing and re-declares it on fresh seeds for both sides. The merged Python rows stand on their truth gates and do not change. |
| truth-gate necessity (L3) | The pairing learner's plug-in at `n = 12,000`, declared key `Y_{<t}`, misses the truth in 11 of 13 cells by more than 0.25 EIF-SE (`sdr_primary_necessity.py`): `never` −0.57, −1.24, −1.61 (`h = 1, 2, 3`); `always` +0.52, +1.00, +1.21; `always_vs_never` +0.76, +1.60, +2.02; `rule_vs_never` +0.87, +1.02 (`h = 2, 3`). The rule's means miss by −0.15 and −0.24, too small to count, and the pin test says so. A fit that skipped the correction would fail the bias gate in the 11 cells. A fast test pins all 13 values. Rev 1 cited the `(W, Y_{<t})` key, whose `h = 3` gaps are −0.45 and +0.29. |

**Property families** (cleverly only, Python, cloud). `n = 8,000` for calibration, as X32a
measured on this law.

**Amendment after pilot P2 (2026-10-15, declared before any run).** P2 at `n = 8,000` read
in-sample SE ratios of 0.920 (C1 `rule_t3`), 0.949 (C1 `rule_vs_never_t3`), 0.897 and 0.911
(C6). C3 and C5 read 0.98 to 1.00. The cause is a finite-sample shortfall of the in-sample
variance estimate under saturated full-history `CellMeansBackoff` outcome regressions: in-sample
residuals of a cell with `k` units lose variance by `(k − 1)/k`, and rare high-weight cells
dominate. The deficit decays as `1/n`. The C1 `rule_t3` SE·√n / EIF-SD reads 0.857, 0.907,
0.944, 0.966 and 0.984 at `n` = 2,000 to 32,000. It is not an estimator defect: `LTMLE` with the
same learners gives the same SE to 1e-6, and a GLM outcome reads 0.98 to 1.00 at every `n`.
X32a's `n = 8,000` came from GLM outcome regressions and does not carry over. Following the
declared route for a finite-sample shortfall (section 5.2), C1 (with C4) and C6 run at
`n = 32,000` (two doublings, `IN_SAMPLE_N` and `CONTINUOUS_N`); C3 and C5 stay at 8,000. P2
re-pilots those two arms at 32,000 on fresh seeds. Under a wrong mechanism the Wald SE is
inconsistent (`double_robustness` `outcome_correct` reads 0.76); those families gate bias only.
Diagnosis scripts: `reviews/x32/sdr-pilots/`. Every property family pilots 2,000 draws (P3). The calibration arms pilot 8,000 draws per arm (P2).

| family | cells | fitted | role |
| --- | --- | --- | --- |
| C1 `interval_calibration` | every label, `__in_sample` | one fold, `CellMeansBackoff` outcome, GLM mechanisms. The derived `shrunken_se_control` and `noise_control` arms read these rows. | gated |
| C3 `interval_calibration` | `*_t3__crossfit` | five folds, same learners | gated |
| C6 `interval_calibration` | `*_t3__continuous` | X32a `CONTINUOUS`, `q_bounds = (0, 1)`, `CellMeansBackoff` | gated |
| C5 `interval_calibration` | `*_t3__crossfit_boosted` | five folds, X32a's booster | gated one-sided (section 5.6): the SE ratio's 99% lower bound ≥ 0.93 and the coverage interval's lower end ≥ 0.92. The two-sided result is reported. |
| C4 `simultaneous_coverage` | `all_reported` | the C1 band over 15 reported parameters, and its pointwise joint control. The control's exact limit is the joint coverage of 15 pointwise intervals under the law's correlation. | gated |
| `small_sample_calibration` | C1 and C6 at `n = 2,000` | | reported |
| C2 `double_robustness` | five `*_t3` labels, `n = 2,000` | `mechanism_correct` (`W`-only outcome, GLM mechanisms), `outcome_correct` (`CellMeansBackoff`, `W`-only mechanisms), `both_wrong` control (`W`-only outcome, intercept mechanisms). The control limit is `sdr_limit`: −1.82, +1.03, −0.76, +2.07 and +0.82 EIF-SE at `n = 2,000` (never, always, rule, always vs never, rule vs never; `sdr_both_wrong.py`, `rerun_limits_extra.out` item 3). | gated |
| `correction_necessity` | five `*_t3` labels, `n = 2,000` | positive: the `mechanism_correct` fit. Control: the same sequential regression with no correction, written in the study module without cleverly. Plug-in limit −1.82, +1.03, −0.79, +2.07 and +0.80 EIF-SE (`pairing_gap.py`, `rerun_limits_extra.out` item 3; `W`-only key). | gated |
| C7 `rule_necessity` | `rule_t{2,3}`, `n = 2,000` | declared rule against the reversed rule (X32a `REVERSED_TRUTH`). Control gaps −3.58 (`t = 2`) and −2.35 (`t = 3`) EIF-SE (`allocation.py`). | gated |
| N1 `repeated_outcome_necessity` | `{plan}_t{2,3}`, `n = 8,000` | control: an end-of-study `SDR` fit of `max_{s ≤ h} Y_s`, earlier outcomes in the history, GLM mechanisms, `CellMeansBackoff`. GLM mechanisms are correct, so the limit is the absorbing g-formula whatever the outcome fit (Lemma 4). Gaps +11.9 to +16.2 EIF-SE (`sdr_n1_gaps.py`). X32a moved its N1 from 2,000 to 8,000 after the same control missed its limit at 2,000 (`ltmle_repeated_properties.py:131-145`). The `n` rule applies. | gated |
| N2 `outcome_history_necessity` | `{never, always, always_vs_never}_t3`, `n = 2,000` | control: every `Y_s` dropped from every history, cell means on `[W, L_2, …, L_t]` (correct for that history). Limit: X32a `HISTORY_FREE_LIMIT`. Gaps −1.42, +0.73, +1.56 EIF-SE (`allocation.py`). The rule reads `Y`, so its history-free reading is refused (X32a). | gated |
| N3 `full_history_necessity` | five `*_t3` labels, `n = 8,000` | intercept mechanisms. Positive: full-history `CellMeansBackoff`. Control: Markov `[W, Y_{t−1}, L_t]`. Control limit `sdr_limit` with Markov regressions: −1.61, +0.97, −1.07, +1.86 EIF-SE at `n = 2,000`, doubled at 8,000. `rule_vs_never`: +0.91 at 8,000, the smallest N3 gap (`rerun_limits_extra.out` item 3). | gated |

No mixed sequential-DR family: `SDR` and `LTMLE` differ by at most 0.34 EIF-SE at `n = 2,000` on
this law in such patterns (`sdr_limits.py`, `P_D2` and `P_D1`). The family would have nothing to
measure. The exact witness E2b records Lemma 4 at a mixed pattern, and W1 carries it to every
horizon exactly.

Planning sizes, X32a's pilots as proxies (`allocation.py`); the X32b pilots set the final counts:

| instrument | rev 1 | rev 2.1 (the same as rev 2) |
| --- | --- | --- |
| primary `R` | 2,400 | 2,400 when every cell's pilot coverage is ≥ 0.94; 3,600 at 0.935; 5,200 at 0.93 (26 cells, 2 implementations, 2,000-draw pilot) |
| calibration `R` | 8,000 | 7,200 (C5 one-sided, C4 added, union over terms). With C5 two-sided it would be 11,600. These read X32a's 2,000-draw ratios; P2 draws 8,000. |
| property sizes (X32a families) | 1,400, 1,600, 2,000, 2,800, 1,200, 1,200 | 1,800, 2,200, 3,200, 4,000, 1,600, 1,600 (double robustness, targeting, rule, repeated outcome, outcome history, full history) |

### 5.4 `longitudinal-repeated-ipsi` (PR A)

**Primary, truth-calibrated, no comparator** (Kim's code has no pinned release).

| item | declaration |
| --- | --- |
| scenarios | `repeated_folds_5` (Algorithm 1) and `repeated_folds_1`. Independent draws, so clause (d) reads one group per scenario. |
| plans and estimands | `Incremental(0.5)`, `Incremental(1.0)` (the natural course, reference), `Incremental(2.0)`; horizons 1 to 3. 15 estimands: 9 means and 6 contrasts against the natural course. |
| learners | outcome `CellMeansBackoff`; treatment and censoring: X32a's GLM, correctly specified |
| why `n = 8,000` and not X19's 24,000 | X19 S2 needed 24,000 because its `π` was saturated cell means. That gives a second-order bias of order (cells)/n, from the tilt's nonlinearity in `π̂`, and a large fallback-read mass. Here `π̂` and `ω̂` are parametric and correct, so the `(π̂ − π)^2` term is of order p/n with p ≈ 6. The `(π̂ − π)(m̂ − m)` term is the product of an `n^{-1/2}` error and a small one. On `BINARY` the saturated outcome fit reads its GLM backoff on 0.5% to 0.9% of node-3 rows at `n = 8,000` (`fallback_mass.py`). By single robustness, that backoff error enters only through the product term. The argument covers `BINARY`. On `CONTINUOUS` (C6) the mass is about three times larger (below). |
| `n` rule (H1) | section 5.2, at the primary share, read on pilot P4 (2,000 draws per scenario). `n`: 8,000, then 16,000, then 32,000. At zero bias it fired 0 times in 20,000 pilots (`n_rule.py`). Rev 1's rule fired with P = 0.986 and would have driven `n` to 32,000. |
| replicates | `primary_replicates` rev 2 with `implementations=1` from P4. Planning: 2,400 when every cell's pilot coverage is ≥ 0.94; 3,200 at 0.935; 4,800 at 0.93 (30 cells, `allocation.py`). |
| gates | bias and coverage floor on every cell |
| one-step necessity | Carried by the `single_robustness` family below. With a consistent `m`, the plug-in is consistent too, so the primary rows cannot show it. |

**Property families.** Every property family pilots 2,000 draws (P6). The calibration arms pilot 8,000 draws per arm (P5).

| family | cells | fitted | role |
| --- | --- | --- | --- |
| C1 `interval_calibration` | every label, `__in_sample`, `n = 8,000` | one fold, primary learners. Derived shrunken-SE and noise controls. | gated |
| C3 | `*_t3__crossfit` (5 labels: 3 means, 2 contrasts) | five folds | gated |
| C6 | `*_t3__continuous` | X32a `CONTINUOUS`, `q_bounds = (0, 1)`. On this law the node-3 key has 432 history-arm cells, and the fallback-read mass at `n = 8,000` is 2.1% (`δ = 0.5`) and 1.9% (`δ = 2`) in sample, against 0.5% to 0.9% on `BINARY` (`rerun_fallback_continuous.out`). P5 reports the realized mass. C6 carries the coverage-keyed `n` rule of section 5.2. | gated |
| C5 | `*_t3__crossfit_boosted` | booster outcome | reported (section 5.6) |
| C4 `simultaneous_coverage` | `all_reported` (15) | C1 band and the pointwise joint control | gated |
| `small_sample_calibration` | C1 and C6 at `n = 2,000` | | reported |
| `single_robustness` | `{0.5, 2}_t3` and their contrasts, `n = 2,000` | positive: `W`-only `m`, GLM mechanisms; limit = truth (exact 0, `ipsi_limits.py`). Control `one_step_necessity`: the tilt plug-in with the same `W`-only `m` and `π̂`, written without cleverly. Limits in EIF-SE at `n = 2,000`: means −2.23 (`δ = 0.5`) and +1.94 (`δ = 2`); contrasts against `δ = 1`: −4.40 and +4.29 (`rerun_limits_extra.out` item 1). | gated |
| N1 `repeated_outcome_necessity` | `δ ∈ {0.5, 1, 2}` at `h ∈ {2, 3}`, `n = 8,000` | control: an end-of-study `IPSI` fit of `max_{s ≤ h} Y_s`, earlier outcomes in the history. Outcome learner `CellMeansBackoff`; mechanisms X32a's GLM. The mechanisms are correct, so by single robustness the limit is the absorbing tilt functional, whatever `m` is. Gaps 22.8 to 36.1 EIF-SE (`ipsi_law_check.log`). The `n` rule applies. | gated |
| N2 `outcome_history_necessity` | `{0.5, 2}_t3`, `n = 8,000` | control: every `Y_s` dropped from every history. Cell means for `m`, `π` and `ω` on the coarse key (at most 96 cells at node 3, with the arm history), so every nuisance is the coarse projection and the limit is the coarse tilt functional exactly. Gaps −1.79 and +0.88 EIF-SE. The `n` rule replaces rev 1's 80%-bound escalation, which had the H1 defect. | gated |

No N3 family for `IPSI`. Markov outcome regressions leave the limit at the truth when `π` and
`ω` are correct (exact 0), so the family would measure nothing. Markov mechanisms move it by at
most 0.39 EIF-SE at `n = 8,000`. E7 records that limit exactly.

Planning sizes, X32a's pilots as proxies (`allocation.py`): calibration `R` 8,800 (C1, C3, C6
two-sided, C4 added), against rev 1's 8,000. Property sizes follow the X32a proxy of section 5.3.

### 5.5 Comparators

| estimator | comparator | decision |
| --- | --- | --- |
| `SDR` | `lmtp` 1.5.4 at `f04a2b47`, `cf_sdr` and `theta_dr(is_sdr = TRUE)` | Paired at registration (PR C), on the draws PR B commits. Until then the registry holds the study as "comparator pending", and the evidence page and the validation grid show the lmtp comparator as pending. lmtp has no non-absorbing repeated-outcome mode, so the pairing runs one call per horizon on the truncated prefix. This is the X32a reduction, applied by the study and not by lmtp. Pairing tests the recursion, the seed and the per-horizon composition. It does not test the reduction itself, which W1 proves exactly. |
| `IPSI` | none | Kim's research code (`kwangho-joshua-kim/Incremental-dropout` at `6dc23fb4`) has no package and no tag. `npcausal::ipsi` has no dropout, reads an end-of-study `y`, and pools its treatment fit over `(id, time)`. A dropout-free pairing at each horizon would re-test what S1 already pairs at 1e-10, because W1 reduces each horizon to that end-of-study fit bitwise. It would not test dropout. The dropout claim is carried by exact witnesses, not by a sampled family: E5 and E6 with mutation N9 (section 4). A sampled family could not power it on this law: `ω := 1` moves the `single_robustness` positive by +0.08 EIF-SE at `δ = 2` (section 5.1). So `npcausal` would add no measurement. This is the reason for omitting it, not study time. |

### 5.6 The booster arm (C5)

| estimator | role | reason |
| --- | --- | --- |
| `SDR` | gated one-sided: the SE ratio's 99% lower bound ≥ 0.93 and the exact coverage interval's lower end ≥ 0.92. The two-sided result is reported. | With correct parametric mechanisms and an outcome fit that converges to a wrong limit `m̄`, the influence function of `ψ̂` is `φ(m̄, r)` minus its projection on the mechanism scores. The Wald variance reads `Var φ(m̄, r)`, which is at least the true variance. So the interval is asymptotically conservative, and coverage is at least nominal. The one-sided gate tests exactly that claim. The bounds are the lower halves of the calibration band, which is stricter than the 0.90 coverage floor. The two-sided band would also test calibration, which theory does not claim here. |
| `IPSI` | reported | With a parametric `π̂` and an inconsistent `m̂`, the `(π̂ − π)(m̂ − m)` term is a product of `O_P(n^{-1/2})` and `O(1)`. It is first order. If `m̂` converges to a fixed limit, the estimator stays `√n`-consistent and asymptotically normal, but its influence function is not `φ`. Theorem 5.1 then does not license the Wald variance. `ψ(δ)` depends on `π`, so the projection argument does not apply, and the direction of the error is not known. No gate tests a claim the theory does not make. |

A depth-2, 50-round booster has no established consistency on the 192 history-arm cells at node 3.
So the docs make no calibration claim for a booster for either estimator. For `SDR` they state the
one-sided claim and its evidence.

X32a gated the same booster arm two-sided for `LTMLE` on this law (`ltmle_repeated_properties.py`,
C5 in the module table and the 28 gated calibration cells). Its pilot SE ratios were 1.0073 to
1.0279, slightly conservative, as the projection argument predicts. X32b applies the reading that
the theory licenses to its new arms. A conservative arm can fail the two-sided band's upper end
at a larger `R` with a correct implementation. On X32a's pilot ratios, the two-sided C5 arm at the
rev 2.1 shares would raise the calibration `R` from 7,200 to 11,600, with the C4 term included (`allocation.py`). X32b does not
change X32a's study. Section 11 records the point for X32a.

### 5.7 Pilots

| pilot | study | PR | what | size | sets |
| --- | --- | --- | --- | --- | --- |
| P1 | SDR | B | primary, cleverly side, cloud | 2,000 per scenario | the `n` rule; `PRIMARY_REPLICATES` |
| P2 | SDR | B | C1, C3, C5, C6, with C4 read from C1 | 8,000 per arm | `CALIBRATION_REPLICATES`, or the cap |
| P3 | SDR | B | every property family | 2,000 per family | each family's size; the N1 `n` rule |
| P4 | IPSI | A | primary, both scenarios | 2,000 per scenario | the `n` rule; `PRIMARY_REPLICATES` |
| P5 | IPSI | A | C1, C3, C6, with C4 read from C1; the C6 fallback mass | 8,000 per arm | `CALIBRATION_REPLICATES`, or the cap; the C6 `n` rule |
| P6 | IPSI | A | every property family | 2,000 per family | each family's size; the N1 and N2 `n` rules |
| P0 | SDR | C | lmtp timing on the owner's machine | 5 replicates at `n = 12,000` | the parallel plan of the R phase |

Each pilot records, per cell, the covered count, the SE ratio and the standardized bias. The fast
tier pins each pilot number and recomputes each size and each `n` rule verdict from it
(`test_*_budget_is_the_declared_rule_applied_to_the_pilot`, as X32a, and WN, WA).

### 5.8 Compute budget

Single-thread fit times, one fit of every cell, measured on the cloud container
(`timing_rev2.py`): `SDR` 0.16 s at `n = 2,000` (one fold), 0.57 s at 8,000 (one fold), 1.70 s at
8,000 (five folds), 3.60 s (booster), 0.72 s and 2.28 s at 12,000 (one and five folds). `IPSI`
0.46 s, 1.87 s, 9.06 s and 6.05 s, and 4.82 s and 20.33 s at 16,000. Sizes are the planning sizes
of sections 5.3 and 5.4. The rules set the final counts (`budget.py`).

| phase | where | CPU-h |
| --- | --- | --- |
| SDR pilots P1, P2, P3 | cloud | 1.7 + 14.3 + 2.3 |
| SDR primary, cleverly side (`R` = 2,400, `n` = 12,000) | cloud | 2.0 |
| SDR C1, C3, C5, C6 (`R` = 7,200) and small-sample arms | cloud | 12.9 + 0.2 |
| SDR property families | cloud | 3.2 |
| SDR total, Python | cloud | 36.5 |
| IPSI pilots P4, P5, P6 | cloud | 6.1 + 28.4 + 5.5 |
| IPSI primary (`R` = 2,400, `n` = 8,000) | cloud | 7.3 |
| IPSI C1, C3, C6 (`R` = 8,800) | cloud | 31.3 |
| IPSI C5 and small-sample arms (reported, 2,000 each) | cloud | 3.9 |
| IPSI property families | cloud | 8.2 |
| IPSI total, Python | cloud | 90.6 |
| PR C: P0, G1r and the lmtp phase (`R` = 2,400 × 18 calls at 1 to 3 s) | owner's machine | 12 to 36 |

Rev 1 planned about 69 CPU-h of Python for both studies. Rev 2.1 plans 127.1. The 2,000-draw pilots,
the 8,000-draw calibration pilots, the larger property sizes and N1 at 8,000 add the difference.
If the calibration rule reaches its cap, the calibration run costs 177.8 CPU-h (`IPSI`) or 89.4
(`SDR`) in place of 31.3 or 12.9.
If the `IPSI` primary `n` rule fires once, P4 and the primary at `n = 16,000` cost 30.7 CPU-h in
place of 13.4 at `n = 8,000`. If the `SDR` rule fires once, they cost 7.3 CPU-h in place of 3.7. The R phase is
off the merge path. The optional `CellMeans.predict` vectorization (F9) lands first, if at all, and
only as a result-neutral commit with a bitwise check.

## 6. Refusals

| case | behaviour | where |
| --- | --- | --- |
| an estimator kind outside `REPEATED_OUTCOME_KINDS` on a repeated outcome | `CapabilityError` before any learner, naming the missing per-horizon reduction and the kinds that fit one (K2) | `refuse_repeated_outcome`; WS |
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

| PR | file | change |
| --- | --- | --- |
| 0 | `docs/technical-reference/scope-and-refusals.md` | Line 63: replace the roadmap-row reference with the allowlist row and the K2 message. |
| A, B | `docs/technical-reference/longitudinal-tmle.md` | Line 254: the estimator of the PR fits a repeated outcome; each horizon is the truncated end-of-study fit. PR A, around line 1149: replace the hand-truncation paragraph with the `IPSI` curve, the Theorem 3.1/4.1/5.1 mapping table, single robustness, dropout, and the band table of section 2.4. PR B: add an `SDR` paragraph with Lemma 4 and Theorem 4 per horizon, and the one-sided C5 claim. In the repeated-outcomes section, add the estimator table and the per-horizon range warning. |
| A, B | `docs/technical-reference/natural-extension-verdicts.md` | Row (z) (line 57): `IPSI` ships in PR A with published support (Kim Theorems 3.1, 4.1 and 5.1). `SDR` ships in PR B and applies Díaz et al. per prefix. No new extension. |
| A, B | `docs/technical-reference/evidence.md` | Line 376: add the E1 to E8 instruments (E2b in PR B) and the study of the PR. |
| A | `docs/references.md` (~1700) | Kim entry: `IPSI`'s repeated-outcome curve rests on Theorems 3.1, 4.1 and 5.1. Keep the arXiv locators and the code-provenance note. |
| A | `docs/technical-reference/method-evidence/repeated-outcome-ipsi.md` (new) | Evidence page: law, families, controls and limits, sizes, pilots and `n` rule verdicts, verdicts, red-cell notes, the C6 fallback mass, and the C5 reason. Rows in `index.md` and `validation-grid.md`. |
| B | `docs/technical-reference/method-evidence/repeated-outcome-sdr.md` (new) | The same content for `SDR`, labelled "Python property evidence, comparator run pending" at the top and in its `index.md` and `validation-grid.md` rows. The page states what the merge gates measure (truth gates, E2, E3, N8') and what PR C will add (G1r, the lmtp truth gates, the parity ratio). |
| C | the same `SDR` page and grid row | Remove the pending label. Add the lmtp rows, G1r, the parity-ratio verdicts and any red-row diagnosis. |
| A, B | `docs/roadmap.md` | Remove X32b and table row 1.13 when the second of PR A and PR B merges. The first to merge keeps the other estimator's part in the X32b section. F3 (line ~1099): "The mean of a repeated outcome at each horizon ships for `LTMLE`, `SDR` and `IPSI`." The registry's "comparator pending" state tracks the lmtp run, so PR C needs no roadmap row. |
| A, B | docstrings | K4, K5 (A), K7 |

## 8. Order of work

| step | where | PR | content | exit |
| --- | --- | --- | --- | --- |
| 0 | | | X32a merged, or PR 0 rebased onto its branch | |
| 1 | cloud | | Pre-queue design review (done: `reviews/x32/x32b-design-review.md`) and this revision. A confirmation review found every rev 2 finding closed and seven new defects; rev 2.1 fixes them. A reviewer confirms rev 2.1. | every finding closed |
| 2 | cloud | 0 | K8 (X32a's tests stay green and its pilot-derived sizes reproduce exactly) with the rev 2.1 rules; K9, K10 and their pin tests, including the L2 and L3 values; WN, WA | fast suite green |
| 3 | cloud | 0 | K1, K2 (`{"tmle"}`), K3, K6; witnesses WS, WK, W16, E4, WC (allowlist); mutations N1, N2, N6, X32a M9; docs row | PR 0 ready: fast suite, `nox -s docs` |
| 4a | cloud | A | K2 adds `"ipsi"`; K4, K5, K7 for `IPSI`; witnesses W1, W8, W13, E5 to E8, W7i, W11, W12, WR, WC for `IPSI`; mutations X32a M1 to M8, N3, N5, N7, N9 (IPSI half) | every mutation fails its witnesses |
| 4b | cloud | B | In parallel with 4a. K2 adds `"sdr"`; K4, K7 for `SDR`; witnesses W1, W8, W13, E1 to E3, E2b, E8, W7s, W11, W12, WR, WC, WP for `SDR`; mutations X32a M1 to M8, N4, N8', N9 (SDR half) | every mutation fails its witnesses |
| 5a | cloud | A | IPSI study modules; smoke run; pilots P4, P5, P6; `n` rules and size rules applied; sizes, pilot numbers and rule verdicts written into the module docstrings ("declared before any run") | |
| 5b | cloud | B | SDR study modules (Python phase, pairing columns written); smoke run; pilots P1, P2, P3; rules applied; declared | |
| 6 | cloud | A, B | Second design review of each declared study | |
| 7a | cloud | A | IPSI full run, verdicts, evidence page, docs, prose ledger, `nox -s docs`, fast suite | PR A ready |
| 7b | cloud | B | SDR Python phase through `regenerate.py --defer-reference`, or through the section 10 fallback; verdicts; evidence page labelled "Python property evidence, comparator run pending"; docs, prose ledger, `nox -s docs`, fast suite | PR B ready |
| 8 | owner | C | When the owner's machine is free: P0, G1r on 20 replicates per scenario, then the lmtp phase on the draws PR B committed | |
| 9 | cloud | C | Registration: K12, the lmtp rows, the parity-ratio gate, N8, the pending state cleared, evidence page and grid updated. A red lmtp row gets a diagnosis and blocks nothing. | PR C ready |

PR A and PR B both edit the `REPEATED_OUTCOME_KINDS` line. The second to merge resolves a one-line
conflict.

## 9. Sizing of the change

Rev 1 sized PR A at about 3,700 lines plus artifacts and PR B at about 2,700 plus 150 lines of R.
Rev 2 moves rows between PRs and adds the rev 2 rules and witnesses. Rev 2.1 changes the rules, not the PR split.

| part | PR 0 | PR A (`IPSI`) | PR B (`SDR`) | PR C (registration) |
| --- | --- | --- | --- | --- |
| `src/` | K1, K2 (`{"tmle"}`), K3, K6 | K2 line, K4, K5, K7 | K2 line, K4, K7 | none |
| witnesses and mutations | WS, WK, W16, E4, WC (allowlist), WN, WA, N1, N2, N6, M9 | the IPSI rows of section 4 | the SDR rows of section 4, with E2b, N8', N9, WP | N8, the parity test |
| law and sizing support | K8 with the rev 2.1 rules, K9, K10, pin tests | | | |
| study modules and method tests | | K11 (IPSI) | K11 (SDR, Python phase) | the lmtp phase reader, K12 (R) |
| artifacts | none | CSVs and a manifest | CSVs and a manifest, with the pairing columns | the lmtp CSVs; manifest update |
| docs | scope-and-refusals row | IPSI rows of section 7 | SDR rows of section 7 | the SDR page and grid row |

## 10. Why four PRs

The rev 1 reason for two PRs is gone: `SDR`'s merge no longer waits for the R phase. Rev 2
considered one PR and rejected it.

| option | effect |
| --- | --- |
| one PR | Couples the two merges. A red row in one study (diagnosis, re-declaration, a full re-run on fresh seeds) holds the other method. The `SDR` Python study costs 36.5 CPU-h and the `IPSI` study 90.6 (`budget.py`), so `SDR` would wait for `IPSI` with no gain in what either study measures. The review covers both studies and the shared code at once. |
| rev 1's two PRs, `SDR` on top of `IPSI` | `SDR` still waits for `IPSI`'s merge, because PR B sits on PR A's shared code. |
| PR 0, then PR A and PR B in parallel, then PR C (chosen) | Each method merges as soon as its own Python studies pass, which is the merge rule. PR 0 holds the shared code, with fast-tier witnesses only. It changes no fitted value: the allowlist is `{"tmle"}`, K1 changes keys only where a refusal now stops the fit, K3 and K6 keep the current behaviour for every shipped kind, and only the refusal text changes. PR C registers the lmtp rows whenever they arrive. |

**PR B fallback (review C6).** PR B does not wait for `--defer-reference`.
If that flag and the registry's pending state are not on `main` when PR B's Python studies pass,
PR B uses the driver's existing no-reference shape. `tests/canonical/regenerate.py` already runs a
study with `reference=None` (its docstring, and `cvtmle_fold/regenerate.py`).

| item | under the fallback |
| --- | --- |
| `regenerate.py` of `sdr_repeated` | calls `main(...)` without `reference=`. The Python phase is unchanged: it draws, fits, and writes the pairing columns (`ratio__<plan>__<node>`, folds) into the replicate rows. The driver writes the empty equivalence artefact, as for `cvtmle_fold`. |
| merge gates | unchanged: the truth gates on the 26 cleverly cells, E2, E3 and N8'. |
| WP | not declared in PR B. PR C adds the parity test with the lmtp rows. |
| label | the evidence page and the grid row say "Python property evidence, comparator run pending" as text. |
| PR C | adds `REFERENCE` to `regenerate.py` and runs both phases on the same seeds. A fast test requires PR C's cleverly rows to equal PR B's committed rows to 1e-10, so the merged verdicts and the paired rows describe the same draws. If they differ, PR C diagnoses the difference before it pairs anything. The Python re-run costs 2.0 CPU-h (`budget.py`). |
| when the shared mechanism lands | PR C, or the shared mechanism's own PR, moves the study onto it. No compatibility code is kept (CLAUDE.md). |

K1 sits in PR 0 because it is a defect in shared dispatch. WK reaches it with a test-local
allowlist. `SDR` and `IPSI` stay refused through the allowlist until their own PRs, and K6 keeps
`CausalStudy` consistent with the refusal in the meantime.

## 11. Open decisions, open checks and dependencies

Open decisions: none.

| item | kind | status |
| --- | --- | --- |
| `--defer-reference` and the "comparator pending" registry state | dependency with a declared fallback | Another thread builds the shared mechanism: `regenerate.py --defer-reference` runs the Python phase only, and the registry holds the pending state. If it is not on `main` when PR B's Python studies pass, PR B merges under the fallback of section 10 and does not wait. |
| published Kim, Kennedy and Naimi (2021), *J Causal Inference* 9(1):302–344 | open check | Not read. The degruyter page returned client errors and doi.org a proxy 429, on two attempts (2026-10-14), and the design review's fetch failed too. arXiv v3 (posted 2021-11-25, text dated 2020-11-18) carries the journal DOI but no journal reference. Every locator in this plan and in the docs is arXiv v3. A reader with access confirms that Theorems 3.1, 4.1 and 5.1, condition 4, and Algorithm 1 keep their numbers and statements, and whether the publisher fixed the errors of section 2.3. |
| Kim appendix Lemmas F.2, F.7 and F.8 | open check | Not read (section 2.2). The not-DR claim rests on E7. |
| lmtp 1.5.4 internals (`cf_sdr` fit rows, NA masking) | open check | No R in the container. The pairing design rests on the adapter comment at `tests/canonical/lmtp_sdr_adapter.R:143-148` and on `pairing_n.py`. G1r checks it at registration. If G1r fails, PR C re-declares the pairing, and the merged Python evidence stands. |
| X32a C5 | note for X32a | X32a gates its booster arm two-sided. The projection argument licenses a one-sided claim only (section 5.6). X32b does not change X32a's study. |
| X32a calibration pilot | note for X32a | On a 2,000-draw pilot, X32a's calibration rule at its 0.95 share reaches the 50,000 cap with P = 0.115 when every SE ratio is exactly 1 (`calibration_h0.py`, `IPSI` arms as the proxy). X32a's realized pilot gave 8,000, so its study stands. A future study that reuses the rule declares the cap of section 5.2. |

## 12. Scripts behind the numbers

Rev 1 scripts (`reviews/x32/x32b-scripts/`):

| script | result |
| --- | --- |
| `probe_reduction.py` | refusal lifted plus K1: bitwise reduction for `SDR` (never, always) and `IPSI` (`δ = 0.5, 2`) at 1 and 5 folds |
| `ipsi_law_check.py`, `ipsi_law_check.log` | IPSI truths, EIF SDs, mean check, mechanism-term share, absorbing and history-free gaps, contrast sizes, cross-horizon correlations, Gateaux check (3.1e-8) |
| `ipsi_empirical_check.py` | cleverly `IPSI` equals the empirical Kim functional (6e-17) and its curve equals the EIF (3e-14) at `n = 40,000` |
| `sdr_empirical_check.py` | cleverly `SDR` equals the empirical functional (6e-17) |
| `ipsi_limits.py` | single robustness, not-DR, intercept, Markov and plug-in limits for `IPSI` |
| `sdr_limits.py`, `sdr_both_wrong.py` | `SDR` and `LTMLE` limits under every pattern, and the `both_wrong` limit |
| `pairing_gap.py`, `pairing_cells.py`, `pairing_n.py` | plug-in gaps by learner key; pairing cell masses; the declared `n` rule |
| `fallback_mass.py` | fallback-read mass of saturated cell means under a tilt (`BINARY`) |
| `timing.py` | rev 1 single-thread fit times |

Rev 2 and rev 2.1 probes (`reviews/x32/x32b-rev2-scripts/`, flat). Run each as `python <probe>.py`
from any directory, with the cleverly checkout at `bc22d20c` on `PYTHONPATH`. Each `.py` writes the
`.out` of the same name unless the table names another file. The directory also holds copies of
the rev 1 modules that the probes import: `ipsi_law_check.py`, `ipsi_limits.py`, `sdr_limits.py`,
and the design review's `escalation.py`, `familywise.py`, `sizing.py`, `limits_extra.py` and
`fallback_continuous.py`. Each copy imports its siblings by name, with no path edits.

| script | result |
| --- | --- |
| `rev2_rules.py` | shared code: the allocation constants, the vectorized bias check, the label correlations (Kim influence curves for `IPSI`, X32a's for `SDR`), and the `n` rule simulator |
| `rev21_rules.py` | shared code of rev 2.1: the union-bound allocation, the robust reading with its outlier test, the C6 coverage half, and the calibration rule with its cap |
| `allocation.py` | M4 and review C4: rev 2 and rev 2.1 shares; primary `R` under rev 1 and rev 2.1 shares; calibration `R` with the union over terms, C5 one-sided and C4, and C5 two-sided (11,600); property sizes; discrimination checks at the rev 2.1 planning sizes with the `SDR` N1 gap of 11.9; C7 and `SDR` N2 gaps |
| `n_rule.py` | review C2: the rev 2.1 `n` rule at zero bias, under a common bias and under a bias in one or two cells, with P(quiet and red) |
| `n_rule_unpooled_rejected.py` | review C2: the per-cell clause without an outlier test, rejected (stopped after the `IPSI` primary rows) |
| `c6_coverage_rule.py` | review C3: the coverage-keyed C6 rule on 4,000 and 8,000-draw pilots |
| `calibration_cap.py` → `calibration_cap_ipsi.out`, `calibration_cap_sdr.out` | review C1: the calibration rule with its cap, across true SE ratios, at pilots of 4,000 and 8,000 |
| `calibration_cap_pinned.py` | review C1, WA: the rule on pinned C6 pilot ratios of 0.94 to 0.97 |
| `escalation_rule.py` | H1, rev 2: firing probability of the pooled primary `n` rule at zero bias and under bias, 400 and 2,000-draw pilots; the per-family `τ` reading that the plan rejects |
| `escalation_property.py` | M3, rev 2: the pooled `n` rule for N1 and `IPSI` N2 with `τ` read jointly, at 400, mixed and 2,000-draw pilots, and its power |
| `c6_rule.py` | L6, rev 2: the C6 `n` rule (rule B, adopted in rev 2 and replaced in rev 2.1) and a calibration-cap rule (rule C, rejected: P = 0.2764 at zero bias), on 2,000-draw pilots, under bias and under an SE-ratio shortfall. `c6_rule_v1_rejected.py` is a first version that read rule C at 8,000 (P = 0.8284). |
| `calibration_h0.py` | `IPSI` calibration rule under exact calibration on 2,000-draw pilots: P(`R` > 50,000) = 0.115 at 0.95 and 0.243 at 0.98338 |
| `calibration_pilot.py` | rev 2: the same for `IPSI` and `SDR` at pilots of 2,000 to 8,000 draws per arm, at ratio 1 only. Rev 2 set P2 and P5 at 4,000 from it; rev 2.1 reads `calibration_cap.py` instead. |
| `c6_rule_pilot4000.py` | rev 2's C6 rule on a 4,000-draw pilot, at zero bias and under bias; rev 2.1 replaces it (review C3) |
| `exact_witnesses.py` | E1, E2, E2b, E3, E5, E6 on `T2_BINARY` and `T2_CONTINUOUS`, and what N8' and N9 move |
| `sdr_primary_necessity.py` | L3: the primary plug-in gap with the declared key, all 13 cells; `PRIMARY_N` at `R` = 2,400 to 5,200 |
| `sdr_n1_gaps.py` | M3: `SDR` N1 control gaps at 2,000 and 8,000 |
| `law_facts.py` | L5, M2: censoring probabilities of the X32a law |
| `bounds.py` | one-sided 95% Clopper-Pearson bounds of the simulated firing rates |
| `timing_rev2.py` | single-thread fit times, with `n = 12,000` (`SDR`) and `n = 16,000` (`IPSI`) |
| `budget.py` | section 5.8, rev 2.1 (8,000-draw calibration pilots, the cap contingency, the fallback re-run) |
| `escalation.py` → `rerun_escalation.out` | rev 1's rule: P(fire) 0.883 (one scenario) and 0.986 (two) at zero bias |
| `familywise.py` → `rerun_familywise.out` | rev 1's study-wide pass probability 0.869 |
| `sizing.py` → `rerun_sizing.out` | primary `R` by pilot size; per-cell probabilities at 2,000 to 3,200 |
| `limits_extra.py` → `rerun_limits_extra.out` | the L2 limits, the `ω := 1` limits, the primary plug-in gaps by key |
| `fallback_continuous.py` → `rerun_fallback_continuous.out` | fallback-read mass on X32a `CONTINUOUS` |
