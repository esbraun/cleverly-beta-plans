# X45 plan: parametric forward-simulation g-formula (rev 1)

Row: roadmap X45, milestone B5, readiness "source audit". Dependency X41 (merged #309, main
1dd77126). Owner: cloud session 0ivfrf, branch `claude/project-thread-0ivfrf` in both repos.

Roadmap text (`docs/roadmap.md:636-646`): "The NICE Monte Carlo g-formula models and simulates
covariate trajectories. It differs from backward sequential regression. McGrath et al. (2020),
*Patterns*, describe `gfoRmula`, and `pygformula` implements it in Python. Keep it as an optional
integration. Compare a shared target under correctly specified laws, and account for the
simulation error. A model-based fixed continuous path states its model reliance and its
extrapolation assumptions. Acceptance: a registered study on a shared target, with the Monte Carlo
error declared."

## 0. Sources

| source | locator | what it gives | read |
| --- | --- | --- | --- |
| roadmap X45 | `docs/roadmap.md:636-646` | the contract quoted above | first-hand |
| `pygformula` 1.2.0 (PyPI wheel, MIT) | `parametric_gformula/parametric_gformula.py:46-330` (arguments), `simulate.py:24-480` | the NICE algorithm as shipped: fit one pooled-over-time model per time-varying covariate (`covtypes` binary, normal, categorical, truncated and others), one outcome model, an optional competing-event model; take each unit's observed time-0 row as is (`simulate.py:207-267`); from time 1 on, draw each covariate in declared order from its fitted model given the simulated history, then set treatment by the intervention; end-of-study outcomes read the *predicted mean* at the last time (`Py`, `Ey`, `simulate.py:443-447, 473-477`), never a drawn outcome; survival risk is the hazard-product sum $\sum_t \prod_{s<t}(1-h_s)(1-d_s)\, h_t (1-d_t)$ with competing events (`simulate.py:455-471`); `n_simul` defaults to $n$, and a different `n_simul` resamples ids with replacement (`parametric_gformula.py:548-551`); normal covariates are truncated to the observed range by default (`sim_trunc=True`); inference is the nonparametric bootstrap (`nsamples`, percentile or normal interval, `ci_method`) | first-hand |
| `pygformula` dependencies | wheel `METADATA` | `PyQt5`, `matplotlib`, `seaborn`, `lifelines`, `pytruncreg`, `statsmodels` | first-hand |
| McGrath et al. (2020), *Patterns* 1(3), 100008, doi:10.1016/j.patter.2020.100008 | to read: the algorithm section and the bootstrap | the `gfoRmula` algorithm and its inference | **requested from the research session** (cloud network blocks paper sites) |
| `gfoRmula` (CRAN) | to read: `R/gformula.R`, `R/simulate.R` | the reference implementation the paper describes | **requested from the research session** |
| Robins (1986), *Math. Modelling* 7, 1393-1512, Section 6 | g-computation algorithm formula | identification; the Monte Carlo evaluation | cited by McGrath et al.; to be confirmed by the research session |
| Stefanski & Boos (2002), *Am. Stat.* 56(1), Section 2 | the stacked M-estimator sandwich | the interval (section 2.4) | already cited by X41 (`docs/technical-reference/sequential-baselines.md`) |
| X41 code | `src/cleverly/longitudinal/baselines.py`, `estimator.py:5263-5560` | the `_Baseline` class, `GLM` stacked-score machinery (`_solve`, information matrices), statuses, refusals and the `GComputationMethod` pattern this row reuses | first-hand |

The plan proceeds on the first-hand `pygformula` read. Section 7 lists the points that the
paper and `gfoRmula` reads must confirm before the evidence page cites them.

## 1. Scope

### 1.1 What ships

