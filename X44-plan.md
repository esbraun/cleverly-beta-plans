# X44 plan: structural dynamic treatment effects (rev 2, 2026-10-15)

## Rev 2: plan review remediated (2026-10-15)

`X44-plan-review.md` (Opus): 0 blockers, 8 majors, 12 minors. All are adopted. Two codes and one
formula are adopted with a stated correction (MAJOR-3, MAJOR-4, MAJOR-5). The reviewer's probes are
in `reviews/x44/` (`review-econml-jacobian.py`, `review-m2-mutation.py`,
`review-past-treatment-blip.py`). Rev 1.1 is kept as `_x44_plan_rev1.md`. Section 7 (the verified
source read) is unchanged; no locator in this plan goes beyond it.

Thread decisions applied (2026-10-15): MAJOR-1 as the reviewer recommends; MAJOR-7 as the reviewer
recommends; status `influence_curve` with a structural label (MAJOR-4); section 6 kept with the
MINOR-12 fixes, because the ship decision is still Eric's; the name from MINOR-11.

| finding | remediation | section |
| --- | --- | --- |
| MAJOR-1 blip features | adopted (thread decision). `phi_t` is a declared finite map of baseline columns and earlier treatments. The product nuisances `m_{j,t} = E[phi_j ⊗ c(A_j) \| H_t]` replace `e_{j,t}`. A feature that reads a time-varying covariate ships the blips and `E[Y(0)]` only; static levels and contrasts refuse with `IMPLEMENTATION_GAP` and a new roadmap id. Law V with `phi_2 = (1, A1)` becomes a positive law (P). The expected-red negative control is the new law L (node-2 blip reads the undeclared `S_2`). Law V with baseline-only `phi` stays as a second negative control. Mutation M7 checks the product nuisances | 2, 3, 5.1, 5.2, 5.5, 5.7, 5.8, 7.1 |
| MAJOR-2 (a) dynamic-regimen wording | the section 2 rows say "identified from the blips plus the law of the history under the policy (supplement Lemma 6); this estimator does not estimate that law". MTP and IPSI rows use the same wording | 2 |
| MAJOR-2 (b) derivation | written in full: blip definition, telescoping, the g-formula step, the baseline-and-past-treatment reduction, and the blip-down identity by backward induction. It goes into the technical reference too. The conditions say that linearity in the coding is an assumption for continuous nodes only | 2.1, 2.2, 5.9 |
| MAJOR-3 reason codes | adopted as the review's table, with one change: the model check on a continuous node refuses with `INVALID_DECLARATION`, not `API_REDIRECTION`, because no call answers it (see MAJOR-5 row). `NO_ALTERNATIVE` is used only as the alternative text | 5.1 |
| MAJOR-4 influence curve and status | written in full (score, Jacobian blocks with orientation, level and contrast curves, weights, clusters). Correction: with past-treatment features `phi_bar_t` depends on the regimen's past, so the contrast curve is the difference of two level curves; it equals the review's form when `phi` reads baseline only. Status table added. `n_folds=1` with a data-adaptive learner takes `adaptive_baseline_plugin`. Not RM42b's `experimental` status | 5.2, 5.3 |
| MAJOR-5 model check | scope (discrete static regimens; `LTMLE` at `influence_curve`), shared `Folds`, weights and clusters, joint Wald with a declared rank floor, size cells (S, H) and a power cell (L) sized in the design test; W4 asserts the population difference on law L. Continuous nodes: refused with `INVALID_DECLARATION` (a continuous static dose has no nonparametric counterpart; `API_REDIRECTION` would need a working call, and none exists) | 5.4, 5.7, 5.8 |
| MAJOR-6 EconML Jacobian transpose | W2 asserts point parity on every node type and SE parity only where every node is scalar. On law K it asserts the correct sandwich and the documented transposed-block difference. Contrast SE parity only with `phi = 1`. Identical folds through the `cv` iterable, `X_0` repeated on every row, zero-padded `W` removed by `VarianceThreshold`, tight solvers. Mutation M4 added. Orientation rechecked on the pinned wheel before any document cites it. Upstream report: Eric's call | 1, 5.6, 5.7 |
| MAJOR-7 EconML dependency | adopted (thread decision). No `pyproject.toml` extra; the library and CI never install EconML. `tests/canonical/econml_dynamic_dml/` holds a `Dockerfile`, a hash-pinned `requirements.txt` and the fixture generator. W2 reads a committed fixture. The comparator study phase is a local container phase, `pending_reference` until it runs, and it does not block the merge. Docs label: "Python property evidence, with comparator runs pending" | 5.6, 5.7, 5.8 |
| MAJOR-8 study cells | cells added: adaptive learners on nonlinear law N, three-level law K, past-treatment law P, law L (negative control, and declared-feature calibration of the blips and `E[Y(0)]`), weighted and clustered cells (weights and clusters ship), model-check size and power, continuous dose at an interior level. Budget is a scheduling fact | 5.8 |
| MINOR-1 efficiency | "in probe law S the SD ratio is 0.64 to 0.96"; no theorem claimed. A future-investigations row for locally efficient (variance-weighted) instruments is filed at merge | 5, 5.9 |
| MINOR-2 remainder | "to confirm" removed. The remainder terms are written; every nuisance is a regression of an observed variable on `H_t`, so the linear-remainder pattern does not apply and no non-H1 cell is needed. The technical reference states this | 3.1 |
| MINOR-3 M1 witness | the W1 law S3 has an `A_t -> A_j` path and `psi_j >= 0.5`; the test computes the mutated limit | 5.7 |
| MINOR-4 M3 | W1 asserts per-level blips and `ey_regimen` on the three-level node of law K | 5.7 |
| MINOR-5 M2 | kept; no q-only mutation. W5 is sized so that the M2 limit exceeds the tolerance, and the test computes that limit | 5.7 |
| MINOR-6 mean-term mutations | M5 (drop `phi_i - phi_bar` from the contrast curve) and M6 (drop the `E_n[Z_t]` derivative from the level curve). W3 runs on law H, where both terms are nonzero | 5.7 |
| MINOR-7 continuous doses | a static dose outside the observed range at a node refuses with `INVALID_DECLARATION` and names the range. The page says the static dose level is regular only under the structural model | 5.1, 5.9 |
| MINOR-8 positivity | report the smallest eigenvalue of each diagonal `G` block and the share of rows with an estimated probability within the declared distance of 0 or 1; a singular block refuses | 5.2 |
| MINOR-9 weights and clusters | ship as natural extensions: weighted nuisance fits, weighted means, whole-cluster folds, cluster-summed curves. Derivation lines in 5.3 | 5.3 |
| MINOR-10 calibration R | R comes from the design test for each positive calibration cell (pass probability >= 0.90); the quoted 2,400 is removed | 5.8 |
| MINOR-11 name | `StructuralNestedMean`, one-call `snmm()`. No collision at 1dd77126 (`grep` over `src/` and `docs/` finds neither name) | 5.2 |
| MINOR-12 map only | (a) no plans probe in a reader-facing page; closed-form law-V limit with a cleverly-only fast test; Markov restriction cited to NeurIPS Thm 2. (b) future-investigations row with the design notes. (c) prose-ledger steps and `nox -s docs` | 6 |

