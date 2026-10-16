# X45 plan: parametric forward-simulation g-formula (rev 2.1)

Row: roadmap X45, milestone B5, readiness "source audit". Dependency X41 (merged #309, main
1dd77126). Owner: cloud session 0ivfrf, branch `claude/project-thread-0ivfrf` in both repos.

Roadmap text (`docs/roadmap.md:636-646`): "The NICE Monte Carlo g-formula models and simulates
covariate trajectories. It differs from backward sequential regression. McGrath et al. (2020),
*Patterns*, describe `gfoRmula`, and `pygformula` implements it in Python. Keep it as an optional
integration. Compare a shared target under correctly specified laws, and account for the
simulation error. A model-based fixed continuous path states its model reliance and its
extrapolation assumptions. Acceptance: a registered study on a shared target, with the Monte Carlo
error declared."

## Rev 2: plan review remediated (2026-10-15)

`X45-plan-review.md` (Opus medium): 3 blockers, 12 majors, 11 minors, 3 nits. All adopted. Rev 1
is kept as `_x45_plan_rev1.md`. This section **overrides** any rev 1 text below that it
contradicts; the implementer reads it first. Open questions: tilts accepted (M4), pooled models
out of scope with follow-up row X73 claimed in TRACKER (m4), `n_draws = 10` with a summary share
and a warning (m5). Repeated outcomes are refused in X45 and folded into X71 (M5 option a).

### R2.1 Random numbers and draws (B1, M1, M2)

| item | rule |
| --- | --- |
| generator | counter-based: `np.random.Philox` keyed by the fit's simulation seed; the uniform $U_{i,j,t,c}$ is a pure function of (stream, unit, copy, node, column). Column indices are fixed per panel; the natural-treatment and policy draws take their own column indices |
| draws | inverse CDF only: Bernoulli $1\{U < p\}$, categorical cumulative sums, Gaussian $\mu + \sigma\,\Phi^{-1}(U)$. No rejection sampling, nothing whose consumption depends on $\theta$ |
| streams | stream 0 gives the `n_draws` copies behind $\hat\Phi_i$. Stream 1 gives `n_derivative_draws` copies (default $\max(m, 10)$, at least 2) for every $D_k$; the score-function baseline is leave-one-copy-out within stream 1. So $D_k$ is defined at every `n_draws`, and its error is independent of $\hat\psi$'s |
| Monte Carlo share | $\sigma_i^2$ estimated from stream 1's within-unit variance of $f$ (valid at `n_draws = 1`); share $= \overline{w^2\sigma^2}/(m\,\bar w^2) / \widehat{\mathrm{Var}}(\mathrm{IF})$ per parameter, in `summary()` and on the result; `MonteCarloWarning` above 10% |
| common random numbers | every regimen reads the same uniforms. Witness: two plans equal before node $t$ give bitwise-identical paths before $t$ |
| memory | $n\,m\,T\,p$ floats; units processed in chunks |

### R2.2 Covariate typing (B3, m3, m6)

`covariate_types=` maps a column, or a tuple of one-hot columns, to `"binary"`, `"categorical"` or
`"normal"`. Only `binary` is inferred (exactly two observed values, coded 0/1). Any other
undeclared time-varying column at nodes 2..T is refused before any learner (RM42a code
`INVALID_REQUEST`; message names `covariate_types=`). Each column is fitted with an explicit
`GLM(family=...)`. A categorical covariate enters every later design as drop-first indicators,
with a witness on a law non-monotone in the code. A one-hot group is one categorical variable,
drawn once. A screened (dropped) column is neither modelled nor simulated, and no design reads it.
The declared types and the within-node order are recorded on the result. Docs state that within-
node orders define non-nested models, so at most one order is correctly specified in general.

### R2.3 Theory corrections (M1, M3, M4, M6, M12, m1, n1-n3)