| item | content |
| --- | --- |
| estimator | `cleverly.longitudinal.ParametricGFormula`, a third `_Baseline` subclass beside `SequentialGComputation` and `SequentialIPW` |
| method | `ParametricGFormulaMethod` (name `"parametric_gformula"`) in `cleverly.methods`, as `GComputationMethod`; one-call form `gformula()` |
| models | one conditional model per time-varying covariate column at nodes 2..T (declared order within a node), one outcome model, and for survival one hazard model per node (plus one per competing cause). Default learner: `GLM()` with `family="auto"`: two labels give binomial, more integer labels multinomial, a real column Gaussian with the residual variance as a fitted parameter |
| history | node-specific (time-stratified) models on the full history `[W, L_1, A_1, ..., L_t(earlier columns)]`, main terms by default, `GLM(interactions=k)` for products. Node 1 covariates and the baseline are each unit's observed values, as in `pygformula` |
| simulation | each observed unit is replicated `n_draws` times (default 10). Each copy draws its covariates forward from the fitted models, with treatment set by the plan. No resampling of units. One seeded stream shared by every regimen (common random numbers) |
| outcomes | end of study: the mean of the predicted outcome mean at the last node (never a drawn outcome); survival and competing risks: the hazard-product (Aalen-Johansen) sum along each simulated path; repeated outcomes: the predicted mean of `Y_s` at each horizon (each `Y_s` is the first covariate of block `s + 1`, so the path already simulates it) |
| plans | static, dynamic (known rules on the simulated history), known stochastic policies (drawn on the simulated history), modified treatment policies (the natural treatment is drawn from a fitted treatment model, then shifted), and a fixed dose at a continuous node (section 1.3) |
| censoring | every model fits on the rows still in the study before its node; the plan intervenes on censoring (no simulated censoring) |
| weights, clusters | observation weights enter every score and the outer mean; a cluster is the unit of the curve, as for `LTMLE` |
| inference | the stacked influence curve with the Monte Carlo error carried per unit (section 2.4), status `influence_curve` when every model the estimate reads is a `GLM`; points only (`adaptive_baseline_plugin`) otherwise. Full-refit bootstrap as for the other baselines (sd only) |
| diagnostics | the treatment and censoring mechanisms fit for the positivity diagnostics only, as `SequentialGComputation` does |

### 1.2 Status

| fit | status | reported |
| --- | --- | --- |
| every covariate, outcome, hazard and (for an MTP) natural-treatment model is a `GLM` | `influence_curve` | the stacked curve with the Monte Carlo term, and an interval |
| any of those models is another learner | `adaptive_baseline_plugin` | the point; the diagnostic curve under `plugin_std_error` |
| `weights_estimated=True` | `estimated_weight_plugin` | as for the other baselines |

### 1.3 A fixed dose at a continuous node

`LTMLE` refuses it (`refuse_continuous_assignments`, `DIFFERENT_ESTIMAND`), because the
nonparametric target is not pathwise differentiable. Under the parametric model it is a smooth
function of a finite parameter, so the delta method applies. `ParametricGFormula` accepts it, and
the result states the model reliance: the summary line and the evidence page say the interval
holds only within the parametric model, and that the estimate extrapolates every model to the
fixed dose. A support diagnostic reports the share of observed doses within a declared window of
the fixed dose at each node (the same quantity the X40 support check reads; reuse its helper if X40
has merged, else a local helper).

### 1.4 Refused, with text and codes (RM42a)

| request | refusal |
| --- | --- |
| `n_folds > 1` | as the other baselines (`baseline_cross_fit_refusal`) |
| `msm=` | `BASELINE_MSM_REFUSAL` |
| `alpha=`, `max_iter=`, `tol=` | `baseline_no_fluctuation_refusal` (TypeError) |
| an odds tilt with an estimated mechanism | **decision for the review**: accept (draw from the tilted fitted treatment model; the treatment GLM joins the stack) or refuse with `BASELINE_TILT_REFUSAL`. The plan proposes to accept it: the parametric g-formula of a tilt is a smooth function of the treatment GLM's parameter, so the same stack covers it |
| a continuous covariate with a non-Gaussian family | `CapabilityError`, `NO_ALTERNATIVE`: the forward draw needs a conditional law, and the shipped `GLM` gives one only for binomial, multinomial and Gaussian |
| a continuous covariate whose learner has no residual variance (non-`GLM`) | points only, with the Gaussian residual draw named in the status message |

