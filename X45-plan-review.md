# X45 plan review (plan rev 1, code at `1dd77126`)

**Verdict: revise, then implement.** The estimator, the stacked curve, the Monte Carlo argument
and the eligibility verdict are sound in substance. Three points make the plan inconsistent or
let the code draw from the wrong law: the leave-one-copy-out baseline at `n_draws = 1` (B1), an
exact witness that cannot be exact (B2), and covariate typing (B3). Fix them in the plan before
step 2. The majors are cheap and should go into rev 2.

| severity | count |
| --- | --- |
| blocker | 3 |
| major | 12 |
| minor | 11 |
| nit | 3 |

Sources read first-hand: the plan, `AGENT-BRIEF.md`, roadmap Eligibility and X45, the X41 plan
review, `learners/glm.py`, `longitudinal/baselines.py:363-389`, `estimator.py:236-275, 795-822,
5263-5400`, `longitudinal/data.py:515-545, 1325-1400, 1954-2160`,
`docs/technical-reference/sequential-baselines.md`, `tests/studies/sequential_baselines_properties.py`
(docstring), `docs/technical-reference/longitudinal-tmle.md:215-240`, and `pygformula` 1.2.0
`parametric_gformula/{fit,simulate,histories,parametric_gformula}.py`.

## Verified plan claims

| claim | verdict |
| --- | --- |
| block-diagonal stacked Jacobian | correct. Every model is fitted on observed columns, so no score reads another model's parameter. The Gaussian variance equation is triangular with the mean, and the cross block $-2P_n[wRrx]$ is exactly 0 at the weighted OLS solution on the same rows and weights. The Jacobian is therefore exactly block diagonal in sample (keep the MLE divisor $\sum wR$, see m1) |
| curve $\frac{w_i}{\bar w}(\hat\Phi_i-\hat\psi)+\sum_k D_k^\top M_k^{-1}S_{k,i}$ | correct, signs included. Node-1 covariates and $W$ are carried by the first term; the outer weighted mean by $w_i/\bar w$; censoring by the at-risk mask in each score |
| score-function derivative with a leave-one-copy-out baseline | unbiased for $m\ge 2$: $b_{ij}$ is independent of copy $j$ given the data, and $E[s_{ij}]=0$. Undefined at $m=1$ (B1) |
| 2.4: curve variance = statistical + Monte Carlo variance | correct, and exact to first order by a cleaner route: append each unit's uniforms $U_i$ to $O_i$. Then $(O_i,U_i)$ are iid and $\hat\psi=P_n[\bar f(O,U;\hat\theta)]$ is a two-step estimator whose influence function is $w(\bar f(O,U;\theta_0)-\psi)/\bar w+D^\top M^{-1}S$. $E[\bar f-\Phi\mid O]=0$, so the cross term with $S$ and $\Phi$ vanishes and the variance is $\mathrm{Var}_{\text{stat}}+E[w^2\sigma^2]/(m\bar w^2)$. The same holds for a contrast under common random numbers and for cluster sums |
| linear-remainder screen | correct: no model takes $\hat g$ or $\hat Q$ as a covariate. Wording: the remainder is second order, $O_p(\lVert\hat\theta-\theta\rVert^2)$, not "exactly zero" (n2) |
| natural-extension verdict | sound, with one step to name (M1) |
| `pygformula` time-0 row taken as observed, intervention applied to it (`simulate.py:207-216`) | verified |
| end-of-study reads the predicted mean (`simulate.py:443-447, 473-477`) | verified |
| survival formula with competing events (`simulate.py:455-466`) | verified. $D_t$ precedes $Y_t$: the outcome hazard is fitted on `compevent == 0` rows (`fit.py`, `fit_outcome_model`) |
| `n_simul != n` resamples ids (`parametric_gformula.py:548-551`); `sim_trunc=True` default (264) | verified |
| covariate models fitted on `time > 0` rows only (`fit.py`, `sub_data = obs_data[obs_data[time_name] > 0]`) | verified; matches node-specific models at nodes 2..T |
| "time-interacted model statements equal the node-specific models" (5.4) | **false as stated** (M10) |
| `GLM(family="auto")`: "a real column Gaussian, more integer labels multinomial" (1.1) | **false for the panel** (B3) |