| item | rule |
| --- | --- |
| 2.4 derivation | augment $O_i$ with its uniforms $U_i$. $(O_i, U_i)$ are iid; $\hat\psi = P_n[\bar f(O,U;\hat\theta)]$ is a two-step estimator with influence function $w(\bar f(O,U;\theta_0) - \psi)/\bar w + D^\top M^{-1} S$. $E[\bar f - \Phi \mid O] = 0$, so the variance is $\mathrm{Var}_{\text{stat}} + E[w^2\sigma^2]/(m\bar w^2)$, for contrasts under common random numbers and for cluster sums too |
| 2.5 new row | simulated estimating equation: $\bar f(O,U;\theta)$ is not smooth in $\theta$ (a binary draw is $1\{U < p_\theta\}$); stochastic equicontinuity over a VC class with $L_2$ continuity in $\theta$, then the derivative of the expectation, which is the score-function $D$. Pakes and Pollard (1989), *Econometrica* 57(5); Newey and McFadden (1994), *Handbook of Econometrics* IV, Section 7. Both go to the research session; not cited until read. Verdict unchanged: natural extension |
| linear remainder | second order in $\hat\theta - \theta$ (not "exactly zero") |
| Gaussian variance | the MLE divisor $\sum wR$ on the mean's rows and weights, so the cross block is exactly zero; the draw SD is the same $\hat\sigma$ |
| MTP | node 1 takes the observed $A_1$ as the natural value (as `pygformula`, `lmtp`, `LTMLE`); the natural treatment is drawn from $\hat g_t$ for $t \ge 2$ only; $\theta_{A,1}$ is not in the stack |
| odds tilt | accepted. Draw from $q_\theta = \delta g_\theta / (\delta g_\theta + 1 - g_\theta)$ at every node including node 1; $D$ uses the score $\partial_\theta \log q_\theta(A \mid H)$ of the tilted draw; the treatment GLM joins the stack and the status read set. Binary nodes only, as `IPSI`. The risk-ratio tilt is refused with a code |
| competing risks | a baseline-category multinomial `GLM` over event codes {none, cause 1, ...} at each node, fitted on rows at risk, uncensored and event-free before the node; risk is the discrete-time cumulative incidence $F_j(k) = \sum_{t \le k} S(t-1)\, h_{jt}$. One cause is the binomial special case. Every covariate model in a survival panel fits on at-risk rows only |
| fixed continuous dose | accepted. `model_reliance` field on the result and a summary line, always present for a fixed dose. Support diagnostic per node: the share of simulated histories with $\lvert d - \hat\mu_A(h)\rvert / \hat\sigma_A > 2$, and the marginal window share beside it. $\hat g$ is fitted for the diagnostic only, not stacked |
| repeated outcomes | refused (`refuse_repeated_outcome`), and X71 gains the parametric g-formula (roadmap edit in this PR) |
| aliased extrapolation | `GLM.outside_span` on every simulated design row of every model and plan; refuse with the X41 message pattern; witness: a column constant on the fit rows that varies under the plan |
| non-GLM learners | `adaptive_baseline_plugin`; the diagnostic curve is the stacked curve with each non-GLM block dropped. A non-GLM learner for a `normal` covariate is refused (its in-sample residual variance is biased down) |
| positivity | docs: the estimate exists without positivity (it extrapolates); point to the mechanism diagnostics |

### R2.4 Status (m11)

The set that decides `influence_curve` is: every covariate model, the outcome model, every hazard
model, and the treatment model of an MTP (nodes $\ge 2$) or a tilt (every tilt node). A
categorical covariate always fits a multinomial `GLM` (a non-GLM learner for it gives the plugin
status).

### R2.5 Witnesses and mutations (B2, M11, m8, M12)

| id | check | tolerance |
| --- | --- | --- |
| W1 | saturated binary laws: estimate (large `n_draws`) equals the exact g-formula; static, dynamic at $t \ge 2$ on the simulated history, policy, tilt, survival, competing | 4 Monte Carlo SE |
| W2 | non-saturated laws: estimate equals the enumerated (or Gauss-Hermite) $\psi(\hat\theta, P_n)$; node-1 covariates observed; order-dependent law | 4 Monte Carlo SE |
| W3a | an internal hook computes $D_k$ exactly (enumeration; Gauss-Hermite for one or two Gaussian nodes); the curve equals the Gâteaux derivative in each observation weight, non-uniform weights, and a cluster variant | `1e-6` relative, `n = 200` |
| W3b | production $\hat D_k$ against the exact $D_k$, per draw kind (binary, categorical, Gaussian mean, Gaussian variance, natural treatment, tilt) and per pathwise kind (outcome, hazard, competing hazard), on laws where $f$ is nonlinear in the draw | 4 Monte Carlo SE from replicate streams |
| W4 | at `n_draws` 1 and 200: curve variance minus the exact statistical variance equals $\overline{w^2\sigma^2}/(m\bar w^2)$ | within its sampling error |
| W5 | the curve has mean zero | `1e-10` relative |
| W6 | common random numbers: contrast curve is the difference of level curves; regimen-invariance witness | exact |
| W8 | (folded into W3b) |  |
| W9 | saturated laws: the enumerated functional at $\hat\theta$ and `SequentialGComputation` both equal the nonparametric plug-in, and both statistical curves equal the efficient influence curve | `1e-8` |
| W10 | fixed dose on a linear-Gaussian law: estimate and delta-method SE equal the closed form | 4 Monte Carlo SE; SE `1e-6` |
| W11 | aliased extrapolation refused; categorical non-monotone law; typing refusal | exact |