### 1.5 Out of scope, with reasons

| item | reason |
| --- | --- |
| pooled-over-time models with lag and cumulative-average history terms (the `pygformula` default) | a model restriction, not a different method. It needs a history-summary interface that the wide panel lacks. The comparator run emulates node-specific models through time interactions (section 5.4). **Review question**: whether a pooled mode belongs in this row |
| truncation of simulated normal covariates to the observed range (`sim_trunc`) | it changes the estimator to a non-smooth function of the parameter and biases a correctly specified Gaussian model. The comparator run sets `sim_trunc=False` |
| `pygformula` as a runtime dependency | its `PyQt5`, `matplotlib` and `seaborn` requirements are not acceptable in an extra. "Optional integration" is read as: an optional estimator in `cleverly`, with `pygformula` as the comparator in its own environment |
| visit processes, custom history functions, restrictions | `pygformula` conveniences without a target change; declined for the beta |

## 2. Theory

### 2.1 Identification

The target is the regimen mean (or risk) of `LTMLE` under the same sequential exchangeability,
positivity and consistency. The g-formula factorizes the observed law into the covariate laws
$p(L_t \mid \bar L_{t-1}, \bar A_{t-1}, W)$ and the outcome law (Robins 1986). The parametric
g-formula replaces each factor by a fitted parametric model.

### 2.2 The estimator

Write $\theta = (\theta_{L}, \theta_Y, \theta_A)$ for the stacked model parameters ($\theta_A$ only
for an MTP or a tilt), and $\Phi_\theta(w, l_1)$ for the regimen mean of the outcome functional
given a unit's baseline and node-1 covariates under the models. The target functional is
$\psi(\theta, P) = P_n[w\, \Phi_\theta(W, L_1)] / P_n[w]$. The estimator evaluates $\Phi$ by Monte
Carlo: unit $i$'s $m$ copies give $\hat\Phi_i = m^{-1} \sum_j f(W_i, L_{1i}, \xi_{ij}; \hat\theta)$,
with $f$ the predicted outcome mean at the path's last node (end of study) or the path's hazard
sum (survival), and $\hat\psi = \sum_i w_i \hat\Phi_i / \sum_i w_i$.

### 2.3 The stacked curve

Each model solves its own score equation on its own rows. Unlike the ICE chain of X41, no model's
target depends on another model's parameter, so the stacked Jacobian is block diagonal. A Gaussian
model adds the variance equation $P_n[w R (r^2 - \sigma^2)] = 0$. The curve is

$$\mathrm{IF}_i = \frac{w_i}{\bar w} (\hat\Phi_i - \hat\psi) + \sum_k D_k^\top M_k^{-1} S_{k,i},$$

with $S_{k,i}$ model $k$'s score at unit $i$, $M_k$ its information over $n$, and
$D_k = \partial \psi / \partial \theta_k$. The derivative is computed on the simulated paths:

| model | $D_k$ |
| --- | --- |
| the outcome mean at the last node; a hazard | pathwise: $P_{\text{sim}}[\partial f / \partial \theta_k]$, analytic through the GLM link and, for survival, through the hazard-product sum |
| a drawn covariate (binary, categorical, Gaussian) or a drawn natural treatment | the score-function identity $\partial_\theta E_\theta[f] = E_\theta[(f - b)\, \partial_\theta \log p_\theta(L_k \mid H_k)]$, with the baseline $b$ the leave-one-copy-out mean of the unit's other copies (independent of the copy's own draw, so the identity holds exactly) |