## Findings

### B1. blocker: the derivative and the Monte Carlo share are undefined at `n_draws = 1`

The leave-one-copy-out baseline needs $m\ge 2$. The plan runs W4 and the study's Monte Carlo
accounting cells at `n_draws = 1`. The per-unit $\sigma_i^2$ for the reported Monte Carlo share is
not estimable from one copy either.

Remedy: compute every $D_k$ on its own simulation stream, independent of the copies that give
$\hat\Phi_i$, with a fixed size `n_derivative_draws` (for example $\max(m, 10)$ copies per unit)
and its own seed offset. Then $D_k$ is defined at every `n_draws`, its Monte Carlo error is
independent of $\hat\psi$'s, and the baseline can stay leave-one-copy-out within that stream. A
cross-unit baseline (the regimen's overall copy mean) is an acceptable alternative. At $m=1$,
report the Monte Carlo share from the derivative stream's within-unit variance, or report it as
not estimated. State the choice in 2.3 and 2.4.

### B2. blocker: W3 cannot pass at `1e-5` with a simulated $D_k$

W3 compares the curve's statistical part with the Gâteaux derivative of the enumerated functional
at `1e-5` relative. The implementation's $\hat D_k$ carries Monte Carlo error of relative size
$(nm)^{-1/2}$, about 2% at $n=200$, $m=10$. As written W3 either always fails or tests an
unstated exact path. The exact checks of $S_k$, $M_k$, weights and the outer mean then do not
exist. W7 ("the term moves the SE") is not a correctness check.

Remedy: split the witnesses.

| id | check | tolerance |
| --- | --- | --- |
| W3a | an internal hook takes $D_k$ by exact enumeration (binary and categorical), or by Gauss-Hermite quadrature (one or two Gaussian nodes). The resulting curve equals the Gâteaux derivative in each observation weight, with non-uniform weights and a cluster variant | `1e-6` relative, `n = 200` |
| W3b | the production $\hat D_k$ against the exact $D_k$ of W3a, per draw kind (binary, categorical, Gaussian mean, Gaussian variance, natural treatment, tilt) and per pathwise kind (outcome, hazard, competing hazard) | 4 Monte Carlo SE, with the SE from replicate streams |
| W7 | replace with W3a/W3b coverage of each kind; drop "moves the SE" |  |

The Gaussian rows need a law where $f$ is nonlinear in the draw (M9).

### B3. blocker: covariate typing draws from the wrong law without an error

The panel stores every covariate as float (`data.py:1371`). Shipped `GLM._resolve_family`
(`glm.py:230-243`) maps a float target inside $[0,1]$ to `binomial` and every other float target
to `gaussian`. So a proportion covariate would be drawn as Bernoulli, and a categorical covariate
coded 0, 1, 2 would be drawn as Gaussian. A one-hot categorical would be modelled as independent
binaries and could draw two levels at once. The history (`covariate_history`, `data.py:1954-1969`)
enters a categorical column as one ordinal code. `docs/architecture-invariants.md:69-81` rejects
that coding for arms as an undeclared model choice.

Remedy: add `covariate_types=` (`binary`, `categorical`, `normal`), mapped per column or per
column group. A group of one-hot columns becomes one categorical variable. Infer only `binary`
(exactly two observed values). Refuse any other undeclared column, before any learner, with a
RM42a code. Fit each column with an explicit `GLM(family=...)`. Expand a categorical covariate to
drop-first indicators in every later design, with a nonzero witness: a law that is non-monotone in
the code. Record the types and the declared within-node order on the result.

### M1. major: the eligibility record omits the simulated-estimator step

The draws are taken at $\hat\theta$. For a binary draw $L=1\{U<p_\theta\}$, so $\bar f(O,U;\theta)$
is not differentiable in $\theta$. "Variance of a conditional mean" does not carry
$P_n\bar f(\hat\theta)-P\bar f(\theta_0)$. The standard argument is stochastic equicontinuity over
a VC class, with $L_2$ continuity in $\theta$, then the derivative of the expectation, which is the
score-function $D$. Sources: Pakes and Pollard (1989), *Econometrica* 57(5), and Newey and McFadden
(1994), *Handbook of Econometrics* IV, Section 7. Read before citing them. This is a standard
result, so the verdict stands.

Remedy: add the row "simulated estimating equation: $(O_i,U_i)$ iid, non-smooth in $\theta$, VC
class" to 2.5, with the augmented-data influence function above as 2.4's derivation. Require draws
by inverse CDF of fixed uniforms (M2). Rejection sampling or a stream whose consumption depends on
$\theta$ breaks the VC argument and common random numbers.

### M2. major: specify the random numbers as a counter indexed by (unit, copy, node, column)

A single sequential stream loses common random numbers when regimens consume different numbers
of draws: an MTP or stochastic node draws treatment, a static node does not. That makes W6 fail.
It also breaks the exact repeated-outcome reduction that
`tests/unit/test_repeated_outcome_subclasses.py` requires of every `_SequentialEstimator` subclass
(M5).

Remedy: draw $U_{i,j,t,c}$ from a counter-based generator (for example
`np.random.Philox` keyed by seed, with the counter at (unit, copy, node, column)). Use a separate
column index for the natural-treatment and policy draws. Make every draw an inverse CDF of its
$U$: Bernoulli threshold, categorical cumulative, Gaussian `ndtri`. Pin regimen invariance with a
witness: two plans that agree before node $t$ give bitwise-identical paths before $t$.

### M3. major: an MTP takes the observed $A_1$ at node 1

At node 1 the history is observed, so the natural value is the observed $A_1$. `pygformula`
applies the intervention to the observed time-0 row (`simulate.py:207-216`), and `lmtp` and
`LTMLE` do the same. A draw from $\hat g_1$ adds model reliance and Monte Carlo error, and the
target no longer matches the comparator.

Remedy: draw the natural treatment from $\hat g_t$ for $t\ge 2$ only. $\theta_{A,1}$ leaves the
stack for an MTP. Add a mutation (draw at node 1) killed by W2 on a law where $\hat g_1$ is
misspecified, or by an exact check against the observed $A_1$.

### M4. major (open question 1): accept the odds tilt, and give it evidence

Accepting the tilt is the best theoretical option. The intervention law
$q_\theta(a\mid h)=\delta g_\theta/(\delta g_\theta+1-g_\theta)$ is smooth in $\theta_A$. The chain
rule through the stacked treatment GLM supplies the mechanism term that `BASELINE_TILT_REFUSAL`
cites (Kennedy 2019, Theorem 2), restricted to the parametric model. X41 refused because ICE has no
treatment model in its stack. Here the treatment model is in the stack.

Required with acceptance:

| item | content |
| --- | --- |
| derivative | the score is $\partial_\theta\log q_\theta(A\mid H)$ of the *tilted* draw, not $\partial_\theta\log g_\theta$. Add the mutation "use the score of $g$" |
| status read set | the treatment model joins the set that decides `influence_curve` (1.2 lists MTP only) |
| scope | odds tilt only. Refuse the risk-ratio tilt (`lmtp::ipsi`) with a code, unless it receives the same treatment |
| node 1 | the tilt draws at node 1 too, because $q$ reads $g_1$. $\theta_{A,1}$ stays in the stack |
| evidence | a calibration label on G1 (tilt $\delta=2$) and W3a/W3b rows. Shared target: `IPSI` on the same draws, reported |

### M5. major: repeated outcomes have no evidence and depend on M2

X71 is still open, and it requires a registered property study for the baselines' repeated
outcomes. The plan ships `Repeated` with no study cell. `test_repeated_outcome_subclasses.py`
fits every concrete `_SequentialEstimator` subclass on a repeated outcome. Each subclass must
either refuse or equal the end-of-study fit of the truncated panel exactly. That is reachable
only with M2's counter-indexed draws.

Remedy: either (a) refuse through `refuse_repeated_outcome` in X45 and add the parametric g-formula
to X71, or (b) keep the capability and add `parametric_gformula` to `REPEATED_OUTCOME_KINDS`. For
(b), pass the exact reduction test, and add a repeated-outcome calibration label (G1 variant). The
review prefers (a), which keeps the row's scope.

### M6. major: state the competing-risk parametrization

cleverly's causes are mutually exclusive codes per node (`data.py:1104`, `_event_causes`). The
plan's formula is `pygformula`'s sequential form: $d_t$ first, then $h_t$ fitted on rows with no
competing event at $t$. A multinomial over event codes at each node is a different parametric
model, so a law can be correctly specified for one form and not for the other. With more than one
competing cause the sequential form also depends on the cause order.

Remedy: choose one form and write it in 2.2. The reviewer recommends a baseline-category
multinomial over {none, cause 1, ...}. It has no order dependence and uses the shipped multinomial
`GLM`. Generate G3 from the chosen form. The `pygformula` comparator then needs a G3 variant with
one cause, generated from the sequential form, and run in that form (an option, or a test-only
path). State the fit rows: at risk, uncensored, event-free before the node. Every covariate model in
a survival panel fits on at-risk rows only. Name the formula "discrete-time cumulative incidence",
not Aalen-Johansen (n1).

### M7. major: refuse aliased extrapolation on the simulated histories

X41 refuses a regimen whose GLM would predict through an aliased column
(`baselines.py:363-389`, `_refuse_aliased_extrapolation`). The simulation evaluates every
covariate, outcome and hazard model on simulated designs that the fit rows never contained, such as
an always-treat path. Without the same check, the code silently assumes no effect for that
column.

Remedy: run `GLM.outside_span` on every simulated design row of every model and plan. Refuse with
the X41 message pattern. Add a witness: a law with a column that is constant on the fit rows and
varies under the plan.

### M8. major: the paired ICE contrast may have nothing to measure

A mixture of logistic curves over a few binary variables is often close to logistic. In G1 under a
static plan, $Q_1$ is a function of $(W, L_1)$. Main-terms ICE then misses only the interaction
degrees of freedom, and its limiting bias can lie far inside the tolerance. The same concern applies
to G2 unless the binary $L$ depends on the Gaussian $L$ through a strong slope and enters $Y$ with a
large coefficient.

Remedy: compute the main-terms ICE limit in the design test, by an ICE fit on $n=10^6$ or by
exact projection. Size the declared margin and gate the cell only where the predictive power is at
least 0.95 (the X41 `GATED_DIRECTIONS` reading). Specify $W$ (a continuous $W$ helps), and the
treatment and censoring laws as main-terms logistic in `history_design`. The `LTMLE` shared-target
cell is double robust only through $g$ when ICE is misspecified, so $g$ must be correct.

### M9. major: per-term evidence in the study, and rule sets reused from X41

| issue | remedy |
| --- | --- |
| on a linear-Gaussian law every Gaussian-variance $D$ term is 0 ($f$ is linear in the draw). G4 therefore cannot see $\sigma^2$ terms, and its MTP sees no $\sigma_A^2$ term | in the design test, list each term kind with its share of the SE at the calibration size. Every kind must reach a stated share (for example at least 3%) in some calibration label, or it is evidenced by W3a/W3b only and the docs say so. G2 carries it through the binary $L$ after the Gaussian $L$ |
| "standardized bias shrinks with $n$": a correctly specified parametric plug-in has $O(1/n)$ bias, so the rule reads noise | use X41's rules: `bias_equivalent` (99% interval inside 0.25 SD) on calibration cells, and the shared ladder rule at 2,000, 4,000 and 8,000 |
| ladder from $n=500$ | compute the MLE-existence probability of every GLM (separation, empty cells, censoring) per rung (X41 B1). Start the ladder where it is at least 0.999 |
| Monte Carlo control "with the term removed" | define it as the curve with $\hat\Phi_i$ replaced by $\Phi_i$ from an independent $m'=500$ stream, while $\hat\psi$ stays at $m=1$. Predict its SE ratio in the design test. Gate it as a predicted-direction cell at a predictive power of at least 0.95. Otherwise report it |
| fixed-dose cell (G4) | no rule is stated. Make it a calibration label (the closed form is the truth). Add an optional reported cell on a law with a quadratic dose effect, fitted main-terms, to show extrapolation bias |
| derived instrument controls | carry X41's shrunken-SE and added-noise controls per calibration label |
| truth for G2 | replace the $10^7$-path truth with Gauss-Hermite quadrature over the Gaussian nodes, or declare the truth's Monte Carlo SE at no more than 5% of the bias tolerance. G4 uses the closed form |

### M10. major: the `pygformula` comparator cannot be built as planned

| obstacle | locator | consequence |
| --- | --- | --- |
| covariate model terms are parsed by `split(' + ')` and indexed as columns before the fit | `fit.py:132-135`: `predictors = covmodels[k].split('~')[1].strip().split(' + ')`, then `fit_data[all_vars].dropna()` | an interaction term such as `C(t):lag1_L` raises `KeyError`. Only bare columns and `C(col)` work |
| the competing-event model is evaluated on indexed columns | `simulate.py:406-407`: `params_D = re.split('[~\|\+]', ...)`, `new_df[params_D]` | the competing model must be main terms in bare columns |
| one residual SD per Gaussian covariate, pooled over time | `fit.py` normal branch: `rmse` over all `time > 0` rows | node-specific $\hat\sigma_t$ cannot be reproduced. The estimates differ beyond Monte Carlo error |
| natural-value interventions | treatment must appear in `covnames` with its own model | the MTP fixture has to declare it |

Remedy: build the comparator on node-specific product columns produced by `custom_histvars` and
`custom_histories`. These run after each draw and after the intervention (`simulate.py`). The
alternative is a $T=2$ fixture for the covariate laws: one simulated node, so pooled equals
node-specific, and $\hat\sigma$ matches. Keep survival at $T\ge 3$ with time-interacted *outcome*
statements, which `fit_outcome_model` passes to `smf.glm` unparsed. Use one competing cause in
the sequential form (M6). Gate the coefficients first: statsmodels against `GLM` per model at
`rtol=1e-6`. Then gate the estimate with $\mathrm{MC}_2$ from at least 20 seeds at `n_simul = n`
(no resampling). The comparator stays pending and not blocking.

### M11. major: the mutation list has an ill-posed control and gaps

"Replace the copy mean by $\Phi$ recomputed with fresh draws" does not remove the Monte Carlo
term. Fresh draws carry the same $\sigma^2/m$, so W4 cannot fail. Only W5's centring would trip.
Replace it with "use the exact $\Phi_i$ (enumerated) in the curve", which W4 kills.

Add the mutations below and name the witness that kills each one. For a sign, mask or term that can
vanish at the truth, the witness must use a nonzero law.

| mutation | killer |
| --- | --- |
| baseline includes the copy's own $f$ (bias $D/m$) | W3b at $m=2$ |
| Gaussian score without $1/\sigma^2$ in $D$ (`GLM.score_contributions` gaussian is unscaled $x(y-\mu)$) | W3b Gaussian |
| pathwise derivative through the inverse CDF added to the score term (double count) | W3b |
| weights dropped from one model's score, or from the outer mean | W3a with non-uniform weights |
| unit instead of cluster sums | W3a cluster variant |
| $(1-d_t)$ factor dropped | W1/W3a on G3-type law with nonzero competing hazard |
| dynamic or stochastic rule read on the observed, not the simulated, history | W1 dynamic at $t\ge2$ |
| per-regimen streams (no common random numbers) | M2 regimen-invariance witness, W6 |
| covariate model fitted on not-at-risk rows (survival) | W1 survival |
| within-node order swapped consistently (fit and draw) | W2 on a non-saturated law where orders differ; invisible on saturated laws |
| node-1 covariates simulated | W2 (W1 on a saturated law cannot see it) |
| MTP draw at node 1; tilt score of $g$ | M3, M4 |

### M12. major: fixed dose (1.3): accept, and make the reliance visible and conditional

Under the parametric model the target is a smooth function of $\theta$, so the delta method holds.
The Eligibility failure example concerns the nonparametric model only, so accepting is correct.
The difference from discrete plans is identification: a point dose has zero observed probability,
so the target exists only through the model's extrapolation.

| item | remedy |
| --- | --- |
| support diagnostic | a marginal window share does not measure conditional support. Report, per node, the share of simulated histories where the dose lies more than 2 fitted SD from the natural-treatment mean, $\lvert d-\hat\mu_A(h)\rvert/\hat\sigma_A$. Keep the marginal window share beside it |
| visibility | a summary line and a `model_reliance` field on the result, always present for a fixed continuous dose. Do not rely on docs alone |
| treatment model | a fixed dose fits $\hat g$ for this diagnostic only. It does not enter the stack |
| W10 | add the closed-form delta-method SE on the linear-Gaussian law |

## Minor

- **m1.** The Gaussian variance equation must use the MLE divisor $\sum wR$, on the same rows and
  weights as the mean, so that the cross block is exactly 0 and W3a is exact. The draw SD is the
  same $\hat\sigma$ (it matches `pygformula`'s `rmse`).
- **m2.** Define the diagnostic curve under `adaptive_baseline_plugin` (the stacked curve with
  each non-GLM block dropped, or none). For a non-GLM continuous covariate, the in-sample residual
  variance of a flexible learner is biased down. Use out-of-fold residuals, or refuse.
- **m3.** Screened columns (`data.py:1376-1395`): state that a column the screen dropped is
  neither modelled nor simulated, and that no later design reads it.
- **m4.** Open question 2: pooled-over-time models may stay out of scope. They are a model
  restriction with the same theory: a stacked GLM on long rows, with unit-summed scores. Node-specific models
  with full history fit X39's 3 to 5 decisions. File a follow-up roadmap row ("pooled g-formula
  models with history summaries") in the same PR.
- **m5.** Open question 3: keep `n_draws = 10`, but also report the Monte Carlo share in
  `summary()` and warn above a declared share (for example 10%). State the memory cost
  ($n\,m\,T\,p$ floats), and process units in chunks.
- **m6.** Covariate order: docs state that within-node orders define non-nested parametric
  models, so at most one order is correctly specified in general.
- **m7.** Positivity: docs state that the estimate exists without positivity (it extrapolates)
  and point to the mechanism diagnostics, as X41 does.
- **m8.** W9: on saturated laws both the parametric g-formula functional (enumerated at
  $\hat\theta$) and `SequentialGComputation` equal the nonparametric plug-in. Their statistical
  curves both equal the efficient influence curve. Gate both at `1e-8`, not only the simulated
  point within Monte Carlo error.
- **m9.** Sources: McGrath et al. (2020), `gfoRmula` and the Robins (1986) locator are unread.
  The evidence page must not cite them until they are read (brief: never cite unread material).
  Check against `gfoRmula` whether it pools $\sigma$ and whether it takes the observed time-0
  treatment as the natural value.
- **m10.** Budget: measure the per-fit time of NICE, ICE and `LTMLE` with GLM learners at
  $n=2{,}000$ in the pilot. The paired `LTMLE` and ICE fits may dominate the cost. Give a wall-clock
  figure on 4 vCPU, and save in parts.
- **m11.** The status table in 1.2 omits the tilt treatment model (M4) and the case "no GLM
  for a declared categorical" (B3).

## Nit

- **n1.** "Aalen-Johansen" means the discrete-time cumulative incidence g-formula here (M6).
- **n2.** 2.5: write "second order in $\hat\theta-\theta$", not "exactly zero".
- **n3.** 2.4: "`n_draws` raises it down" should read "a larger `n_draws` lowers it".

## Answers to the open questions

| question | answer |
| --- | --- |
| 1 tilts | accept the odds tilt with the treatment GLM in the stack and the score of $q$; refuse the risk-ratio tilt; add a study label (M4) |
| 2 pooled models | out of scope is acceptable; file a follow-up row (m4) |
| 3 `n_draws` | 10, with the share in the summary and a warning (m5) |
| 4 research read | as listed, plus $\sigma$ pooling and the time-0 natural value in `gfoRmula` (m9) |