| mutation | killer |
| --- | --- |
| drop one model kind's score term; flip its sign | W3a |
| drop the Gaussian variance equation | W3a (law nonlinear in the Gaussian draw) |
| use the exact $\Phi_i$ in the curve (removes the Monte Carlo term) | W4 |
| baseline includes the copy's own $f$ | W3b at stream size 2 |
| Gaussian score without $1/\sigma^2$ in $D$ | W3b Gaussian |
| pathwise derivative through the inverse CDF added to the score term | W3b |
| weights dropped from one score, or from the outer mean | W3a, non-uniform weights |
| unit instead of cluster sums | W3a cluster variant |
| the $(1 - \sum_j h_j)$ survival factor dropped | W1 competing |
| rule or policy read on the observed history | W1 dynamic at $t \ge 2$ |
| per-regimen streams | W6 |
| survival covariate model fitted on rows past the event | W1 survival |
| within-node order swapped in fit and draw | W2 order-dependent law |
| node-1 covariates simulated | W2 |
| covariates simulated in the wrong order (fit order kept) | W2 |
| simulated censoring | W1 censored law |
| MTP draws $A_1$ | W2 (misspecified $\hat g_1$) |
| tilt uses the score of $g$ | W3b tilt |

### R2.6 Study (M8, M9, m10)

- Rules from X41: `bias_equivalent` (99% interval inside 0.25 SD) on calibration labels; the
  shared ladder rule at $n$ = 2,000, 4,000, 8,000; the ladder starts where every GLM's MLE
  existence probability is at least 0.999 (design test); predicted-direction cells gated only at
  predictive power at least 0.95, reported otherwise; X41's shrunken-SE and added-noise controls
  per calibration label; R sized for pass probability at least 0.90.
- Term evidence: the design test lists each $D$ term kind with its SE share at the calibration
  size. Each kind reaches at least 3% in some calibration label, or the docs say it is evidenced
  by W3a/W3b only. G2 makes $f$ nonlinear in the Gaussian draw (a binary $L$ after the Gaussian
  $L$, with a strong slope).
- Laws: specify $W$ (continuous), and treatment and censoring as main-terms logistic in the
  history design (so `LTMLE`'s shared-target cell is consistent through $g$). G3 is generated from
  the multinomial event form. Truth: enumeration (binary laws), Gauss-Hermite quadrature (G2),
  closed form (G4).
- Labels: G1 static and dynamic; G1 tilt $\delta = 2$ (shared target: `IPSI` on the same draws,
  reported); G2 static and policy; G3 survival and competing; G4 MTP; G4 fixed dose (calibration;
  closed-form truth); a reported quadratic-dose law fitted main-terms (extrapolation bias,
  reported only).
- Monte Carlo control: at `n_draws = 1`, the curve with $\hat\Phi_i$ replaced by $\Phi_i$ from an
  independent $m' = 500$ stream while $\hat\psi$ stays at $m = 1$. Its SE ratio is predicted in
  the design test; gated as a direction only at power at least 0.95.
- Paired ICE contrast: the design test computes the main-terms ICE limit (ICE fit at $n = 10^6$
  or exact projection); the cell is gated only where its predictive power is at least 0.95.
- Budget: the pilot measures per-fit time of NICE, ICE and `LTMLE` at $n$ = 2,000 and gives a
  4 vCPU wall-clock figure; parts saved as for X41.

### R2.7 Comparator (M10)

`pygformula` cannot express node-specific covariate models (bare-column parsing at `fit.py:132-135`,
pooled residual SD, bare-column competing model at `simulate.py:406-407`). Fixtures: $T = 2$ for
the covariate laws (one simulated node, so pooled equals node-specific and $\hat\sigma$ matches);
survival at $T \ge 3$ with time-interacted *outcome* statements; one competing cause in the
sequential form, generated and fitted in that form through a test-only path. Gate coefficients
first (statsmodels against `GLM`, `rtol=1e-6`), then the estimate with Monte Carlo SE from at least
20 seeds at `n_simul = n`. Pending, not blocking.

### R2.8 Sources (m9; rev 2.1: read, see X45-sources.md)

McGrath et al. (2020), `gfoRmula` (including whether it pools $\sigma$ and takes the observed
time-0 treatment as the natural value), Robins (1986), Pakes and Pollard (1989), Newey and
McFadden (1994) section 7. Requested from the research session; nothing is cited until read.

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