The score-function form needs no smoothness of $f$ in the drawn value, which a downstream binary
draw would break, and it covers binary, categorical and Gaussian draws the same way.

### 2.4 The Monte Carlo error

Conditional on the data, the copy draws are independent across units. So $\hat\Phi_i = \Phi_i +
e_i$ with $E[e_i \mid \text{data}] = 0$ and $\mathrm{Var}(e_i \mid \text{data}) = \sigma_i^2 / m$.
The total error of $\hat\psi$ is the statistical error plus $\bar e$, and
$\mathrm{Var}(\bar e) = n^{-2} \sum_i \sigma_i^2 / m$. The curve above uses $\hat\Phi_i$, not
$\Phi_i$, so its empirical variance is $\mathrm{Var}(\Phi) + \overline{\sigma^2}/m$ plus terms that
vanish: the sample variance of the curve over $n$ is the statistical variance plus the Monte Carlo
variance. The reported standard error therefore carries the simulation error by construction,
for every regimen, and for every contrast, because common random numbers make the contrast's copy
means $\hat\Phi^a_i - \hat\Phi^b_i$ carry the contrast's own Monte Carlo variance. The result also
reports the Monte Carlo share $\overline{\sigma^2}/(m\, \widehat{\mathrm{Var}}(\mathrm{IF}))$ per
parameter, so the user sees how much of the interval is simulation error, and `n_draws` raises it
down.

The $D_k$ estimates carry their own Monte Carlo error. It perturbs the curve by
$O_p((nm)^{-1/2})$ relative, which moves the standard error and not the centre. W8 below measures it.

### 2.5 Eligibility record

| step | argument | standard step |
| --- | --- | --- |
| each model's estimate | the GLM score equations | a stacked estimating equation |
| the plug-in functional $\psi(\theta, P_n)$ | $\psi$ is a differentiable function of a finite $\theta$ and a mean over $P_n$ | the chain rule for influence functions |
| the Monte Carlo evaluation | conditionally independent mean-zero errors per unit, carried by the copy means | variance of a conditional mean; no limit theorem of a new kind |
| a fixed dose at a continuous node | the target is smooth in $\theta$ inside the parametric model | the delta method; the claim is scoped to the model (section 1.3) |
| a tilt | the intervention law is a smooth function of $\theta_A$ | the chain rule; the treatment GLM joins the stack |

Verdict: a natural extension of the published parametric g-formula, with the analytic interval as
a stacked-equation and chain-rule extension of the bootstrap that `pygformula` and `gfoRmula`
ship. The bootstrap stays available.

