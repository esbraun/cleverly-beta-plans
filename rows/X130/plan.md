# X130 Learner-assessment tools: plan

Rev 1, 2026-11-29

Code is cited at cleverly-tmle main `69f2ff1e` (merge of #921). Sources are in `sources.md`
(cloud reads) and `sources-local.md` (local reads, plans #1089). Two requested sources could not
be read anywhere; the plan designs around them and says where.

Eric chose Path B with B2 for X129 (`guide/decisions.md`, 2026-11-29): no support row or study
certifies a nuisance learner. Users pick their own learners, and the library gives them tools to
judge those learners on their own data or on a synthetic or semi-synthetic copy of it. Eric added:
consider what tools users need to assess validity adequately, and run them on the user's data or
on a synthetic or semi-synthetic copy. This row builds those tools. The X129 assessment, section 4,
is its scope; this plan settles the design forks it left open. Estimators stay TMLE: the tools
assess the user's TMLE fit, and add no estimator.

## 0. Sources read

| source | locator | what it gives |
| --- | --- | --- |
| [1] Schuler et al. 2017, synth-validation (arXiv v1) | sec. 3.1, eqs. 4 to 7, sec. 3.1.1, 3.2, 6.1.1 | data-anchored laws with a set effect; residual bootstrap noise; generator class biases the selection |
| [2] Athey, Imbens, Metzger, Munro (arXiv v3; *J. Econometrics* 240(2) 2024, published numbering not verified, cite arXiv v3) | sec. 2.1, 2.6, 3.1, 3.3, 5 | the bootstrap's duplicates break overlap; critique of homoscedastic residual noise; population truth from a large draw; robustness across generators |
| [3] Neal, Huang, Raghupathi 2020, RealCause (arXiv v2) | sec. 4 (architecture, knobs), sec. 5, Tables 1 to 2 | per-arm outcome heads; overlap and effect knobs; two-sample tests of realism, with a weak baseline to show power |
| [4] Parikh et al. 2022, Credence (PMLR 162) | sec. 2.1 eq. 1, 2.2, 3, 4 | user-set CATE `f(x)`; a suite of laws rather than one |
| [5] Cai and van der Laan 2020 (arXiv v2) | abstract, sec. 1 | the refit bootstrap of a TMLE has a theorem for HAL, a Donsker class, and none for a general learner |
| [6] Lopez-Paz and Oquab 2017, C2ST (ICLR) | sec. 3, 3.1, Thm. 1 | classifier two-sample test; held-out accuracy is `N(1/2, 1/(4 n_te))` under the null |
| [7] Politis and Romano 1994, *Ann. Statist.* 22(4) (published) | Thm. 2.1 pp. 2033-2034, Remark 2.1 p. 2035, Cor. 2.1 p. 2037, sec. 2.4 | subsampling is valid given a limit law at a known rate with `b -> inf`, `b/n -> 0`; `b` of order `n` does not work in general; random subsamples suffice |
| [8] Bertail, Politis, Romano 1999 | not read (closed) | not used: the ladder computes no rate estimate |
| [9] De Angelis and Young 1992, *Int. Statist. Rev.* 60(1) (published); Silverman and Young 1987 and Silverman 1986 not read | sec. 2 eq. 2.4 to 2.5 pp. 46-48, sec. 3 p. 49 | smoothing a bootstrap gains only at second order for smooth functionals, sometimes at first order for local ones; not a source for the plan's reason to smooth, which is stated as the plan's own (section 2.1) |
| [10] Gneiting, Balabdaoui, Raftery 2007, *JRSSB* 69(2) (published) | Def. 1(a), sec. 3.1, Thm. 2 | the PIT is uniform iff the forecast is probabilistically calibrated; uniformity is necessary, not sufficient; checked on held-out rows (Part B) |
| [11] Franklin et al. 2014, *CSDA* 72 (author manuscript, PMC3935334) | sec. 2 to 2.6, 4 | the plasmode keeps covariates and exposure, simulates outcomes with a set effect; conclusions are specific to the source cohort |

## 1. Scope

### What a user can and cannot learn about a learner

The interval of a TMLE fit is valid when the nuisance fits meet the rate condition (a product of
`L2` errors of order `o_P(n^{-1/2})`) and, for an in-sample fit, a Donsker condition. Neither can
be verified from one data set: both are statements about repeated sampling from an unknown law.
What one data set can support is evidence of three kinds, and the tools are organized by them.

1. **Simulation from a law like the data** (tool 1). Coverage, bias and the standard-error ratio
   are repeated-sampling properties, so the only way to measure them for the user's pipeline is to
   draw many data sets from a law that resembles the user's, with a known truth. The reading
   transfers to the real law only as far as the generated law resembles it, which is why the tool
   runs two generators of different smoothness, checks realism with a two-sample test, and states
   the limit in every report.
2. **Resampling the data itself** (tools 2 and 3). Subsampling measures the actual variability of
   the whole pipeline, nuisance fitting included, against the reported standard error. Shrinking
   the nuisances' training data measures how far the estimate moves as nuisance quality changes,
   which is a direct reading of the size of the second-order remainder.
3. **Single-fit diagnostics** (tools 4 to 6). Calibration, the in-sample against cross-fitted gap
   and learner swaps. They detect some failures and certify nothing.

### What ships

The row ships in four parts, one cleverly-tmle PR each, in order. Each part merges only after its
Python studies pass and are committed (project rule).

**Part A, point treatment, binary or categorical arms** (PR 1). For `TMLEResult` fits of the
point-treatment family (`TMLE`, `CVTMLE` presets, `CTMLE`, `DRTMLE`, `AdaptiveIPTW` where the
operation reads what it needs; section 6 lists each):

1. `refute(..., tests=("learned_plasmode",), learned_law=LearnedLaw(...))`: a semi-synthetic
   simulation from a law learned from the data (section 2.1), with bias, SE ratio and coverage per
   generator, the truth's Monte Carlo error, and a realism check.
2. `refute(..., tests=("subset",), subset_fraction=(0.5, 0.25))`: the existing subset test takes a
   ladder of fractions and reports the scatter ratio at each, with its interval (section 2.2).
3. `result.diagnostics.learners(...)`: one call that runs the cheap checks, plans the costly ones
   and, when asked, runs them (section 2.6). It holds:
   - **training-size drift** (section 2.3), the remainder reading;
   - **overfit gap** (section 2.4);
   - **outcome calibration** (section 2.5), extending `nuisance_models()` to a tested slope for
     continuous and bounded outcome regressions;
   - **learner swaps** (section 2.5.3);
   - the plasmode and subsample checks of items 1 and 2, opt-in, with `planned_refits` counts.

**Part B, continuous treatments, observation processes and clusters** (PR 2). The learned law
gains a conditional-density generator for a continuous dose (modified treatment policies and
point shifts), the frozen observation models of the existing plasmode (missing outcome, missing
treatment, intermediate), and clustered resampling with a learned random intercept; the
calibration check gains the probability integral transform of a fitted dose density
[10] and the balance check of a density ratio (section 2.5.2). Part B's design is stated here at
the level of its laws and readings; it gets a plan revision with its own review before its
implementation starts, because its density generator is a design fork of its own.

**Part C, longitudinal** (PR 3). `LongitudinalPlasmodeLaw`
(`src/cleverly/validation/_longitudinal_plasmode.py:106`) gains learned node models, and
`learners()` runs per node on `LongitudinalTMLEResult` fits. Same rule: a plan revision and review
before implementation.

**Part D, the remaining result families** (PR 4): dose-response and effect curves, continuous-time
survival, structural (SNMM) fits, ATMLE, exposure ranking and `CausalStudy`. Each family needs its
own law builder for the learned plasmode, and its own refit hook for drift, gap and swaps; the
subset ladder already runs wherever `subset` does. Coordinator decision 2026-11-29: these stay in
this row rather than a new roadmap item, because Path B leaves users of every family needing the
tools. Part D gets a plan revision and review before implementation, and a family whose law has no
standard construction is refused there with its reason, not deferred silently.

### What is refused, with text

- `learned_plasmode` on a weighted fit: `IMPLEMENTATION_GAP`, the same reason as the existing
  plasmode (`refute.py:2199`): "rows drawn from the unweighted empirical law that keep their
  weights describe a mixed law." Roadmap X82 as today. A learned law does not change that reason.
- `learned_plasmode` in Part A on a continuous treatment, an observation process or a clustered
  fit: `IMPLEMENTATION_GAP`, roadmap `X130`, text "the learned law for <this structure> is Part B
  of X130; until it ships, the declared-process plasmode (`tests=("plasmode",)`) runs on this
  fit." These refusals exist only between the Part A and Part B merges; Part B removes them.
- Result families of Part D (section 6) before Part D merges: `IMPLEMENTATION_GAP`, roadmap
  `X130`, text "the learner tools for <family> are Part D of X130". Part D removes them.
- `LearnedLaw(effect=...)` on a categorical treatment without one function per non-reference arm:
  `INVALID_DECLARATION`, "an effect function must be given for each non-reference arm".
- A generator whose learner cannot predict probabilities for a binary node: `INVALID_DECLARATION`.

### Out of scope

- Learner certification of any kind (Eric's decision). No tool prints a verdict that a learner is
  adequate. The plasmode prints a verdict on the user's pipeline on the generated laws, worded as
  such.
- Unmeasured confounding in the generated law (Credence's `g` [4] sec. 2.1). The sensitivity
  facade already covers omitted confounding; a learned law with injected confounding is a different
  question and is not asked here.
- The X129 Path B relabeling, the B2 Donsker marker and the learner-contract guard. The X129 thread
  plans those. This row reads the Donsker marker once it exists (section 2.4) and does not depend on
  it before then.
- An n-out-of-n refit bootstrap SE (section 2.2 gives the reason).

## 2. Theory

None of the tools is an estimator, so there is no new influence curve and the linear-remainder
check does not apply. Each tool's statistic, its reference and the condition under which the
reference holds are stated instead.

### 2.1 The learned plasmode

**Law.** From the fitted data `O_i = (W_i, A_i, Y_i)`, `i = 1..n`, and a generator `G = (q, e)` (an
outcome learner `q` and a treatment learner `e`, both distinct objects from the analysis
learners), freeze a law `P~` once:

- **Covariates.** `W~` is drawn from a smoothed empirical law. Columns are split by
  type: a column with at most 20 distinct values, or one the data declares categorical, is
  discrete; the rest are continuous. A draw picks a row `i` uniformly, keeps its discrete columns,
  and replaces its continuous part `x_i` with
  `xbar + (x_i - xbar + h L z) / sqrt(1 + h^2)`, `z ~ N(0, I)`, `L L' = Sigma` the sample covariance
  of the continuous columns within the row's discrete cell pooled across cells, and
  `h = n^{-1/(d+4)}` (Scott's factor). The shrink by `sqrt(1 + h^2)` keeps the mean and covariance
  of the continuous columns: the jittered value has covariance `(1 + h^2) Sigma`, and dividing the
  centred value by `sqrt(1 + h^2)` returns it to `Sigma`. That is a derivation of this plan (also in
  `sources-local.md` sec. 3); Silverman (1986, sec. 6.4.1) is the usual citation and was not read,
  so the docs cite the derivation, not the book. A value of a continuous column that holds an atom (one value on at
  least 5% of rows, such as zero earnings) keeps the atom with its empirical probability: a draw
  whose source value is the atom is not jittered in that column. Jittered values are reflected
  into the column's observed range. Reason: plain resampling puts exact duplicates of a unit into a
  draw, and with cross-fitting those copies land in different folds, so a learner that memorizes
  (a forest, nearest neighbours) predicts held-out copies from their own training copies and looks
  better than it is; and at a duplicated point the population propensity degenerates [2] sec. 2.1. The smoothing
  literature studies a different gain, the accuracy of a bootstrap functional, which is only second
  order for smooth functionals [9]; the plan's reason is the fold leak and the overlap, so the
  study tests it directly (section 5, the `covariates="empirical"` control) rather than resting it
  on [9].
  `covariates="empirical"` keeps the plain bootstrap as a declared option (used by the study's
  mutation control), and a callable `(n, rng) -> frame` lets a user supply any sampler, such as a
  GAN or a flow trained elsewhere [2].
- **Treatment.** `e` is fitted on `(W_i, A_i)` and frozen. `g~(a | w)` is its prediction, clipped to
  the fit's `g` bounds, or to `PLASMODE_G_BOUNDS` (`_point_generated.py:22`) when the fit records
  none, with the categorical floor-and-renormalize rule of `PlasmodeLaw.fit`
  (`_point_generated.py:932-945`). An overlap knob `overlap = kappa > 0` replaces
  `logit g~` by `kappa logit g~` before the clip (binary), or the multinomial logits likewise
  ([3] sec. 4 uses a linear interpolation toward the deterministic arm; the logit scale keeps every
  probability inside (0, 1) before the clip, so the clip rather than the knob sets the floor).
- **Outcome mean.** `q` is fitted per arm, on the rows of that arm, as in RealCause's per-arm heads
  [3] sec. 4, because a pooled fit with `A` as one feature among many can shrink the effect toward
  zero. `m~(a, w)` is the frozen prediction. An effect knob replaces the contrast: for a binary
  arm, `m~(1, w) = m~(0, w) + f(w)` on the identity scale for a continuous or bounded outcome and on
  the logit scale for a binary one, with `f` a constant or a callable of `W` ([1] eq. 4 sets the
  ATE; [4] sec. 2.1 sets the CATE; this knob does the second, which contains the first).
- **Noise.** A binary outcome is `Y~ ~ Bernoulli(m~(A~, W~))`, with `m~` clipped to
  `[1e-6, 1 - 1e-6]`. A continuous outcome is `Y~ = m~(A~, W~) + eps`, where `eps` is drawn from a
  local residual pool: out-of-fold residuals `r_j = Y_j - m^{(-k(j))}(A_j, W_j)` from a 5-fold
  cross-fit of the same generator (out of fold, so an overfit generator does not shrink the
  noise), and for a draw with mean `mu` in arm `a`, the pool is the `k` rows of arm `a` whose
  frozen means are nearest `mu`, `k = max(20, ceil(sqrt(n_a)))`. One residual is drawn uniformly
  from the pool and the pool's mean residual is subtracted, so `E[eps | A~, W~] = 0` exactly and
  the conditional variance follows the local spread. This keeps heteroscedasticity, which [2]
  sec. 3.1 notes the residual bootstrap of [1] loses. An outcome with declared bounds (`q_bounds`,
  or a bounded outcome family) is clipped to the bounds after the noise is added.
- **Draws.** Each replicate draws `n` i.i.d. units from `P~` (the fit's `n`), runs the user's
  pipeline on it (the stored estimator, refit as `refute` does) and records the estimate and its
  standard error.

**Truth.** The target is the fit's estimand on `P~`. With a smoothed covariate law the truth is
an integral, so it is computed on a fixed population of `N` covariate draws, independent of the
replicate draws: `N = min(max(20 n, 200 000), 2 000 000)`. Over that population the existing
point-target machinery (`PlasmodeLaw.means`, `_point_generated.py:992`, and `PointTarget`)
computes the target as a finite sum with weights `1/N`, using the exact conditional mean of the
outcome at each population point: for a binary outcome `m~`, for an unbounded continuous outcome
`m~`, and for a bounded one the average of `clip(m~ + r - rbar)` over the point's residual pool,
which is the exact conditional mean of the clipped noise. So the only Monte Carlo error in the
truth is over `W~`. Its variance is estimated by batch means over 20 batches of the population and
enters every reading through `band_readings(..., truth_variance=...)`
(`_readings.py:330-337`), which already widens the intervals for a Monte Carlo truth. With
`covariates="empirical"` the population is the support itself, the truth is the exact finite sum
of the existing plasmode, and `truth_variance = 0`.

**Readings.** Per generator: the three band readings of the existing generated tests (bias in SD of
the draws, SE ratio, coverage of the nominal 95% interval, `EquivalenceBands`
`_readings.py:269-292`, defaults 0.20, (0.85, 1.15), (0.88, 0.99)), and the count of failed fits.
The test passes when every generator's three readings pass at `minimum_draws` (400) or more; below
that it prints at `L1` with no verdict, as the generated tests do today (`refute.py` docstring of
`n_replicates`). The default is 400 draws per generator, opt-in like every check above 20 refits.

**Generators.** The default is two generators of different smoothness, because the reading depends
on the generator: a smooth law flatters any flexible learner and a rough law can defeat one that
would do well on the real law ([1] sec. 6.1.1; [2] sec. 5).

- `smooth`: an additive spline model per arm (scikit-learn `SplineTransformer(n_knots=5,
  degree=3)` into `RidgeCV`, or into `LogisticRegressionCV` for a binary node), no interactions.
- `rough`: `HistGradientBoostingRegressor` / `HistGradientBoostingClassifier` per arm, library
  defaults with early stopping.

Both are scikit-learn, so no extra is needed. The user can pass any `Generator(name, outcome=,
treatment=)`. When a generator's learner is the same class with the same parameters as an analysis
learner (or a Super Learner member), the report warns that the analysis is correctly specified on
that law and its reading flatters the pipeline ([1] sec. 3.1, the paragraph after eq. 4).

**Realism.** For each generator, a classifier two-sample test [6]: one generated data set of size
`n` against the real rows, labels real or generated, a 5-fold cross-fitted
`HistGradientBoostingClassifier` on `(W, A, Y)`, and the held-out accuracy `t` against
`N(1/2, 1/(4 * 2n))` ([6] sec. 3.1, with `n_te = 2n` held-out rows over the folds). The report
prints `t`, its p-value, and the sentence that a pass means the classifier could not tell the
samples apart, not that the laws agree; a fail says the generated law differs and names the
generator. With RealCause's point that high-dimensional tests lose power ([3] sec. 5), the report
also prints the test on `(A, Y)` alone. The two-sample result never changes the plasmode verdict:
it is printed beside it.

**What it cannot show** (printed as the scope sentence): the reading is the pipeline's behavior on
a law built from the data, not on the law that produced the data. The truth is the generated law's
truth, not the real effect. No unmeasured confounding is generated. A pipeline that fails on the
generated law has a demonstrated problem on a realistic law; one that passes has evidence, not
proof, that it works on the real one.

### 2.2 The subsample ladder

The subset test refits on random subsamples of `m` of the `n` units without replacement and
compares the scatter with `SE sqrt((n/m - 1) n/(n - 1))` (`_readings.py:166-195`), the standard
deviation of the linear term `(P_S - P_n) D` over random subsets, so the reference holds for any
asymptotically linear estimator whose reported SE estimates `sd(D)/sqrt(n)`. Because each refit
reruns the whole pipeline, nuisance fitting included, the scatter measures the pipeline's actual
variability. When the reported SE misses a term (an in-sample adaptive fit whose empirical-process
term is not negligible, or a ratio fit whose variance the influence curve understates, as Fix-18's
classifier ratio did at about 0.80 of the variance), the scatter ratio `rho` departs from 1.

Why subsampling and not an n-out-of-n refit bootstrap: a bootstrap draw holds duplicates, which
cross-fitting splits across folds, so the existing `bootstrap_stability` test has to carry fold
labels (`refute.py:3896-3931`) and its own docstring says no theorem covers it (`refute.py:3969`).
The refit bootstrap of a TMLE has a theorem for HAL-type fits ([5] abstract) and none for a
general learner. Subsampling needs only a limit law at a known rate ([7] Thm. 2.1, Assumption A,
with `b -> inf`, `b/n -> 0`; Cor. 2.1 covers random subsamples); it has no duplicates, so
cross-fitting needs no special folds. So the SE check is the subset test, given the power it lacks
today.

Two regimes are read, and the report keeps them apart. At a fraction such as 1/2, `b/n` does not
go to zero, which [7] Remark 2.1 says does not work in general; the reference there is exact only
for the linear term. So the verdict at that fraction tests one hypothesis: that the estimator is
asymptotically linear with the influence curve whose SE the fit reports. A departure is evidence
against that hypothesis, not an estimate of the right SE. A small fraction (the ladder's lowest,
with `b` near `n^{2/3}`, the size [7] sec. 2.4 suggests in regular cases, and at least 200 units)
is the theorem's regime, where the scatter estimates the sampling spread of a root-n estimator
whatever its limit law; its finite-sample error is larger and the report prints it as a reading.
The rate is taken as root-n, as [7] assumes known; no rate is estimated, because the estimator of
[8] was not read and its restatement leaves a step open (`sources-local.md` sec. 2).

Changes:

- `subset_fraction` accepts a tuple. The reading prints `rho` at each fraction with its interval
  (`(R - 1) rho^2 ~ chi^2_{R-1}`, already the statistic, `_readings.py:220-229`) and the p-value.
  The verdict, where the support rule licenses one, reads the fraction closest to 1 among those
  at most 0.5, under the linear-term hypothesis above. The other fractions are readings: `rho` that
  grows as `m` falls says the pipeline's variance or remainder at smaller sizes exceeds the
  reference, and the report says so with the direction. `learners()` uses the ladder
  `(0.5, max(200/n, n^{-1/3}))` when that second fraction is below 0.5, and `(0.5,)` otherwise.
- Power. `log rho_hat` has standard deviation about `1/sqrt(2(R - 1))`. To detect `rho = 1.25` (a
  reported SE at 0.80 of the true spread) with a two-sided 5% test at power 0.90 needs
  `log 1.25 sqrt(2(R - 1)) >= 1.96 + 1.28`, so `R >= 106`; `learners()` uses `R = 120` per
  fraction (power 0.93 by the same normal approximation; the study checks it). The `refute`
  default stays 20 at one fraction, so existing callers see no change.
- The subsample is of units, or of clusters on a clustered fit, as today.

The reading is conditional on the data: given `O_1..O_n`, the `R` refits are i.i.d., and the
reference is exact for the linear term. So the chi-square interval is the right interval for the
conditional spread, and the conditional spread estimates the sampling spread at size `m` up to the
finite-sample terms that the ladder exposes.

### 2.3 Training-size drift (the remainder reading)

For TMLE, `psi_hat - psi_0 = (P_n - P_0) D(P_hat*) + R_2(P_hat, P_0)`, with `R_2` of the order of
the product of the nuisance errors. Coverage fails when `R_2` is not small against the SE. `R_2`
cannot be computed, but its dependence on nuisance quality can: refit the nuisances on a random
share `f` of each training split, keep the evaluation rows, folds and seeds of the original fit,
and run the same targeting on all rows. The first-order term is evaluated on the same data, and
the change of `D` with the nuisances enters only through `(P_n - P_0)(D_f - D_1)`, an
empirical-process term of smaller order on a cross-fitted fit. So the mean change of the estimate
`Delta(f) = E[psi(f)] - psi(1)` is, to that order, `R_2(n f) - R_2(n)`, the change of the remainder
when the nuisances lose a share `1 - f` of their training data.

- Fractions `f = 1/2` and `1/4`, `r = 5` subsample draws each (10 refits). `Delta(f)` is reported in
  SE units with its Monte Carlo interval (`t` on `r - 1` degrees of freedom).
- Extrapolation. If `R_2(m) ~ C m^{-b}`, then `Delta(1/2) = R_2(n)(2^b - 1)`. At `b = 1/2`, the
  slowest rate at which the product condition holds at the boundary, `R_2(n) = Delta(1/2) / (sqrt(2)
  - 1)`, about `2.41 Delta(1/2)`. The report prints that bound and, when both drifts differ from
  zero at the 5% level, the rate implied by `Delta(1/4)/Delta(1/2) = 2^b + 1`.
- Flag. The report flags the fit when the `b = 1/2` bound exceeds 0.3 SE (a bias of 0.3 SE lowers
  the coverage of a 95% interval to 93.8%) and its interval excludes 0.3 SE in the same direction.
  The threshold is a declared constant, not a theorem; the study (section 5) measures how the flag
  tracks real undercoverage.
- Per-nuisance curves, from the same refits at no extra cost: for each nuisance, the root mean
  square change of the out-of-fold predictions between `f = 1/4`, `1/2` and 1, with the fitted
  exponent. The report says what this is: successive differences measure how fast a learner
  settles, not how close it settles to the truth. A misspecified parametric model settles at the
  `n^{-1/2}` rate on the wrong function. The curves are printed under the drift, never as a verdict.
- Mechanism. A private wrapper `_TrainingShare(learner, share, seed)` fits its inner learner on a
  seeded random share of the rows it is given and forwards `sample_weight` and `groups`
  (`accepts_groups`, `learners/_fitting.py:216`); the refit uses the original fit's frozen folds and
  repeat seeds through the refit options `refute` already passes (`refute.py:3925-3930`). A
  stratified share keeps each class of a binary target, so a rare class never vanishes.
- An in-sample fit (`n_folds=1`) has no evaluation rows apart from its training rows, so its drift
  mixes the remainder with the change of the in-sample empirical-process term. The report says so
  and points to the overfit gap.

### 2.4 Overfit gap

- Cross-fitted fit: one refit with `n_folds=1` and the same learners. Report the in-sample against
  out-of-fold risk ratio for each nuisance, and the estimate gap `(psi_in - psi_cf)/SE`.
- In-sample fit: one refit cross-fitted with the library's resolved fold count
  (`resolve_n_folds`, `learners/crossfit.py:1135`), and the same two readings.
- Reading: a large estimate gap says the in-sample version of this pipeline depends on how the
  learners fit their own training rows, which is the Donsker failure that B2 gates. Once X129's
  Donsker marker exists, the report names whether each learner declares it. No verdict.

### 2.5 Single-fit checks

#### 2.5.1 Outcome calibration

`nuisance_models()` reports a regression slope and a binned table for a continuous outcome
(`validation/nuisance.py:1325-1358`) and a tested calibration slope for a propensity
(`nuisance.py:339-394`, Bonferroni over the eligible models). This row adds the same tested slope
for the outcome regression: weighted least squares of `Y` on the out-of-fold `Q_hat(A, W)` with a
heteroscedasticity-robust SE (continuous and bounded), and the logistic recalibration slope that
the propensity uses (binary, `nuisance.py:1391`). The slope enters the same Bonferroni family. An
in-sample fit's calibration is printed with the existing in-sample note (`evaluation`).

#### 2.5.2 Density PIT and ratio balance (Part B)

For a continuous dose, the probability integral transform `u_i = F_hat(A_i | W_i)` of the
out-of-fold fitted density, with its histogram (10 or 20 bins, read by its shape as in [10] sec.
3.1) and a uniformity test. A uniform PIT is the empirical form of probabilistic calibration ([10]
Def. 1(a), Thm. 2), which is necessary for a correct density and not sufficient; [10]'s theorems
take each forecast as stated before the observation, which out-of-fold predictions honor and
in-sample ones do not, so an in-sample density gets no PIT test. For a density ratio, the balance identity
`E[r(A, W) h(A, W)] = E[h(d(A, W), W)]` for a declared set of `h` (by default `A`, `A^2`, each
`W_j` times `A`), each standardized by its sandwich SE, Bonferroni across `h`; a function of `W`
alone checks nothing beyond the mean of `r`, so the default set always involves `A`. Fix-18
located its shortfall in this ratio term.

#### 2.5.3 Learner swaps

Refit with each alternative learner set, `r = 3` seeds each, and the fit's own learners at the
same 3 seeds as the fold-noise baseline. Report, per alternative, the mean shift of the estimate in
units of the fit's SE, the SE ratio, and the baseline's seed spread. Default alternatives: the
library default learner and `GLM`, each only when it differs from what the fit used. Descriptive:
a large shift says the answer depends on the learner choice; it does not say which is right.

### 2.6 The summary call

`result.diagnostics.learners(checks=None, *, n_replicates=None, learned_law=None,
alternatives=None, random_state=None, plan_only=False) -> LearnerAssessment`.

- `checks=None` runs the cheap and moderate checks: calibration (no refit), overfit gap (1 refit),
  training-size drift (10 refits) and swaps (6 refits per alternative plus 3 baseline refits).
  `checks=("plasmode", "subsample")` or `"all"` adds the costly ones (800 and 240 refits by
  default).
- `plan_only=True` returns the planned refits and learner fits of the request without fitting
  (reusing `planned_refits`, `validation/_planned_refits.py:351`), so a user sees the cost first.
- `LearnerAssessment.summary()` gives a plain-language reading per check: what it measured, the
  number, what it would show if the learners were inadequate, and what it cannot show. `to_frame()`
  gives one row per check. `plot()` draws the drift ladder and the plasmode readings per generator.
- `assess()` runs `learners` only through `include_refits=True`, as it treats every refit
  operation today (`assessment.py:5772-5831`).

## 3. Code

| file | change |
| --- | --- |
| `src/cleverly/validation/_learned_law.py` (new) | `LearnedLaw`, `Generator`, `SmoothedCovariates`, the frozen law (fit, draw, population truth with batch-means variance), the local residual pool, the C2ST |
| `src/cleverly/validation/_point_generated.py:798-1143` | `PlasmodeLaw.means` accepts an external population and per-point arm means, so the learned law reuses the target machinery; no change to the declared-process path |
| `src/cleverly/validation/refute.py` | `"learned_plasmode"` in `_KNOWN_TESTS` (`:851`) and `_GENERATED_TESTS` (`:866`); `learned_law=` keyword on `refute` (`:5686`); eligibility next to `_validate_plasmode_eligibility` (`:2196`); the test runs through `_generated_outcome_test` (`:4211`) with the learned law as its target law and `truth_variance` passed to `band_readings`; `subset_fraction` accepts a tuple, and `_subset_record` (`:4731`) prints one reading per fraction |
| `src/cleverly/validation/_readings.py:140-229` | `SubsetReading` gains the interval of `rho`; the ladder rule |
| `src/cleverly/validation/_planned_refits.py:351` | counts for `learned_plasmode` (draws times generators, plus the generator fits and the C2ST) and for a subset ladder |
| `src/cleverly/validation/_learner_assessment.py` (new) | `learners()` body: drift with `_TrainingShare`, overfit gap, swaps, the report classes `LearnerAssessment` and its rows |
| `src/cleverly/validation/nuisance.py:339-394, 1325-1358` | the outcome calibration slope test in the Bonferroni family |
| `src/cleverly/assessment.py:542` | `learners` capability rows for each result family (section 6); `DiagnosticsFacade.learners` (`:3602` class); `refute` interpretation text names the new test |
| `src/cleverly/__init__.py`, `validation/__init__.py` | export `LearnedLaw`, `Generator`, `LearnerAssessment` |
| `tests/docs_map.py` | the two new modules join the validation area |

The refit path is the one `refute` already uses (`_run_empirical_refits`, `refute.py:3463`), so
checkpointing, progress, failures and the frozen-rule replay come with it.

## 4. Tests

Fast-tier unit tests, each with an exact-law witness or a mutation control where a component can
vanish at the truth.

1. **Truth with a nonzero effect.** A known `m~` with a heterogeneous effect and a nonuniform
   propensity, `covariates="empirical"`: the learned-law truth equals the finite-sum truth of the
   existing plasmode to `1e-12`. With smoothing: the truth matches a closed form for a linear
   `m~` (the shrunk smoothing keeps the mean) within 4 batch-means SEs, and the batch-means SE is
   within 20% of the SE from 50 independent populations.
2. **Noise centring.** Mutation control: remove the pool-mean subtraction; on a pool with a nonzero
   mean the generated mean departs from `m~` by the pool mean, and the test fails. With the
   subtraction the mean matches to Monte Carlo error. A bounded outcome: the exact clipped mean
   over the pool equals a 10^6-draw average.
3. **Heteroscedasticity kept.** A law whose residual SD doubles across `m~`: the generated
   conditional SD tracks it within 10% in the top and bottom deciles; the mutation (one global
   pool) fails.
4. **Smoothing keeps moments, has no duplicates, keeps atoms.** Mean and covariance of the
   continuous columns match the data's within sampling error; zero exact duplicate rows in a draw
   of `n`; the atom's share matches; values stay in range. Mutation: `h = 0` gives duplicates.
5. **Overlap and effect knobs.** `overlap=1` reproduces the frozen `g~`; `overlap=2` doubles the
   logit before the clip. `effect=c` gives truth `c` exactly for a continuous outcome; a logit-scale
   effect on a binary outcome gives the closed-form truth.
6. **Readings use the truth variance.** With an inflated `truth_variance` the coverage interval
   widens as `band_readings` defines; mutation: passing zero narrows it.
7. **C2ST.** Real against a generated draw from the true law: accuracy within 2.5 null SDs of
   1/2 in 95 of 100 seeds (fast, small `n`); against a mean-shifted law: rejection.
8. **Subset ladder.** The reference at each fraction is `subset_reference_sd`; with an estimator
   whose SE is scaled by 0.8 (mutation of the stored SE), `rho` near 1.25 at both fractions on a
   linear estimator at large `R`; the interval is the chi-square interval.
9. **Drift mechanism.** `_TrainingShare` fits on the declared share, forwards `groups` and
   `sample_weight`; with the share at 1 the refit reproduces the original estimate exactly (frozen
   folds and seeds); a learner whose output does not depend on its training size (a constant
   predictor) gives `Delta = 0`; an outcome learner with a known bias that halves when the
   training data doubles gives `Delta(1/2)` of the known sign and size.
10. **Overfit gap and swaps.** On a GLM fit the in-sample and cross-fitted estimates differ by
    Monte Carlo error; with a 1-nearest-neighbour outcome learner the gap is large. A swap to the
    same learner gives a shift equal to the seed baseline.
11. **Outcome calibration slope.** Slope 1 on a well-specified model; a learner whose
    predictions are scaled by 0.5 gives slope 2 and a finding.
12. **Refusals.** Each refusal of section 1 raises the stated reason and text; `planned_refits`
    raises the same record.
13. **Capability rows.** The new rows appear in `assessment_capabilities()` for every family
    (`tests/unit/test_capability_row_sweep.py`, `test_documentation_capability_map.py`).
14. **Docs runtime.** The new user-guide example runs in the fast tier with explicit cheap learners.

## 5. Studies

The tools are validated, not the learners: on laws where a pipeline is known to fail, the tool
must say so, and where it is known to work, the tool must not. One Python study per part. Part A's
study is `learner-assessment-point`, following the refuter-calibration pattern
(`tests/studies/refuter_calibration_point.py` with its design and registry tests). Each study gets
the pre-run design review of `guide/studies.md` before it runs, and the sizes below are the plan's
first computation, which the declaration recomputes.

### Laws and pipelines (Part A)

- Law L1: `W` of dimension 6 (four continuous, two binary), a nonlinear outcome surface with an
  interaction and a threshold, a propensity with limited overlap (5th percentile near 0.05),
  continuous `Y` with heteroscedastic noise, ATE fixed. Law L2: the same with a binary `Y`.
- Pipelines with known behavior, each measured once by direct simulation from the true law
  (`R = 2000` per law and `n`): P-ok, a cross-fitted TMLE with a small Super Learner (`GLM`,
  splines, gradient boosting) that covers; P-mis, a TMLE with main-terms `GLM` for both
  nuisances, biased on this law; P-ins, an in-sample TMLE with a random forest outcome, whose SE
  falls short of its spread. The direct simulation fixes each pipeline's true bias, SE ratio and
  coverage before any tool runs.
- `n` in {1000, 4000}.

### Cells

1. **Plasmode fidelity.** `O = 30` real samples per law, `n` and pipeline; on each, the learned
   plasmode with both generators at 400 draws. Pass rule per pipeline: the tool's verdict agrees
   with the pipeline's true status (pass for P-ok, fail for P-mis and P-ins) in at least 25 of 30
   samples. The probability of meeting it is computed in the declaration from the pilot's per-sample
   agreement rate (at 0.95 per sample, `P(>= 25 of 30) = 0.98`; at 0.90, 0.84, so the rule is
   reset if the pilot shows 0.90).
   Control: `covariates="empirical"` on P-ins. The claim tested is that smoothing matters for a
   memorizing learner: the agreement rate drops by at least 0.2 without it. Red-cell reading
   declared now: if it does not drop, the docs drop the claim that smoothing guards against
   memorization and keep only the overlap reason of [2] sec. 2.1.
2. **Subsample size and power.** Size: P-ok on L1, `O = 200` samples, `R = 120` per fraction; the
   rejection rate at the 5% level lies in [0.02, 0.09] (the binomial 95% range at 200 around 0.05).
   Power, mutation: the stored SE scaled by 0.8; rejection at least 0.85 (computed 0.93). Real
   failure: P-ins, whose true SE ratio the direct simulation gives; the rejection rate must match
   the power computed at that ratio within its binomial interval.
3. **Drift flag.** `O = 50` per pipeline; the flag fires on P-mis and P-ins at rates the
   declaration computes from their known biases, and on P-ok at most 0.10.
4. **Calibration slope.** Exact-law unit tests cover it (section 4, test 11); no study cell.

Budget: dominated by cell 1, `2 laws x 2 n x 3 pipelines x 30 x 2 generators x 400` = 288,000
fits plus the direct simulations (24,000 fits). At about 0.5 s per fit at `n = 1000` and 2 s at
`n = 4000` with the small Super Learner, about 100 CPU-h; cell 2 about 15 and cell 3 under 5.
Pilot first (Eric, 11-29): one sample per pipeline at `n = 1000` with timing, before any brief.
The design review checks whether 400 draws per generator are needed for the study's purpose or
whether the study can read the tool at 200 draws with its `L1` reading and still test agreement;
the user default stays 400.

Parts B, C and D each declare a study of the same shape on their laws at their plan revision.

## 6. Plots and assessment

No estimator, engine, target, estimand or support-key value is added, so `KINDS` in
`tests/unit/_capability_sweep_support.py` and the plot result matrix gain nothing. The row adds one
refutation test and one diagnostics operation; their answers per result family:

| family | `learners` | `learned_plasmode` | subset ladder |
| --- | --- | --- | --- |
| point (`TMLE`, presets, `CTMLE`, `DRTMLE`) | supported (Part A; tests 9 to 13) | supported, binary or categorical arms (Part A; tests 1 to 8); continuous dose, observation process, clusters refused until Part B | supported (test 8) |
| point `AdaptiveIPTW` | supported except drift's targeting reading, which uses its own estimator refit; swaps and gap supported | supported (refits through its estimator, as `refute` does) | supported |
| longitudinal | refused `IMPLEMENTATION_GAP` X130 until Part C | refused `IMPLEMENTATION_GAP` X130 until Part C | supported where `subset` is today |
| dose-response curves, effect curves, continuous-time survival, structural, ATMLE, exposure ranking, `CausalStudy` | refused `IMPLEMENTATION_GAP` X130 until Part D | refused, same | unchanged from `subset` today |

Plots: `LearnerAssessment.plot()` is new and tested in its unit test; the refutation plots read
`RefutationTest` and draw the new test with no change (checked by an existing refutation plot test
run on a `learned_plasmode` result). Sensitivity operations read nothing the new tools change:
unchanged.

## 7. Docs

- User guide `refutation.md`: "Check against a known answer" gains the learned plasmode; "Every
  test and argument" gains `learned_law` and the tuple `subset_fraction`.
- User guide `methods-learners.md`: a new section "Choosing and checking learners", which X129
  asked for, leading with `learners()` and saying what each check can and cannot show.
- User guide `assessment.md` and `results-assessment.md`: the new diagnostics operation.
- Technical reference `validation-methods.md`: the learned law, its truth and variance, the
  subsample ladder and its power, the drift reading and its extrapolation, each with its limit.
- Technical reference `nuisance-learners.md`, "The checks that exist" and "What the checks do not
  establish": point to the new tools. X129's rewrite of the second section owns its framing; this
  row adds the tool list only.
- `docs/references.md`: sources [1] to [7], [9] to [11].
- `docs/roadmap.md`: an X130 entry opens with Part A's PR and leaves with Part D's.

## 8. Order of work and dependencies

1. Plans PR: this plan, the sources file, the row claim. Opus plan review, remediation until clean.
2. Part A implementation on `claude/project-thread-2q1eja`, implementation review, study pilot,
   study declaration and design review, runs (cloud or local per `guide/studies.md`), registration,
   docs review, PR 1, merge on green.
3. Part B plan revision and review, then the same steps; Parts C and D likewise, in that order.

Dependencies: X129's Path B plan (the Donsker marker the overfit gap names, and the docs framing of
`nuisance-learners.md`). Part A does not wait for it: the gap prints without the marker until it
exists, and the docs edits are to different sections. Fix-18 (classifier ratio) is the motivating
case of Part B's balance check and does not block it.

## 9. Open questions

- **Q1. Families beyond point and longitudinal.** Settled (coordinator, 2026-11-29): Part D of
  this row.
- **Q2. Default draws.** Recommend 400 per generator for users (the generated tests' calibrated
  minimum), with the cost shown first by `plan_only`.
- **Q3. Two generators by default.** Recommend yes: a single generator's reading is known to
  depend on its class ([1] sec. 6.1.1).
- **Q4. Drift flag threshold.** Recommend 0.3 SE on the `b = 1/2` bound, revisited after the
  study's cell 3.
