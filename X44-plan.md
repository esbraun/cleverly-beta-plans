# X44 plan: structural dynamic treatment effects (rev 1, 2026-10-15)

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
| Lewis and Syrgkanis (2021), "Double/Debiased Machine Learning for Dynamic Treatment Effects", *NeurIPS* 34 (arXiv:2002.07285) | **pending source read** (requested from the research session through the coordinator, 2026-10-15 ~12:00) | questions Q1 to Q6 in section 7 |
| Robins (1994, 1997) structural nested mean models and g-estimation | not read; cited only if the research session confirms the paper's own statement of the relation | |
| cleverly `LTMLE`, `SequentialGComputation`, `SequentialIPW` | read (code and docs at 1dd77126) | `docs/technical-reference/longitudinal-tmle.md`, `sequential-baselines.md` |

Rule: no locator into the paper enters a cleverly-tmle document until the research session has
read it. Code locators below are into the pinned EconML wheel.

## 1. What `DynamicDML` computes (code audit, EconML 0.17.0)

Notation: unit i, periods t = 0..m-1 (EconML's `n_periods`), state row S_t = (X_t, W_t) at period
t, treatment T_t, outcome Y = the outcome on the **last** period row only
(`Y[period_filters[self.n_periods - 1]]`, lines 90, 122). A discrete treatment is one-hot encoded
against the first category.

| step | code | what it computes |
| --- | --- | --- |
| outcome nuisance | `_DynamicModelNuisanceSelector.train`, lines 43-97 | for each t, q_t(S_t) = E[Y \| S_t], fitted on the **period-t row only**, not the history |
| treatment nuisances | same, lines 92-96 | for each pair j >= t, e_{j,t}(S_t) = E[T_j \| S_t] |
| residuals | `predict`, lines 99-133 | Y~_t = Y - q_t(S_t); T~_{j,t} = T_j - e_{j,t}(S_t), cross-fitted with `GroupKFold` over units (default `cv=2`) |
| final stage | `_DynamicModelFinal.fit`, lines 193-210 | backward in t: Y_adj_t = Y~_t - sum_{j>t} theta_j(X_0) T~_{j,t}; regress Y_adj_t on T~_{t,t} (times phi(X_0) when X is given) with no intercept |
| heterogeneity | `fit` docstring, line 640; `X[period_filters[0]]` in `fit` | theta_t may vary only with the **first-period** features X_0, linearly in phi(X_0) |
| variance | `_fit_single_output_cov`, lines 291-346 | sandwich J^-1 Sigma J^-T / n_units over the stacked per-period equations, units i.i.d. |
| refusals and limits | lines 609, 676 | balanced panels only; `sample_weight` and `sample_var` are ignored with a warning; no censoring; `effect(T0, T1)` takes static sequences |

The final stage solves, for each t, the estimating equation

E_n[ (Y~_t - sum_{j>=t} theta_j T~_{j,t}) T~_{t,t} ] = 0.

This is the g-estimating equation of a structural nested mean model (SNMM) whose blip at t is
gamma_t(h_t, a_t) = theta_t(x_0)' a_t, with the conditioning set reduced to S_t, and with the
outcome and treatment nuisances residualized for Neyman orthogonality. (The identification of
`DynamicDML` with SNMM g-estimation is my reading of the code. Q5 asks whether the paper states
it.)

## 2. Target map

| target | `DynamicDML` output | cleverly estimate of the same target | equal when |
| --- | --- | --- | --- |
| theta_t: effect of a unit change in T_t on the final outcome, with every later treatment set to its reference value, given the history | `coef_`, `const_marginal_effect` | none (no SNMM blip in cleverly) | always a different estimand: a blip parameter of a restricted model, not a regimen value |
| static sequence contrast E[Y(a)] - E[Y(a')] | `effect(X, T0=a', T1=a)` = sum_t theta_t(x_0)'(a_t - a'_t), averaged over X_0 by `ate` | `ate_regimen[a vs a']` of `LTMLE`, `SDR`, `SequentialGComputation`, `SequentialIPW` | the blips depend on no time-varying history (only X_0) and are linear in the treatment coding (any categorical node is linear in its one-hot coding) |
| static sequence level E[Y(a)] | not reported | `ey_regimen[a]` | same condition, using E[Y(0)] = E[Y - sum_t theta_t' A_t] (the SNMM blip-down identity; section 5 reports it) |
| conditional static contrast given X_0 = x | `effect(x, T0, T1)` | none (cleverly reports marginal regimen values) | different estimand (conditional on baseline features) |
| dynamic (history-dependent) regimen value | none | `LTMLE` and `SDR` regimens with rules | **not identified from theta alone**: E[Y^d] = E[Y(0)] + sum_t E[theta_t' A_t^d] needs the law of the treatment under d, which reads the counterfactual history |
| additive shift MTP, stochastic or incremental policy | none | `LTMLE`/`SDR` MTPs, `IPSI` | **not identified from theta alone**, for the same reason: the natural value of A_t under the policy depends on the counterfactual history |
| survival, censored, or repeated outcomes | none (no censoring; one final outcome) | `LTMLE` survival and censoring paths | out of scope |

The roadmap's warning ("do not treat a structural coefficient as an unrestricted policy value")
is the first and the fifth rows. The second row is the only shared target, and it is shared only
under the structural model.

## 3. Assumption map

| assumption | `DynamicDML` (code) | cleverly `LTMLE` and X41 baselines | consequence |
| --- | --- | --- | --- |
| sequential exchangeability | given the period state S_t only (Markov) | given the full observed history H_t | if the state omits history that affects treatment and outcome, `DynamicDML` is confounded and `LTMLE` is not (probe law M) |
| structural model | blips linear in treatment coding, varying only with X_0, additive across periods | none (nonparametric) | if a later blip depends on an earlier treatment or a time-varying state, theta_t matches no regimen contrast (probe law V) |
| positivity | through T~ variance; no bounds | `g_bounds`, support diagnostics | |
| nuisance rates | cross-fitted, Neyman orthogonal; product-rate condition (pending Q4) | the same kind of condition for LTMLE's second-order remainder | |
| sampling | units i.i.d.; no weights (ignored with a warning) | weights, clusters | |
| panel | balanced, equal periods; outcome at the last row | wide trajectories with censoring | |

Linear-remainder screen (AGENT-BRIEF): the final stage regresses on residuals of nuisances fitted on
S_t, not on an estimated index, and the equation is orthogonal in (q_t, e_{j,t}). The remainder is
a product of the outcome-nuisance and treatment-nuisance errors, so the pattern does not apply.
To confirm against the paper's theorem (Q4).

## 4. Probe (cloud, 2026-10-15)

`reviews/x44/probe.py` (copied from the session scratchpad; EconML 0.17.0 in a separate venv with
cleverly at 1dd77126). Two periods, binary treatments, linear laws, n = 2,000, 300 replications per
law. `DynamicDML(model_y=LinearRegression(), model_t=LogisticRegression(penalty=None),
discrete_treatment=True, cv=2)` with period states (W, S_t, A_{t-1}); `LTMLE` with the same linear
learners, in sample. Truths are exact (linear law).

| law | what changes | target | truth | `DynamicDML` bias (SD) | `LTMLE` bias (SD) |
| --- | --- | --- | --- | --- | --- |
| S | structural model holds | (1,0) vs (0,0) | 1.56 | see `reviews/x44/runS.log` | |
| S | | (0,1) vs (0,0) | 0.50 | | |
| S | | (1,1) vs (0,0) | 2.06 | | |
| V | the A2 blip is 0.5 + 1.5 A1 | (1,0), (0,1), (1,1) | 1.56, 0.50, 3.56 | see `runV.log` | |
| M | A2 and Y read S1, which the period-2 state omits | same as S | | see `runM.log` | |

An earlier 200-replication run (penalized logistic `g`) gave: law S biases within 0.02 for both
estimators, with `DynamicDML` SDs 0.053/0.040/0.066 against `LTMLE` 0.072/0.065/0.068; law V
`DynamicDML` biases +0.749 and +0.749 on the single-switch contrasts (12 and 17 SD), `LTMLE`
biases below 0.004.

## 5. Decision and recommended design ("ship, restricted")

Recommendation: ship a cleverly-native g-estimator of the linear SNMM as a separately labelled
structural method. Do not wrap EconML; use the pinned EconML release as its comparator.

Why ship (statistical merits only):
- Under its model it is more efficient than the nonparametric estimators for the shared static
  contrasts (probe law S: SD ratio 0.6 to 0.97).
- It reports blip coefficients and baseline-feature heterogeneity, which no cleverly estimator
  reports, and it handles continuous doses with a linear dose effect at every node.
- Its interval theory is published (pending Q4), with an orthogonal remainder.

Why not wrap: a wrapper cannot condition on the full history (EconML's nuisances read one period
row), cannot reuse cleverly folds, learners, weights or clusters, and does not expose the
influence curve. A native implementation conditions on H_t, which removes the Markov assumption
(row 1 of section 3) and leaves the structural model as the only assumption beyond `LTMLE`'s.

### 5.1 Scope

| item | in scope | refusal (reason) |
| --- | --- | --- |
| design | `LongitudinalTreatment`, end-of-study outcome, no censoring | censoring, survival, competing risks, repeated outcomes: `IMPLEMENTATION_GAP` with a new roadmap id if the theory is a standard extension, else `NO_ALTERNATIVE` (decide in review) |
| treatment nodes | binary, categorical (one-hot against the reference level), continuous (linear dose) | vector nodes: decide in review |
| regimens | static sequences: levels and contrasts | dynamic, stochastic, MTP, IPSI: `DIFFERENT_ESTIMAND` (section 2: not identified from the blips) |
| heterogeneity | blips linear in declared baseline features phi(X_0) | time-varying effect modifiers: refuse, `DIFFERENT_ESTIMAND` |
| sampling | i.i.d.; weights and clusters as the standard weighted equation and cluster-as-unit extension, if the review agrees | |
| cross-fitting | trajectory-level folds as in `LTMLE` | |

### 5.2 Estimator

Name to settle in review (candidates: `SequentialGEstimation`, `StructuralNestedMean`); a one-call
form beside `gcomp()` and `ipw()`. Steps:

1. For each node t, cross-fit q_t(H_t) = E[Y | H_t] and e_{j,t}(H_t) = E[T_j | H_t] for j >= t
   (vector-valued for one-hot nodes).
2. Solve the stacked equations of section 1 backward for theta = (theta_0, ..., theta_{m-1})
   (each theta_t of dimension d_t x dim phi).
3. Report `blip[t=k, level]` (and per feature), `ate_regimen[a vs a']` = sum_t E_n[phi(X_0)]'
   theta_t (a_t - a'_t), and `ey_regimen[a]` = E_n[Y - sum_t theta_t(X_0)' A_t] + sum_t
   E_n[theta_t(X_0)' a_t].
4. Influence curve from the stacked equation (J^-1 times the per-unit score, plus the mean terms
   of step 3); status `influence_curve` under the declared structural model.

Every result carries a structural label in its summary and status reason ("valid under the linear
structural nested mean model with baseline-only modification"). Where RM42b's experimental status
has merged by then, the review decides whether this method also takes it.

### 5.3 Model check (assess)

The difference between the structural contrast and the `LTMLE` contrast on the same folds is
asymptotically linear with the difference of the two influence curves (a fixed-dimension stack),
and its mean is zero under the structural model. Report it as a diagnostic with a Wald test.
It is a necessary-condition check, not a test of the model.

### 5.4 Witnesses and mutation controls

| id | kind | what it shows |
| --- | --- | --- |
| W1 | exact law, linear SNMM | theta and the contrasts equal the truth on a population-sized exact draw |
| W2 | parity | with full-history W rows and EconML's folds and learners, `blip` and its SE equal `DynamicDML` to 1e-8 |
| W3 | influence curve | finite-difference check of the stacked curve |
| W4 | nonzero witness, law V | the structural contrast differs from `LTMLE`, and the model check rejects |
| W5 | Markov | on law M, the native estimator is unbiased and `DynamicDML` with period states is not |
| M1 | mutation: drop the sum_{j>t} adjustment | W1 fails |
| M2 | mutation: residualize T_j on S_t only | W5 fails |
| M3 | mutation: one-hot against the wrong reference | W1 fails on a three-level node |

### 5.5 Registered study (Python only)

Laws: S (binary, two and three nodes), C (continuous doses), H (baseline heterogeneity), V (the
structural model fails; declared expected-red truth row for the structural contrast against the
regimen truth, owned by the structural label, plus the model check's power), M (Markov state
omits history). Ladder n = 500, 2,000, 8,000. Calibration cells R = 2,400 (AGENT-BRIEF pass-
probability rule). Property contract per RM39b2 (`fit_properties`, `FAILURE_BOUND = 0.01`,
`PROPERTY_RULES`, `PROPERTY_WITNESS`, clause bindings). EconML 0.17.0 parity as the comparator
(`comparison=` per RM42a), run in the Python phase. Budget to compute in the design test; linear
learners make it small, so it runs in the cloud. Pre-queue design review at Opus medium before the
run.

EconML enters only the study and test environment (a pinned `econml==0.17.0` in a study extra);
the library does not import it.

### 5.6 Docs

- `docs/technical-reference/structural-dynamic-effects.md`: the target and assumption maps
  (sections 2 and 3), the estimator, the refusals, the evidence.
- User guide section in `longitudinal.md` beside the X41 baselines; capability rows; evidence page
  and grid row; `docs/roadmap.md` X44 removed (with any new ids for refused extensions).

## 6. Plan if Eric picks "map only"

1. `docs/technical-reference/structural-dynamic-effects.md` with sections 2 and 3, the probe's
   findings as a cited artifact (`tests/` does not import EconML, so the page cites the plans
   probe only as an investigation, or re-derives the law-V gap analytically: under law V the
   structural fit's limit is computable in closed form, and a fast test can check that with
   cleverly alone).
2. A user-guide note: for static sequence contrasts use `LTMLE`, `SDR` or the X41 baselines.
3. Remove X44 from `docs/roadmap.md`; no estimator, no study.

## 7. Questions for the source read (sent to the research session)

Q1 the structural model and its assumption numbers (linear Markov? blips on time-varying states?
linear transitions?); Q2 the definition of theta_t and the static-sequence identity; whether
adaptive policies are identified; Q3 the exchangeability conditioning set; Q4 the asymptotic
normality theorem, rate conditions and variance; Q5 the stated relation to SNMM g-estimation; Q6
the heterogeneous extension and its theorem. Published versus arXiv numbering for each.