**Linear-remainder screen.** Not exposed. No regression is fitted on an estimated index; every
model is fitted on observed columns, and the remainder is exactly zero under correct
specification. The interval is a parametric-model interval, so its validity condition is correct
specification of every model the estimate reads, which the docs state as for X41.

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/longitudinal/gformula.py` (new) | model fitting per node and column; the forward simulation; $f$ for each outcome kind; the copy means; the score-function and pathwise derivatives; the stacked curve; the Monte Carlo share |
| `src/cleverly/longitudinal/estimator.py` | `ParametricGFormula(_Baseline)`, with `n_draws`, `covariate_learner`, `outcome_learner`, `hazard_learner`; a `_run_gformula` beside `_run_baseline`; the fixed-dose exemption; status wiring |
| `src/cleverly/learners/glm.py` | a Gaussian residual variance on the fitted model, and per-row log-density scores for binomial, multinomial and Gaussian families, if the shipped GLM lacks them |
| `src/cleverly/methods.py`, `study.py`, `__init__.py`, `longitudinal/__init__.py` | the method, the one-call form, the exports |
| `src/cleverly/_inference_status.py`, refusal registry | any new refusal codes, with roadmap ids where IMPLEMENTATION_GAP |

## 4. Tests

### 4.1 Witnesses (`tests/unit/test_parametric_gformula.py`)

| id | check |
| --- | --- |
| W1 | on saturated binary laws (every model saturated, so correctly specified), the estimate with `n_draws` large equals the exact g-formula computed by enumeration, within 4 Monte Carlo SE; static, dynamic, policy, survival, competing and repeated outcomes |
| W2 | an independent numpy enumeration of $\psi(\theta, P_n)$ at the fitted $\hat\theta$ agrees with the simulated estimate within 4 Monte Carlo SE, off a saturated law |
| W3 | the curve's statistical part equals the Gâteaux derivative of the enumerated functional in each observation weight (`1e-5` relative at `n = 200`), on a binary law where enumeration is exact |
| W4 | the Monte Carlo share: at `n_draws = 1` and `n_draws = 200`, the curve's variance minus the enumerated statistical variance equals $\overline{\sigma^2}/m$ within its sampling error |
| W5 | the curve has mean zero (`1e-10` relative) |
| W6 | common random numbers: the contrast's curve is the difference of the level curves, and the contrast's Monte Carlo part is smaller than the sum of the level parts on a positively correlated law |
| W7 | each model's term moves the standard error (nonzero witness per model kind: binary, categorical, Gaussian mean, Gaussian variance, outcome, hazard, natural treatment) |
| W8 | the score-function derivative matches a finite difference of the enumerated functional, within its Monte Carlo error, for each draw kind |
| W9 | `ParametricGFormula` and `SequentialGComputation` agree when the ICE regressions are saturated and the covariate models are saturated (both equal the nonparametric g-formula) |
| W10 | a fixed dose at a continuous node: the estimate equals the closed form on a linear-Gaussian law |

### 4.2 Mutation controls

Each control is a source mutation that must fail at least one witness: drop the score term of one
model kind; flip its sign; drop the Gaussian variance equation; replace the copy mean by $\Phi$
recomputed with fresh draws (loses the Monte Carlo term); simulate covariates in the wrong order
within a node; take node 1 covariates from a model instead of the data; let censoring be simulated.

### 4.3 Status, refusal and surface tests

As X41: the status table, each refusal pinned before any learner, the capability rows, the method
round trip, persistence, the documentation API targets.

## 5. Studies

One registered Python study, `parametric-gformula`, under the RM39b2 contract
(`replication.fit_properties`, `FAILURE_BOUND = 0.01`, `PROPERTY_RULES`, `PROPERTY_WITNESS`,
`failure_bound={side: 0.01}`, rows in `tests/canonical/clause-bindings.csv`).

### 5.1 Laws

Every law is correctly specified for the parametric g-formula by construction: each covariate law
is exactly the main-terms GLM in its full history, and the outcome mean is a main-terms GLM in the
last history. The truth is the exact enumeration (binary laws) or a $10^7$-path simulation of the
true law (Gaussian laws), with its Monte Carlo SE declared below the bias tolerance.

| law | nodes | covariates | outcome | plans |
| --- | --- | --- | --- | --- |
| G1 | 3 | one binary L per node | binary end of study | always, never, a dynamic rule; censoring at each node |
| G2 | 3 | one Gaussian and one binary L per node | continuous end of study | always, never, a known stochastic policy |
| G3 | 4 | one binary L per node | survival risk at 2 and 4, a competing cause | always, never |
| G4 | 3 | one Gaussian L per node, continuous treatment | continuous end of study | an additive shift MTP, a fixed dose (model reliance cell) |

On G1 and G2 the main-terms ICE regressions of `SequentialGComputation` are misspecified (the
integrated outcome regression is not main-terms logistic). A paired cell reads both estimators on
the same draws: it is the witness that the two methods differ, which the roadmap asks the evidence
to show.

### 5.2 Cells

| family | cells | rule |
| --- | --- | --- |
| truth | each law and parameter, at `n` in a ladder of 500, 1,000, 2,000 and 4,000 | bias within the declared tolerance; the standardized bias shrinks with `n` |
| calibration | each law at `n = 2,000`, `n_draws` 10 | SE ratio inside [0.93, 1.07] by the 99% bootstrap interval, coverage consistent with 0.95; R sized for pass probability at least 0.90 (about 2,400 per cell, recomputed in the design test) |
| Monte Carlo accounting | G1 and G2 at `n_draws = 1` | the same calibration rule passes; a paired control with the Monte Carlo term removed under-covers (declared expected red, the witness that the term is needed) |
| misspecification control | G2 with the Gaussian covariate model missing one parent | declared negative control: bias outside tolerance |
| paired ICE contrast | G1 and G2 | the ICE baseline's bias exceeds the parametric g-formula's by a declared margin |
| shared target | G1 to G3: `LTMLE` beside the parametric g-formula on the same draws | both centre on the truth; the paired difference is reported, not gated |

The red-cell reading is declared before the run, in the X41 form: an expected red is a declared
control; any other red is a defect suspect, diagnosed and re-run under a fresh declaration.

### 5.3 Budget

Per fit: about 15 GLM fits and $m n T$ simulated rows. A pilot at the design test fixes the CPU
cost. The estimate before the pilot is under 30 CPU-hours for the whole study, so the cloud runs
it (Python only), saving in parts, after the pre-queue Opus medium design review.

### 5.4 Comparator: `pygformula` (pending, not blocking)

A fixture comparison on one panel per law kind: `pygformula` 1.2.0 with time-interacted model
statements that equal the node-specific models, `sim_trunc=False`, and `n_simul` large. The
comparison is a matching implementation up to the Monte Carlo streams: the gate is
$|\hat\psi_{\text{cleverly}} - \hat\psi_{\text{pyg}}| \le 4 \sqrt{\mathrm{MC}_1^2 + \mathrm{MC}_2^2}$.
It runs in its own venv (`tests/canonical/pygformula/`, with a pinned requirements file), never
in the package extras. It registers through `pending_reference="pygformula"` until it runs. A
`gfoRmula` fixture follows the same route on the local queue if the research read finds a
material difference between the two packages.

## 6. Docs

- `docs/technical-reference/parametric-gformula.md`: the estimator, the curve, the Monte Carlo
  term, the status, refusals, the fixed-dose model reliance, validation tables (STE, prose ledger).
- `docs/user-guide/longitudinal.md` and `methods-learners.md`: the method and when to choose it
  over ICE.
- `docs/technical-reference/method-evidence/parametric-gformula.md`: generated evidence page;
  "Python property evidence, with comparator runs pending" until 5.4 lands.
- Validation grid row; `evidence.md` row; `capabilities.md`; `scope-and-refusals.md`.
- Roadmap: X45 leaves `docs/roadmap.md`; cross-references updated.

## 7. Open questions for the plan review

1. Tilts: accept with the treatment GLM in the stack (proposed), or refuse as X41 does?
2. Pooled-over-time models: out of scope (proposed) or in this row?
3. `n_draws` default: 10 (proposed). The Monte Carlo share is reported per parameter.
4. Points that the research read must confirm: whether `gfoRmula` takes the observed time-0 row
   (as `pygformula` does), resamples units, truncates normal draws, and reads predicted outcome
   means rather than drawn outcomes; whether McGrath et al. state any analytic variance; and the
   Robins (1986) locator.

## 8. Order of work

1. Plan review (Opus medium) and remediation.
2. Core: `gformula.py`, GLM additions, `ParametricGFormula`, W1-W10, mutations (Sonnet 5.5).
3. Method, surfaces, refusals, docs.
4. Implementation review (Opus medium) and remediation.
5. Study design test and pilot, the pre-queue design review (Opus medium), the declared run in the
   cloud, registration.
6. PR once the Python study results are committed; merge on green CI.
7. `pygformula` comparator fixture: follow-up PR.