Row 26 in TRACKER.md, milestone B5. Cloud session g6jdeq. Branch `claude/project-thread-g6jdeq`
in both repos. Roadmap section: `docs/roadmap.md` "X44. Structural dynamic treatment effects".
Roadmap acceptance: "a written map of the targets and the assumptions, and the decision whether
to ship". Dependency X41 merged (#309, 1dd77126).

Part A (sections 1 to 4) is the assessment that the acceptance asks for. Part B (section 5) is the
implementation plan for the recommended decision. The decision is Eric's (decision card in the X44
thread, 2026-10-15). Section 6 is the plan if Eric picks "map only".

## 0. Sources

| item | status | locator |
| --- | --- | --- |
| EconML `DynamicDML` | read (code) | `econml` 0.17.0, wheel `econml-0.17.0-cp313-cp313-manylinux2014_x86_64...whl`, sha256 `c66ef0164fa807025a445e60ab9144cd0e1d0112bf2b232da9a5fd35d1b75045` (PyPI). File `econml/panel/dml/_dml.py`, lines cited below |
| Lewis and Syrgkanis (2021), "Double/Debiased Machine Learning for Dynamic Treatment Effects", *NeurIPS* 34 (arXiv:2002.07285) | read by the research session (NeurIPS main text; supplement `dynamic_effects_appendix.pdf` Apps A to E; arXiv:2002.07285v5, 17 Jun 2021, retitled "...via g-Estimation" and renumbered). Files on Eric's machine, `cleverly-references/x44` | section 7 |
| Robins (1994, 1997, 2004) structural nested mean models and g-estimation | not read. The supplement's Lemma 6 cites Robins (2004) Thm 3.1 (section 7); cleverly cites the supplement, not Robins | |
| cleverly `LTMLE`, `SequentialGComputation`, `SequentialIPW` | read (code and docs at 1dd77126) | `docs/technical-reference/longitudinal-tmle.md`, `sequential-baselines.md` |

Rule: no locator into the paper enters a cleverly-tmle document unless section 7 records it. Code
locators below are into the pinned EconML wheel.

## 1. What `DynamicDML` computes (code audit, EconML 0.17.0)

Notation: unit i, periods t = 0..m-1 (EconML's `n_periods`), state row S_t = (X_t, W_t) at period
t, treatment T_t, outcome Y = the outcome on the **last** period row only
(`Y[period_filters[self.n_periods - 1]]`, lines 90, 122). A discrete treatment is one-hot encoded
against the first category.

| step | code | what it computes |
| --- | --- | --- |
| outcome nuisance | `_DynamicModelNuisanceSelector.train`, lines 43-97 | for each t, q_t(S_t) = E[Y \| S_t], fitted on the **period-t row only**, not the history |
| treatment nuisances | same, lines 92-96 | for each pair j >= t, e_{j,t}(S_t) = E[T_j \| S_t] |
| residuals | `predict`, lines 99-133 | Y~_t = Y - q_t(S_t); T~_{j,t} = T_j - e_{j,t}(S_t), cross-fitted with `GroupKFold` over units for an integer `cv` (default 2); `cv` may also be an iterable of (train, test) splits |
| final stage | `_DynamicModelFinal.fit`, lines 193-210 | backward in t: Y_adj_t = Y~_t - sum_{j>t} theta_j(X_0) T~_{j,t}; regress Y_adj_t on T~_{t,t} (times phi(X_0) when X is given) with no intercept |
| heterogeneity | `fit` docstring, line 640; `X[period_filters[0]]` in `fit` | theta_t may vary only with the **first-period** features X_0, linearly in phi(X_0) |
| variance | `_fit_single_output_cov`, lines 291-346 | sandwich J^-1 Sigma J^-T / n_units over the stacked per-period equations, units i.i.d. Block (t, j) of J is filled with E[Z_{j,t} Z_{t,t}']; the derivative of equation t in theta_j is E[Z_{t,t} Z_{j,t}']. The two agree for a scalar coding and differ for a vector coding (review probe `review-econml-jacobian.py`: coefficient SEs differ by 0.27% and 0.44% on a three-level node). To recheck on the pinned wheel before a document cites it |
| refusals and limits | lines 609, 676 | balanced panels only; `sample_weight` and `sample_var` are ignored with a warning; no censoring; `effect(T0, T1)` takes static sequences |

The final stage solves, for each t, the estimating equation

E_n[ (Y~_t - sum_{j>=t} theta_j T~_{j,t}) T~_{t,t} ] = 0.

This is the g-estimating equation of a structural nested mean model (SNMM) whose blip at t is
gamma_t(h_t, a_t) = theta_t(x_0)' a_t, with the conditioning set reduced to S_t, and with the
outcome and treatment nuisances residualized for Neyman orthogonality. The paper states it:
NeurIPS Sec 1 ("a Neyman orthogonal g-estimation algorithm for linear structural nested mean
models") and Sec 7; supplement App A calls the moment "not doubly robust" but "locally robust ...
aka Neyman orthogonal".

## 2. Target map

### 2.0 Notation for the native estimator

Nodes t = 1..K. Baseline X_0. Time-varying covariates L_t, measured before A_t. History
H_t = (X_0, L_1, A_1, ..., A_{t-1}, L_t). Outcome Y at the end of study. c(a_t) is the coding of a
treatment level: the indicator for a binary node, the one-hot vector against the reference level
for a categorical node (dimension d_t = levels - 1), the dose for a continuous node. The reference
level is written 0. A static regimen is a = (a_1, ..., a_K), with a_bar_t = (a_1, ..., a_t).
Y(a_bar_t, 0) is the outcome with treatment set to a through node t and to the reference after t.

### 2.1 Map

| target | `DynamicDML` output | cleverly estimate of the same target | equal when |
| --- | --- | --- | --- |
| blip coefficients Psi_t: the effect of A_t on the final outcome, with every later treatment at the reference, as a linear function of declared features | `coef_`, `const_marginal_effect` (baseline features only) | none today; the native estimator reports `blip` | always a different estimand from a regimen value: a parameter of a restricted model |
| static sequence contrast E[Y(a)] - E[Y(a')] | `effect(X, T0=a', T1=a)`, averaged over X_0 by `ate` | `ate_regimen[a vs a']` of `LTMLE`, `SDR`, `SequentialGComputation`, `SequentialIPW` | the SNMM with blips that read only baseline columns and earlier treatments (2.2, steps 1 to 4). Linearity in the coding is an assumption for continuous nodes only; a binary or categorical blip is always linear in its indicator or one-hot coding. `DynamicDML` additionally needs blips that read X_0 only, and a Markov state (section 3) |
| static sequence level E[Y(a)] | not reported | `ey_regimen[a]` | the same condition, with E[Y(0)] from the blip-down identity (2.2, step 5) |
| conditional static contrast given X_0 = x | `effect(x, T0, T1)` | none (cleverly reports marginal regimen values) | different estimand (conditional on baseline features) |
| dynamic (history-dependent) regimen value | none | `LTMLE` and `SDR` regimens with rules | identified from the blips plus the law of the history under the rule (supplement App A Lemma 6, Eq. (2)). The native estimator does not estimate that law, so it does not report this target |
| additive shift MTP, stochastic or incremental policy | none | `LTMLE`/`SDR` MTPs, `IPSI` | identified from the blips plus the law of the history and of the natural treatment value under the policy (the Lemma 6 route). The native estimator does not estimate that law |
| static level or contrast when a blip feature reads a time-varying covariate | none | `ey_regimen`, `ate_regimen` of `LTMLE` and `SDR` | identified (Lemma 6 for the static regimen), but it needs E[phi_t(H_t(a))], the counterfactual law of L_t. Inference for that route is in arXiv Corollary 9 only. The native estimator refuses it (5.1) |
| survival, censored, or repeated outcomes | none (no censoring; one final outcome) | `LTMLE` survival and censoring paths | out of scope |

The roadmap's warning ("do not treat a structural coefficient as an unrestricted policy value")
is the first and the fifth rows. The second and third rows are the shared targets. They are
shared only under the structural model.

### 2.2 Derivation of the static level and contrast

Model (supplement App A, Assumption 2, with the declared feature map of 5.1):

gamma_t(h_t, a_t) := E[Y(a_bar_{t-1}, a_t, 0) - Y(a_bar_{t-1}, 0, 0) | H_t = h_t, A_t = a_t]
                   = c(a_t)' Psi_t phi_t(h_t),

where a_bar_{t-1} is the past treatment held in h_t, Psi_t is a d_t x p_t matrix of constants and
phi_t is a declared finite feature map. Assumption 1 (sequential exchangeability given H_t),
consistency (Y = Y(A_bar), L_t = L_t(A_bar_{t-1})) and positivity hold.

| step | statement | reason |
| --- | --- | --- |
| 1 | Y(a) - Y(0) = sum_{t=1}^K [Y(a_bar_t, 0) - Y(a_bar_{t-1}, 0)] | telescoping sum; the inner terms cancel |
| 2 | E[Y(a_bar_t, 0) - Y(a_bar_{t-1}, 0) \| H_t = h_t] = gamma_t(h_t, a_t) for h_t with past treatment a_bar_{t-1} | exchangeability at node t removes the conditioning on A_t = a_t in the blip definition |
| 3 | E[Y(a_bar_t, 0) - Y(a_bar_{t-1}, 0)] = E[gamma_t(H_t(a_bar_{t-1}), a_t)] | iterated expectation over the history; exchangeability and consistency at nodes 1..t-1 give the law of H_t(a_bar_{t-1}) as the g-formula law. This is the static special case of supplement Lemma 6, Eq. (2) |
| 4 | if phi_t reads only X_0 and the earlier treatments, E[gamma_t(H_t(a_bar_{t-1}), a_t)] = c(a_t)' Psi_t E[phi_t(X_0, a_bar_{t-1})] | under a static regimen the earlier treatments are the constants a_bar_{t-1}, and X_0 is not affected by treatment. The counterfactual law of L_t does not enter |
| 5 | E[Y - sum_{j>=t} gamma_j(H_j, A_j) \| H_t, A_t] = E[Y(A_bar_{t-1}, 0) \| H_t, A_t] for each t; at t = 1, E[Y(0)] = E[Y - sum_t gamma_t(H_t, A_t)] | backward induction. At t = K: consistency gives E[Y \| H_K, A_K] = E[Y(A_bar_K) \| H_K, A_K], and the blip definition subtracts E[Y(A_bar_K) - Y(A_bar_{K-1}, 0) \| H_K, A_K]. Step t from t + 1: the tower property over (L_{t+1}, A_{t+1}) gives E[Y(A_bar_t, 0) \| H_t, A_t], and subtracting gamma_t(H_t, A_t) = E[Y(A_bar_t, 0) - Y(A_bar_{t-1}, 0) \| H_t, A_t] gives the claim. At t = 1, H_1 holds no treatment, and the outer mean gives E[Y(0)] |

Result. Let phi_bar_t(a) := E[phi_t(X_0, a_bar_{t-1})]. Then

E[Y(a)] = E[Y(0)] + sum_t c(a_t)' Psi_t phi_bar_t(a),
E[Y(a)] - E[Y(a')] = sum_t c(a_t)' Psi_t phi_bar_t(a) - sum_t c(a'_t)' Psi_t phi_bar_t(a').

With phi_t that reads X_0 only, phi_bar_t(a) = phi_bar_t does not depend on a, and the contrast is
sum_t (c(a_t) - c(a'_t))' Psi_t phi_bar_t. Step 5 needs consistency and the blip definition only.
Exchangeability enters the estimating equation (5.2): E[Y(A_bar_{t-1}, 0) | H_t, A_t] then does not
depend on A_t.

Checks on probe law S: E[Y] - 1.56 E[A1] - 0.5 E[A2] = E[Y(0,0)] (review, "What is right").
On law V with phi_2 = (1, A1): the (1,1) contrast is 1.56 + 0.5 + 1.5 = 3.56, which is the law-V
truth (section 4).

## 3. Assumption map

| assumption | `DynamicDML` (code) | cleverly `LTMLE` and X41 baselines | native `StructuralNestedMean` | consequence |
| --- | --- | --- | --- | --- |
| sequential exchangeability | given the period state S_t only (Markov; NeurIPS Thm 2) | given the full observed history H_t | given H_t (SNMM Assumption 1) | if the state omits history that affects treatment and outcome, `DynamicDML` is confounded and the others are not (probe law M) |
| structural model | blips linear in treatment coding, varying only with X_0, additive across periods | none (nonparametric) | blips linear in the coding with constant Psi_t times a declared phi_t of baseline columns and earlier treatments | if a blip depends on an undeclared earlier treatment or on a time-varying covariate, the coefficients match no regimen contrast (probe law V for `DynamicDML`; laws V-base and L for the native estimator) |
| positivity | through T~ variance; no bounds | `g_bounds`, support diagnostics | average positivity E[Z~_tt Z~_tt'] >= lambda I (supplement Thm 8); diagnostics in 5.2 | |
| nuisance rates | cross-fitted, Neyman orthogonal | the same kind of condition for LTMLE's second-order remainder | each nuisance o_p(n^-1/4) (supplement Thm 8); products of errors (arXiv v5 Thm 4, Thm 8) | 3.1 |
| robustness of the point | not stated in the code | double robustness of `LTMLE` | consistent when every own-node treatment nuisance e_t is correct, even with a wrong q (3.1: every remainder term holds the own-node error). A correct q alone is not enough (App A: "not doubly robust"). An interval needs every nuisance at rate | |
| sampling | units i.i.d.; weights ignored with a warning | weights, clusters | weights (known, chain rule) and clusters (cluster as unit), 5.3 | |
| panel | balanced, equal periods; outcome at the last row | wide trajectories with censoring | wide trajectories, no censoring | |

### 3.1 Remainder and the linear-remainder screen

Write delta_q = q_hat_t - q_t and delta_{j,t} = m_hat_{j,t} - m_{j,t} (out-of-fold errors, functions
of H_t). The estimated moment of node t minus the oracle moment is, at the true Psi,

R_t = E[delta_{t,t} delta_q] - sum_{j>=t} E[delta_{t,t} delta_{j,t}'] psi_j.

Derivation: expand E[(Y~_t - delta_q - sum_{j>=t} (Z~_{j,t} - delta_{j,t})' psi_j)(Z~_{t,t} -
delta_{t,t})]. The term without errors is the oracle moment, which is zero. Each term linear in one
error is zero, because the errors are functions of H_t, E[Z~_{t,t} | H_t] = 0, and
E[Y~_t - sum_j Z~_{j,t}' psi_j | H_t] = 0. The products remain. In the review's scalar notation
the terms are (q_hat_t - q_t)(e_hat_tt - e_tt), theta_j (e_hat_jt - e_jt)(e_hat_tt - e_tt) and
theta_t (e_hat_tt - e_tt)^2.

Every nuisance, including the product nuisances m_{j,t} of MAJOR-1, is a regression of an
observed variable on H_t. No nuisance is fitted on an estimated index. The linear-remainder
pattern (AGENT-BRIEF, LINEAR-REMAINDER-AUDIT.md) does not apply, so the study needs no non-H1
cell. The technical reference states this sentence.

## 4. Probe (cloud, 2026-10-15)

`reviews/x44/probe.py` (copied from the session scratchpad; EconML 0.17.0 in a separate venv with
cleverly at 1dd77126). Two periods, binary treatments, linear laws, n = 2,000, 300 replications per
law. `DynamicDML(model_y=LinearRegression(), model_t=LogisticRegression(penalty=None),
discrete_treatment=True, cv=2)` with period states (W, S_t, A_{t-1}); `LTMLE` with the same linear
learners, in sample. Truths are exact (linear law).

| law | what changes | target | truth | `DynamicDML` bias (SD) | `LTMLE` bias (SD) |
| --- | --- | --- | --- | --- | --- |
| S | structural model holds | (1,0) vs (0,0) | 1.56 | -0.002 (0.057) | -0.001 (0.080) |
| S | | (0,1) vs (0,0) | 0.50 | -0.001 (0.042) | 0.000 (0.066) |
| S | | (1,1) vs (0,0) | 2.06 | -0.003 (0.071) | -0.004 (0.074) |
| V | the A2 blip is 0.5 + 1.5 A1 | (1,0) vs (0,0) | 1.56 | +0.757 (0.065) | +0.009 (0.074) |
| V | | (0,1) vs (0,0) | 0.50 | +0.757 (0.050) | +0.011 (0.067) |
| V | | (1,1) vs (0,0) | 3.56 | +0.014 (0.080) | +0.010 (0.075) |
| M | A2 and Y read S1, which the period-2 state omits | (1,0) vs (0,0) | 1.56 | -0.003 (0.059) | -0.001 (0.097) |
| M | | (0,1) vs (0,0) | 0.50 | +0.925 (0.070) | +0.003 (0.096) |
| M | | (1,1) vs (0,0) | 2.06 | +0.922 (0.090) | +0.002 (0.104) |

Logs: `reviews/x44/runS.log`, `runV.log`, `runM.log`. Under law V the `LTMLE` outcome
regressions omit the A1 x A2 term, so its consistency rests on the correct logistic `g`; its 0.01
biases are 2 to 3 Monte Carlo SE. Under law V the `DynamicDML` sum matches the (1,1) contrast while
each coefficient is off by 0.76: the coefficients are a projection, not blips of the law.

An earlier 200-replication run (penalized logistic `g`) gave: law S biases within 0.02 for both
estimators, with `DynamicDML` SDs 0.053/0.040/0.066 against `LTMLE` 0.072/0.065/0.068; law V
`DynamicDML` biases +0.749 and +0.749 on the single-switch contrasts (12 and 17 SD), `LTMLE`
biases below 0.004.

Review probes (`reviews/x44/`, EconML 0.17.0 venv):

| probe | finding |
| --- | --- |
| `review-past-treatment-blip.py` | law V, n = 200,000, cross-fitted boosting. A full-history fit with phi_2 = (1, A1) and the product nuisance E[A1 A2 \| H_1] recovers 1.557 / 0.508 / 3.553 (truth 1.56 / 0.50 / 3.56). A full-history fit with baseline-only phi gives 2.303 / 1.252 / 3.555: full-history conditioning alone does not repair law V |
| `review-m2-mutation.py` | law M, oracle q. A treatment nuisance on the period state biases theta_2 by -0.089 (0.411 against 0.5). A q-only Markov restriction with an oracle e is masked (0.5085) |
| `review-econml-jacobian.py` | the J block transpose of section 1 on a three-level node |

## 5. Decision and recommended design ("ship, restricted")

Recommendation: ship a cleverly-native g-estimator of the linear SNMM as a separately labelled
structural method. Do not wrap EconML; use the pinned EconML release as its comparator, outside
the library and CI (5.6).

Why ship (statistical merits only):
- It reports blip coefficients, with heterogeneity in declared baseline features and earlier
  treatments, which no cleverly estimator reports. It gives a regular static dose level for a
  continuous node under the structural model.
- In probe law S the SD ratio against `LTMLE` is 0.64 to 0.96. No theorem says that the
  unweighted g-estimator is more efficient than `LTMLE`; it is not the semiparametric efficient
  estimator in the SNMM, which needs variance-weighted instruments (5.9).
- Its interval theory is published: supplement Thm 8 for the linear-blip SNMM, and arXiv v5
  Thm 4 / Thm 8 for the variance estimator V_hat = J^-1 Sigma_hat J^-T (section 7).

Why not wrap: a wrapper cannot condition on the full history (EconML's nuisances read one period
row), cannot fit the product nuisances of past-treatment features, cannot reuse cleverly folds,
learners, weights or clusters, and does not expose the influence curve. A native implementation
conditions on H_t, which removes the Markov assumption (section 3, row 1) and leaves the
structural model as the only assumption beyond `LTMLE`'s.

### 5.1 Scope and refusals

| item | in scope | refusal (code; alternative or roadmap) |
| --- | --- | --- |
| design | `LongitudinalTreatment`, end-of-study outcome, no censoring | censoring at an end-of-study outcome: `API_REDIRECTION` to `LTMLE`/`SDR`. An IPCW g-estimator has estimated-weight derivative terms and needs its own theory; a roadmap id opens only if Eric wants it |
| outcome type | end-of-study outcome | survival, competing risks, repeated outcomes: `API_REDIRECTION` to the `LTMLE` survival and competing paths. Structural nested failure-time or cumulative models are different models, not extensions |
| treatment nodes | binary; categorical (one-hot against the reference level); continuous (linear dose); a vector categorical node as a joint-level one-hot, as `LTMLE` | a vector node with a continuous component: `IMPLEMENTATION_GAP`, roadmap X31 (as `LTMLE`) |
| continuous dose values | a static dose inside the observed range at its node, including the reference dose of E[Y(0)] | a dose outside the observed range: `INVALID_DECLARATION`; the message names the range |
| regimens | static sequences: levels and contrasts | dynamic rule, known stochastic plan, MTP or `Shift`: `API_REDIRECTION` to `LTMLE` or `SDR` with the regimen. IPSI tilt: `API_REDIRECTION` to `IPSI`. If Eric wants the Lemma 6 structural route tracked, these become `IMPLEMENTATION_GAP` with a new id |
| blip features | per node, a declared finite map phi_t of baseline columns and earlier treatment nodes (their codings), with an intercept and declared products | none for this class |
| blip features that read a time-varying covariate | the blips Psi_t and the reference level E[Y(0)] | a static level other than the reference, a contrast, or the model check: `IMPLEMENTATION_GAP` with a new roadmap id ("static regimen values from structural blips with time-varying features": Lemma 6 with arXiv Corollary 9, or a stack of Psi with `LTMLE` intermediate means E[phi_t(H_t(a))]); alternative `LTMLE` or `SDR` for the regimen contrast |
| nonparametric psi(x_0) | not offered (MSE rate only, supplement Thm 10) | |
| positivity | each diagonal block of G nonsingular | a singular block (no treatment variation given H_t): `INVALID_DECLARATION` |
| sampling | i.i.d.; known weights; clusters (5.3) | `weights_estimated=True` runs with a status (5.3) |
| cross-fitting | trajectory-level folds as in `LTMLE`; whole-cluster folds with clusters | |

`NO_ALTERNATIVE` is an alternative text, never a reason code. The precedents for
`API_REDIRECTION` are `IPW_MTP_REFUSAL` and `BASELINE_TILT_REFUSAL` in `longitudinal/estimator.py`.

### 5.2 Estimator

Name: `StructuralNestedMean`, with a one-call `snmm()` beside `gcomp()` and `ipw()` in
`longitudinal/estimator.py`. It takes the `LTMLE` learner arguments and a `blip_features`
declaration per node.

Coefficients: psi_t = vec(Psi_t), so c(a_t)' Psi_t phi_t = Z_t' psi_t with
Z_t := phi_t(H_t) ⊗ c(A_t) (dimension d_t p_t). psi = (psi_1, ..., psi_K).

Steps:

1. Nuisances, cross-fitted on trajectory folds. q_t(H_t) = E[Y | H_t]. For each j >= t,
   m_{j,t}(H_t) = E[Z_j | H_t] = E[phi_j(H_j) ⊗ c(A_j) | H_t]. For j = t this is
   phi_t(H_t) ⊗ e_t(H_t), with e_t = E[c(A_t) | H_t] (the class probabilities of a categorical
   node). For j > t, phi_j reads A_t..A_{j-1}, which H_t does not hold, so each component is a
   regression of an observed product on H_t. A factor that H_t determines is taken out of the
   regression. An indicator component uses the treatment learner as a classifier; a continuous
   component uses the outcome learner.
2. Residuals: Y~_t = Y - q_t(H_t); Z~_{j,t} = Z_j - m_{j,t}(H_t).
3. Score of node t: s_t(psi) = Z~_{t,t} (Y~_t - sum_{j>=t} Z~_{j,t}' psi_j). Solve E_n[s_t] = 0
   backward: psi_K = G_KK^-1 E_n[Z~_{K,K} Y~_K], then psi_t = G_tt^-1 E_n[Z~_{t,t}(Y~_t -
   sum_{j>t} Z~_{j,t}' psi_j)].
4. Validity: at the true psi, U_t := Y - sum_{j>=t} Z_j' psi_j has E[U_t | H_t, A_t] =
   E[Y(A_bar_{t-1}, 0) | H_t, A_t] (2.2 step 5), which does not depend on A_t (exchangeability).
   E[U_t | H_t] = q_t - sum_{j>=t} m_{j,t}' psi_j, so Y~_t - sum_j Z~_{j,t}' psi_j = U_t -
   E[U_t | H_t] has mean zero given (H_t, A_t). Z~_{t,t} is a function of (H_t, A_t). The moment
   is zero.
5. Reports: `blip` (Psi_t per node, level and feature), `ey_regimen[a]`, `ate_regimen[a vs a']`
   (5.3), and the diagnostics below.
6. Positivity diagnostics: the smallest eigenvalue of each diagonal block G_tt, and the share of
   rows with an estimated class probability within the declared distance (the `g_bounds` lower
   bound) of 0 or 1. A block with relative smallest eigenvalue below the declared floor refuses
   (5.1).

### 5.3 Influence curve, weights, clusters and status

Jacobian. G := E_n[-ds/dpsi] has block (t, j) = E_n[Z~_{t,t} Z~_{j,t}'] for j >= t and 0 for
j < t (block upper triangular in this order). The orientation matters: EconML fills the transpose
of the off-diagonal blocks (section 1). For a scalar coding the two agree.

| functional | estimate | IC_i |
| --- | --- | --- |
| psi | 5.2 step 3 | IC_psi,i = G^-1 s_i(psi_hat) |
| reference level mu_0 = E[Y(0)] | E_n[Y - sum_t Z_t' psi_t] | (Y_i - sum_t Z_{t,i}' psi_t - mu_0) - sum_t E_n[Z_t]' IC_psi_t,i |
| level L(a) | mu_0 + sum_t c(a_t)' Psi_t phi_bar_t(a), phi_bar_t(a) = E_n[phi_t(X_0, a_bar_{t-1})] | IC_mu0,i + sum_t c(a_t)' Psi_t (phi_t(X_0i, a_bar_{t-1}) - phi_bar_t(a)) + sum_t (phi_bar_t(a) ⊗ c(a_t))' IC_psi_t,i |
| contrast C(a, a') | L(a) - L(a') | IC_L(a),i - IC_L(a'),i. The mu_0 and E_n[Z_t] terms cancel |

Derivation lines: the level is a smooth function of (mu_0, psi, phi_bar(a)), each with a known
curve, so the curve follows by the delta method on a fixed-dimension stack. The derivative of
c(a_t)' Psi_t phi_bar_t in psi_t is phi_bar_t ⊗ c(a_t); the derivative of mu_0's estimating
function in psi_t is -E_n[Z_t]. phi_bar_t(a) is evaluated at the regimen's past, by substituting
a_bar_{t-1} into each unit's feature row. With baseline-only phi, the contrast curve is
sum_t (c(a_t) - c(a'_t))' Psi_t (phi_t,i - phi_bar_t) + sum_t (phi_bar_t ⊗ (c(a_t) -
c(a'_t)))' IC_psi_t,i, which is the review's form. With phi that reads earlier treatments only,
phi_t(X_0i, a_bar_{t-1}) is a constant, and the (phi_i - phi_bar) term is zero. A witness for that
term therefore needs a baseline feature (law H).

Two terms vanish at special laws. The (phi_i - phi_bar) term is zero when phi_t is constant. The
level's psi term is zero when E_n[Z_t] = phi_bar_t(a) ⊗ c(a_t). Mutations M5 and M6 (5.7) target
them on law H, where both are nonzero.

Variance: V_hat = Var_n(IC) / n, which for psi is G^-1 Sigma_hat G^-T / n with
Sigma_hat = E_n[s s'] (arXiv v5 Thm 4).

Weights (known, `weights_type` as `LTMLE`): every nuisance is fitted with the weights, every E_n is
the weighted mean, and the curve carries the factor w_i / E_n[w] (chain rule for a known weight,
a standard step). Clusters: whole-cluster folds, and the curve is summed within a cluster, which is
the unit (cluster as unit, a standard step). The few-cluster floor `MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS`
(20) is inherited from `LTMLE` and not measured for this estimator; the docs say so.

Status rule:

| fit | status | what the result reports |
| --- | --- | --- |
| cross-fitted (default), any learner | `influence_curve` under the structural model and the supplement Thm 8 conditions (each nuisance o_p(n^-1/4), average positivity; product rates in arXiv v5 Thm 4, Thm 8) | the curve and intervals |
| `n_folds=1`, every nuisance a `GLM` | `influence_curve`, valid when every GLM is correct, as in `sequential-baselines.md`. Doc note: the point is consistent when every own-node treatment nuisance is correct even if q is wrong (3.1), but that interval needs the mechanism-score stack, which this row does not build. With a wrong e_tt the bias is theta_t E[(e - e_hat)^2] / E[T~^2] (review probe: -0.089) | the curve and intervals |
| `n_folds=1`, a data-adaptive learner | `adaptive_baseline_plugin`, with its record reason extended to name this estimator and to point to cross-fitting, which already gives the interval. No read source gives the empirical-process condition for in-sample adaptive nuisances | the point estimate and a diagnostic curve under `plugin_std_error` |
| `weights_estimated=True` | `estimated_weight_plugin` (reason extended, as X41 M7) | the curve as a diagnostic |
| fewer than `MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS` clusters | `few_cluster_plugin`; floor inherited and not measured | as `LTMLE` |

Label: the status stays `influence_curve`, and the result carries a structural label: "valid under
the linear structural nested mean model with the declared blip features". The label appears in
the summary, in every table, and on each level and contrast row, and it survives `save()` and
`load()` (W6). The method does not take RM42b's `experimental` status: the roadmap reserves it for
unresolved evidence, and this method has published theory (supplement Thm 8) and a registered
study. A model-conditional `influence_curve` has a precedent in the GLM baselines.

### 5.4 Model check (assess)

The difference between the structural contrast and the `LTMLE` contrast on the same rows is
asymptotically linear with the difference of the two curves. Both estimators are asymptotically
linear, and the Cramér-Wold device gives the joint law of the fixed-dimension stack. Its mean is
zero under the structural model. It is a necessary-condition check, not a test of the model.

| item | rule |
| --- | --- |
| scope | discrete static regimens only, and only when the `LTMLE` fit has `influence_curve` status. A continuous node refuses with `INVALID_DECLARATION`: a continuous static dose has no nonparametric counterpart (it is not pathwise differentiable in the nonparametric model). The message says that the structural model is what makes the static dose regular |
| blip features that read a time-varying covariate | refused with the 5.1 `IMPLEMENTATION_GAP` (no static contrast is computed) |
| shared inputs | one `Folds` object for both fits; the same weights and clusters |
| statistic | joint Wald over the declared contrast vector (K regimens give K - 1 contrasts against the first), with the stacked difference covariance |
| rank rule | when the ratio of the smallest to the largest eigenvalue of the difference covariance is below a declared floor (a saturated phi can make the two curves nearly equal), report no test and say why |
| evidence | size cells on laws S and H; a power cell on law L whose exact-law power the design test computes from the declared contrast, the SD and n (AGENT-BRIEF power-cell rule). W4 asserts the population difference on law L in closed form, not a rejection |

### 5.5 Laws

| law | nodes and coding | structure | role |
| --- | --- | --- | --- |
| S2 | two binary | phi = 1; structural model holds | calibration; model-check size |
| S3 | three binary, with an A_t -> A_j path and psi_j >= 0.5 | phi = 1 | W1, M1 witness, calibration |
| K | two nodes, three levels each | phi = 1 | W1 per-level blips and `ey_regimen` (M3), W3 and M4 (vector J), calibration |
| C | two continuous doses | linear dose blips | static level at an interior dose; calibration |
| H | two binary | phi_1 = (1, W), phi_2 = (1, W, A1) | W3, M5, M6 (both mean terms nonzero); calibration; model-check size |
| P | probe law V | phi_2 = (1, A1) declared | past-treatment features; calibration |
| N | two binary | nonlinear q and e; phi = 1 | cross-fitted adaptive learners (a shallow regularized booster or a degree-2 logistic g, per the AGENT-BRIEF coverage note) |
| M | probe law M | phi = 1; A2 and Y read S1 | W5, M2; calibration (the native estimator conditions on H_t) |
| L | two binary | node-2 blip 0.5 + b S_2 | undeclared phi_2 = 1: expected-red negative control (truth row owned by the structural label) and model-check power. Declared phi_2 = (1, S_2): calibration of Psi and E[Y(0)] |
| V-base | probe law V | baseline-only phi declared | second negative control (expected red); shows the dependence on the declared features |

The design test computes each law's truths, the limit of the structural contrast on L and V-base,
and the mutated limits of 5.7.

### 5.6 EconML comparator

- Location: `tests/canonical/econml_dynamic_dml/`, after the zEpid precedent
  (`tests/canonical/zepid_cvtmle/`). It holds a `Dockerfile`, a hash-pinned `requirements.txt`
  (`econml==0.17.0`, wheel sha256 of section 0), the fixture generator
  `generate_parity_fixture.py`, the comparator runner, and the committed fixture. The container and
  runner hashes are gated as for the zEpid study.
- The library and CI never install EconML. No `pyproject.toml` extra. `tests/` imports EconML
  nowhere.
- The fixture holds the input arrays, the folds, and EconML's `coef_` and coefficient covariance
  for each parity case, plus the generator's sha256 and the wheel sha256. The generator runs in an
  isolated venv built from the pinned `requirements.txt` (or in the container); the cloud session
  can run it.
- Parity setup (MAJOR-6): cleverly's unit folds passed as EconML's `cv` iterable over the long
  rows; X_0 repeated on every period row; the full history as W, zero-padded on the early rows;
  the padding columns removed on both sides by a `VarianceThreshold` step; `LinearRegression` and
  a logistic model with `tol` near 1e-12.
- Before any document cites the transposed J blocks, the orientation is rechecked on the pinned
  wheel by the generator (it writes both sandwiches). Reporting the transpose upstream is Eric's
  call.
- The full comparator phase (the study's `pending_reference` replications) is a local container
  phase in TRACKER's study queue, `pending (not blocking)`. The row's thread registers its result
  in a follow-up PR.

### 5.7 Witnesses and mutation controls

| id | kind | what it shows |
| --- | --- | --- |
| W1 | exact law, S3 and K | on the finite support with weights equal to the exact probabilities and saturated `GLM` nuisances, psi, the per-level blips, `ey_regimen` and the contrasts equal the truth to 1e-10 |
| W2 | parity fixture | `blip` points equal `DynamicDML` to 1e-8 on every node type with baseline-only phi. SE parity only where every node is scalar. On law K, cleverly's SE equals the correct sandwich, and it differs from EconML's by the transposed-block amount. Contrast SE parity only with phi = 1 (EconML's `ate_inference` treats X as fixed) |
| W3 | influence curve | central finite differences of the stacked curve and of the level and contrast curves on laws H and K |
| W4 | nonzero witness, laws L and V-base | the population limit of the structural contrast differs from the regimen truth by the closed-form amount |
| W5 | Markov, law M | the native estimator equals the truth on the exact law |
| W6 | label | the structural label survives `save()`/`load()` and appears on each row |
| W7 | refusals | each 5.1 and 5.4 refusal raises its code |
| M1 | drop the sum_{j>t} adjustment | W1 fails on S3; the test computes the mutated limit and asserts it exceeds the tolerance |
| M2 | residualize the treatment nuisance on the period state only | W5 fails; the test computes the M2 limit and asserts it exceeds the tolerance. No q-only mutation (masked when e is correct) |
| M3 | one-hot against the wrong reference | W1 fails on the per-level blips and `ey_regimen` of law K (contrasts are invariant to the reference under baseline-only blips) |
| M4 | transpose the off-diagonal G blocks | W3 fails on law K; a scalar law is blind to it |
| M5 | drop (phi_i - phi_bar) from the contrast curve | W3 fails on law H |
| M6 | drop the E_n[Z_t] derivative from the level curve | W3 fails on law H |
| M7 | use e_{j,t} in place of the product nuisance m_{j,t} | W1 fails on law P |

### 5.8 Registered study

Python property phases gate the merge. Cells:

| cell | law | why |
| --- | --- | --- |
| calibration, linear learners | S2, S3, K, C (interior dose), H, P, M, L (declared phi: Psi and E[Y(0)]) | each shipped configuration |
| calibration, cross-fitted adaptive learners | N | the default status claims supplement Thm 8 with adaptive learners |
| weighted calibration | S2 with known weights | weights ship |
| clustered calibration | S2 with clusters | clusters ship |
| expected-red truth rows | L (undeclared), V-base | negative controls, owned by the structural label |
| model-check size | S2, H | MAJOR-5 |
| model-check power | L | MAJOR-5; power computed in the design test |
| comparator | S2, K, H (baseline-only) | `pending_reference` EconML 0.17.0, `comparison="matching implementation"`; local container phase, not blocking |

Ladder n = 500, 2,000, 8,000. R for each positive calibration cell comes from the design test
(pass probability under perfect calibration >= 0.90, AGENT-BRIEF rule). Property contract per
RM39b2 (`fit_properties`, `FAILURE_BOUND = 0.01`, `PROPERTY_RULES`, `PROPERTY_WITNESS`, clause
bindings). The red-cell reading of AGENT-BRIEF is declared before the run. The design test computes
the budget; if it exceeds the cloud VM, that is a scheduling fact, and the phase runs in parts or
in the local thread. Pre-queue design review at Opus medium before the run.

### 5.9 Docs

- `docs/technical-reference/structural-dynamic-effects.md`: the target and assumption maps
  (sections 2 and 3), the derivation of 2.2, the estimating equation and the curves of 5.2 and
  5.3, the status table, the remainder sentence of 3.1, the refusals, the model check, the
  continuous-dose note (the static dose level is regular only under the structural model), the
  inherited few-cluster floor, and the evidence. Paper locators come from section 7 only.
- User guide section in `longitudinal.md` beside the X41 baselines; capability rows; evidence page
  and grid row, labelled "Python property evidence, with comparator runs pending" until the
  container phase registers; `index.md` row.
- `docs/roadmap.md`: X44 removed. New ids: static regimen values with time-varying blip features
  (5.1); a future-investigations row for locally efficient (variance-weighted) g-estimation
  (MINOR-1); the dynamic-rule and IPCW ids only if Eric asks.
- Docstrings with Examples and See Also if `snmm` joins the task spine. `python -m tests.prose`,
  `--update`, judged rows in `tests/prose-report.md`, and `nox -s docs`.

## 6. Plan if Eric picks "map only"

1. `docs/technical-reference/structural-dynamic-effects.md` with sections 2 and 3 and the
   derivation of 2.2. The Markov restriction is cited to NeurIPS Thm 2 (section 7). The page cites
   no plans probe, because plans never enter cleverly-tmle and readers cannot reach them. It states
   the law-V gap from the closed-form limit of a baseline-only structural fit, and a fast test with
   cleverly alone checks that limit.
2. A user-guide note: for static sequence contrasts use `LTMLE`, `SDR` or the X41 baselines.
3. A future-investigations row for the native estimator, with the design notes of this plan
   (MAJOR-1 past-treatment features and product nuisances, MAJOR-6 EconML J transpose, the 5.3
   curves), so the reason not to ship stays findable.
4. Remove X44 from `docs/roadmap.md`; no estimator, no study.
5. `python -m tests.prose`, `--update`, judged rows in `tests/prose-report.md`; `nox -s docs`.

## 7. Source read (research session, relayed 2026-10-15 11:55)

| question | answer | locator (NeurIPS; arXiv v5) |
| --- | --- | --- |
| Q1 model | linear Markovian process: X_t = A T_{t-1} + B X_{t-1} + eta_t; T_t = p(T_{t-1}, X_t) + zeta_t; Y_t = theta_0' T_t + mu' X_t + eps_t. Linear transitions, constant effects. No numbered assumptions in the main text | NeurIPS Sec 2 Eq. (1); arXiv Sec 2 |
| Q1 SNMM generalization | Assumption 1 (sequential conditional exogeneity) and Assumption 2 (linear blip functions): gamma_t = psi_t' phi_t(x_bar_t, tau_bar_t), phi a known feature map of the full history, psi constant. So a blip may read time-varying states through phi | supplement App A; NeurIPS Sec 7; arXiv Secs 3-4 |
| Q2 target | theta_kappa: raise the treatment at period m - kappa by one unit, all later treatments set to zero (or a constant); theta_kappa = mu' B^{kappa-1} A | NeurIPS Sec 3 |
| Q2 identity | Lemma 1: V(tau) = E[Y_m \| do(T = tau)] - E[Y_m \| do(T = 0)] = sum_kappa theta_kappa' tau_{m-kappa}. Static contrasts follow by linearity (not stated) | NeurIPS Sec 3 Lemma 1; arXiv Sec 2.1 Lemma 1 |
| Q2 adaptive policies | Markov sections: non-adaptive policies only (Sec 6). Supplement Lemma 6 Eq. (2) identifies E[Y^(d)] for adaptive d through blips (after Robins 2004 Thm 3.1); NeurIPS gives no policy-value inference; arXiv Corollary 9 adds it | supplement App A Lemma 6; arXiv Corollary 9 |
| Q3 conditioning | Markov Thm 2: current period only. SNMM Assumption 1: full history. A "funnel state" summarizing history suffices | NeurIPS Sec 3 Thm 2; App A; Sec 7 |
| Q4 normality | Thm 4: nuisance L2 errors o(n^-1/4), bounded variables, E[zeta zeta'] >= lambda I; sqrt(n)(theta_hat - theta_0) -> N(0, M^-1 Sigma M^-T), M block lower-triangular, Sigma block diagonal. No variance estimator in NeurIPS. SNMM analogue: supplement Thm 8 (o_p(n^-1/4), average positivity). arXiv v5 Thm 4: product rates, full Sigma, explicit V_hat = J^-1 Sigma_hat J^-T, uniformly valid CI; SNMM Thm 8 | NeurIPS Sec 5 Thm 4 (proof B.4); supplement Thm 8; arXiv Sec 2.3 Thm 4, Thm 8 |
| Q5 SNMM relation | stated (quoted in section 1); also a "double regime" SNMM with a user baseline policy | NeurIPS Secs 1, 7 |
| Q6 heterogeneity | gamma_t = psi_t(x_0)' phi, fitted by recursive square loss ("dynamic RLearner"): MSE rate only, no inference (supplement Thm 10, Lemma 9, Algorithm 3). arXiv Thm 11 (misspecification bias), Thm 12 (sieve uniform consistency) | supplement App A.1; arXiv Thms 11-12 |

Numbering map NeurIPS to arXiv v5: Lemma 1 and Thm 2 Sec 3 to Sec 2.1; Thms 3-4 Sec 5 to Sec 2.3;
Thm 5 Sec 6 to Sec 2.4; SNMM Sec 7 plus App A to Secs 3-4; Lemma 9 to Lemma 10, Thm 10 to Thm 11,
Thm 11 (sparse blips) to Thm 13; Corollary 9 and Thm 12 arXiv only. Caveat: the proceedings PDF
has no text layer (pages checked visually); NeurIPS defines theta_kappa for kappa <= m but Lemma 1
sums to m - 1.

### 7.1 Consequences for the plan

- Interval theory: cite supplement Thm 8 (linear-blip SNMM, the native estimator's model) and
  arXiv v5 Thm 4 / Thm 8 for the variance estimator V_hat = J^-1 Sigma_hat J^-T.
- Blip features: a **declared finite feature map** phi_t with constant psi is a linear blip
  (Assumption 2, Thm 8, inference holds). Decided (thread, 2026-10-15): phi_t may read baseline
  columns and earlier treatments, with levels and contrasts (2.2 step 4). A nonparametric psi(x_0)
  has an MSE rate only and is not offered.
- Time-varying covariate features: psi and E[Y(0)] keep their inference. A static level or
  contrast then needs the counterfactual covariate law (Lemma 6), with inference only in arXiv
  Corollary 9 (preprint only). Decided: the static values refuse with `IMPLEMENTATION_GAP` and a
  new roadmap id X72 (5.1).
- Section 2, rows "dynamic regimen value", MTP and IPSI: identified through the blips plus the
  history law under the policy (Lemma 6); this row does not estimate that law and redirects to
  `LTMLE`, `SDR` or `IPSI`.
