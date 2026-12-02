# X130 Part A3: the reassignment plasmode (plan)

Rev A3-1, 2026-12-02. Code is cited at cleverly-tmle main `f87df5c7`. The withdrawn shapes are at
`283903c6` (`_learned_law.py`, `_learned_plasmode.py`). This file plans A3 only. It does not edit
`plan.md`, whose rev 27 paragraph withdrew the learned plasmode and asked for this redesign. A3's
rule from rev 27 governs here: the design must keep the pipeline's error on the generated law,
and it must pass a pilot that separates an adequate pipeline (P-ok) from a misspecified one (P-mis)
on each declared law before any study is declared. A tool that marks a broken pipeline as fine is
worse than one that is underpowered, so reporting only what can be read honestly is acceptable.

The three principles in `plan.md`'s header frame everything below: users bring and validate their
own learners, and this tool reads their pipeline without a verdict that a learner is adequate.
Estimators stay TMLE.

## 0. Decision in one paragraph

Replace the learned plasmode, which generated both nuisances, with a **reassignment plasmode**.
It keeps every fitted row's covariates and observed outcome, in place and once each. It draws a
new treatment for each row from a cross-fitted propensity model of the real treatment, chosen by
out-of-fold log loss. The other arm's outcome is imputed by a one-parameter shift: a constant
reference effect for a continuous outcome, and a constant-ratio flip for a binary one. So the
outcome surface, its noise and the covariate law are the data's own. The truth is an exact finite
sum over the rows, with no Monte Carlo term, and every row-indexed declaration stays valid.

The readings are bias, SE ratio and coverage against the existing bands. Each is calibrated, to
first order, for a pipeline whose propensity learner recovers the generated propensity. Two
descriptive lines show when the bias reading cannot see an outcome error: how much of the
generated propensity the pipeline recovered, and the pipeline's outcome-only (plug-in) bias.

A sketch pilot (section 7, about 25 CPU-minutes) shows what drives the method:

- With the true propensity, the design reproduces P-mis's true bias: 1.64 SD on L1 against a true
  1.62, and 0.71 SD on L2 against 0.68.
- A smooth, additive propensity (the withdrawn smooth generator's class) erases that bias even when
  the real outcome is kept: -0.05 SD on L1 and 0.12 SD on L2, cross-fitted.
- With the selected cross-fitted propensity, P-mis reads 1.49 SD (L1) and 0.47 SD (L2), and 7 of 8
  samples fail confidently.
- P-ok reads close to unbiased on L1 once the outcome is imputed rather than kept as `Y(0)`, but
  that P-ok check covers only 2 samples. P-ok has no imputed-outcome sketch on L2: there it read
  about -0.07 SD under the observed-outcome null.

The binary imputation itself was not sketched. The declared separating pilot (section 6, about
15 CPU-h) settles it before any study.

## 1. Why the learned plasmode failed, and the constraint every redesign faces

### 1.1 The mechanism: the bias of a TMLE is a product, and the generated propensity decides it

For the ATE, the pipeline's error on any law with propensity `e` and outcome means `m_a` is
governed by the doubly robust remainder

`Rem2(Q, g) = E[(e - g)(W) {(m_1 - Q_1)(W)/g(W) + (m_0 - Q_0)(W)/(1 - g(W))}]`,

evaluated at the pipeline's nuisance limits `(Q, g)`. This is the standard identity
`psi(Q) + P D*(Q, g) - psi = Rem2(Q, g)`. A finite-population version is derived in 2.3 and holds
exactly there. A pipeline with a misspecified outcome model (P-mis) shows bias on a generated law
only where the generated propensity holds structure that the pipeline's propensity learner misses.

Rev 27 guessed that the generators' outcomes were too smooth. The sketch (section 7) shows that the
propensity side decides it:

| P-mis bias reading (SD units), real outcome kept, `n = 1000`, 4 samples per cell | L1 (true 1.62) | L2 (true 0.68) |
| --- | --- | --- |
| true propensity `g0` | 1.64 (SD between samples 0.10) | 0.71 (0.16) |
| additive spline logistic (the withdrawn `smooth` generator's propensity class), cross-fitted | -0.05 | 0.12 |
| main-terms logistic (P-mis's own propensity class), in sample | -0.10 | 0.04 |
| pairwise logistic, cross-fitted (selected by log loss in 8 of 8 samples) | 1.49 | 0.47 |

An additive spline propensity is almost a main-terms logit. So P-mis's main-terms propensity is
nearly correct on such a law, and TMLE's double robustness removes its outcome misfit from the
bias, whatever the outcome surface. On L2 the withdrawn design added a smoothed binary outcome on
top. That explains the smooth generator's readings of about 0. The rough generator's propensity
kept some interaction, but its learned outcome lost much of what P-mis misses, which explains its
readings near 0 at `n = 1000`.

### 1.2 The constraint

An exact truth with no unknown quantity needs the potential outcomes' contrast to be known. In the
real data each unit shows one potential outcome, and the treatment is tied to it through the real
confounding. So at least one nuisance of the generated law must be constructed by the tool:

- Keep the real `(W, A)`. A known truth then needs an outcome built only from `W`, which is learned
  or declared, and that brings back the smoothing problem on the outcome side.
- Keep the real `(W, Y)`. The treatment must then be new randomness that depends on `W` alone,
  with a constructed propensity.
- Keeping both real leaves no known truth.

By 1.1, the pipeline's bias on the generated law then depends on its error against the
constructed nuisance. If that nuisance is easier for the pipeline's own learner than the real one,
the bias shrinks by double robustness, whatever the other side holds. So the honest question is
which nuisance to construct, how to make it at least as informative as the data allow, and how to
tell the user when the reading is blind. Sections 2 and 3 answer it: construct the propensity,
because a binary treatment needs no noise model and the truth does not depend on it. The
propensity is fitted to the real treatment with the most structure the data support, cross-fitted
so it cannot leak, and the tool reports how much of it the pipeline recovered.

## 2. The design

### 2.1 The law

Input: a point fit with a binary arm, its data `O_i = (W_i, A_i, Y_i)`, `i = 1..n`, and its
recorded `g` bounds.

1. **Rows.** Every row is kept once, in its original order, with every field except treatment and
   outcome unchanged. Nothing is resampled, so no row is duplicated across the refit's folds, and
   memorizing learners gain nothing. The covariate law is the empirical law of the fitted rows.
   Nothing is smoothed, so 2.1's sibling share, bandwidth and atoms in `plan.md` all go.
2. **Propensity `e`.** Out-of-fold predictions of the real `A` from `W`, from `K = 10` stratified
   folds (seeded), for each learner in a library. The default library is:
   - main-terms logistic;
   - pairwise-interaction logistic on standardized columns, `C = 100`;
   - additive cubic splines (5 knots) into `LogisticRegressionCV`;
   - `HistGradientBoostingClassifier` with early stopping;
   - the fit's own propensity learner, labelled "yours".

   The learner with the smallest out-of-fold log loss is chosen, and its out-of-fold predictions,
   clipped to the fit's `g` bounds (or `PLASMODE_G_BOUNDS`, `_point_generated.py:22`, when the fit
   records none), are `e_i`. A fit that declares a known mechanism uses the mechanism itself, and
   no selection runs. A user may pass one learner, which is cross-fitted the same way, or a library.
   An array of probabilities is not accepted, because the tool cannot check that it is out of
   sample (2.5).
3. **Reference effect.** This is a scalar that sets the size of the imputed shift. It comes from a
   cross-fitted AIPW of the two arm means, `P0_hat` and `P1_hat`, with `e` and a reference outcome
   learner (default `HistGradientBoostingRegressor` or `HistGradientBoostingClassifier` per arm,
   `K` folds). It uses neither the user's pipeline nor its estimate.
4. **Potential outcomes.** Each row keeps its observed outcome as its potential outcome under its
   real arm, and the other arm is imputed:
   - **Continuous.** `Y~_i(a) = Y_i + (a - A_i) tau_hat`, with `tau_hat = P1_hat - P0_hat`. If the fit
     declares outcome bounds, each `Y~_i(a)` is clipped to them, and the truth uses the clipped
     values. The unit effect is `tau_hat` for every unclipped row.
   - **Binary, with `P1_hat >= P0_hat`.** A real treated row keeps `Y~(1) = Y`, and gets
     `Y~(0) = Y T` with `T ~ Bernoulli(P0_hat / P1_hat)`: events are thinned at a constant ratio.
     A real control row keeps `Y~(0) = Y`, and gets `Y~(1) = max(Y, U)` with
     `U ~ Bernoulli((P1_hat - P0_hat) / (1 - P0_hat))`: non-events flip up at a constant rate.
     With `P1_hat < P0_hat` the roles mirror: a treated row's non-events flip up toward `Y~(0)` at
     rate `(P0_hat - P1_hat) / (1 - P1_hat)`, and a control row's events are thinned toward `Y~(1)`
     at ratio `P1_hat / P0_hat`. The flips are drawn fresh on each replicate. Each row's expected
     potential outcomes `m_{a i} = E[Y~_i(a)]` are known in closed form.
   - `effect=0.0` (the null) is offered for both outcome types. It applies the same imputation and
     sets `Y~(1) = Y~(0)` to the arm-0 value.
5. **Draw `r`.** Draw `A~_ri ~ Bernoulli(e_i)` independently, with the existing plasmode's retry
   until both arms appear (`_point_generated.py:1095-1104`). Draw the binary flips, set
   `Y~_ri = Y~_ri(A~_ri)`, and return `data.with_treatment(...).with_outcome(...)` with the fit's
   names, roles and declarations. The stored pipeline is refitted on each draw, as `refute` does,
   with fresh folds.

### 2.2 The estimand and the truth

The law is a finite population of the `n` fitted rows. Assignment and the flips are its only
randomness. The target is the fit's estimand on this population, computed from the known unit
means:

- **ATE:** `psi_n = (1/n) sum_i (m_{1i} - m_{0i})`. With a continuous outcome and no clipping this is
  exactly `tau_hat`.
- **Arm level `a`:** `(1/n) sum_i m_{ai}`.
- **RR and OR:** the ratio, or odds ratio, of the two arm levels, read on the log scale as
  `refute` does.
- **ATT and ATC:** `sum_i e_i (m_{1i} - m_{0i}) / sum_i e_i`, and its complement. This is the
  expected-weight form of the treated population under the assignment law.

Each is a finite sum. `PointTarget.truth` (`_point_generated.py:489`) already computes these from
per-row arm means, a population weight and a mixture. The tool passes `m_{ai}` as the arm means and
`e` as the mechanism, so no new truth code is needed for these kinds. `V_T = 0` exactly: no
population stream, no ceiling, and no `truth_in_coverage` keyword. The rows keep their order, so a
target whose declaration closes over per-row arrays of the fit stays valid. The withdrawn design
had to refuse those targets (`row_order_refusal`).

### 2.3 First-order theory (derivations)

Condition on the fitted data `S`. Unit `i` has an independent assignment `A~_i ~ Bernoulli(e_i)`
and an independent potential-outcome pair with means `(m_{0i}, m_{1i})`. Write
`taubar_i = m_{1i} - m_{0i}`.

For any outcome predictions `Q_a(W_i)` and propensity `g(W_i)`, take the ATE's influence function
`D*_i = (A~_i/g_i)(Y~_i - Q_{1i}) - ((1 - A~_i)/(1 - g_i))(Y~_i - Q_{0i}) + Q_{1i} - Q_{0i} - psi(Q)`,
with `psi(Q) = (1/n) sum (Q_{1i} - Q_{0i})`. Taking the expectation over `A~_i` and the flips
gives, exactly:

**(I1)** `E[D*_i | S] = taubar_i - psi(Q) + b_i`, where
`b_i = (e_i - g_i) {(m_{1i} - Q_{1i})/g_i + (m_{0i} - Q_{0i})/(1 - g_i)}`.

**(I2)** `psi(Q) - psi_n + (1/n) sum_i E[D*_i | S] = (1/n) sum_i b_i =: Rem2_n(Q, g)`.

Since a TMLE solves `(1/n) sum D*_i(Q*, g_hat) = 0`:

`psi_hat - psi_n = (1/n) sum_i (D*_i - E[D*_i | S]) + Rem2_n(Q*, g_hat)`

This holds exactly, for the targeted `Q*` and the fitted `g_hat`. The nuisances depend on the
draw, and cross-fitting handles that as usual. Consequences:

1. **Conditional double robustness on the assignment side.** If `g_hat = e`, then `b_i = 0` for every
   unit and every `Q`. A pipeline whose propensity learner recovers `e` is conditionally unbiased
   up to its second-order remainder `||g_hat - e|| ||Q* - m||`, whatever its outcome model does.
   With a declared known mechanism this holds exactly.
2. **Where a misspecified outcome shows.** Write `m_a(W_i) = mu_a(W_i) + nu_{ai}`, with `mu` a
   surface and `nu` the row's own frozen deviation (its real noise). Then `Rem2_n` splits into
   two parts:
   - the usual product `E[(e - g)((mu_1 - Q_1)/g + (mu_0 - Q_0)/(1 - g))]`, the signal;
   - a **frozen term** `F_n = (1/n) sum (e_i - g_i)(nu_{1i}/g_i + nu_{0i}/(1 - g_i))`.

   `F_n` has mean 0 over samples and SD of order `n^{-1/2} ||(e - g) nu / g||`. It is present only
   when `g ≠ e`. The signal is `O(1)` and the frozen term is `O(n^{-1/2})`, so in SD units the
   frozen term is `O(1)` but scales with the pipeline's misfit to `e`. It is the design's one
   false-alarm channel for a pipeline that is valid on the real law: a correct outcome model with a
   propensity model that misses `e`. The pilot measures it with P-qg (section 6).
3. **The variance and the SE.** Over draws, `Var(psi_hat | S) ≈ V_c = (1/n^2) sum Var(D*_i | S)`.
   The influence-curve SE squared, `(1/n^2) sum D*_i^2`, has expectation
   `V_c + (1/n^2) sum (E[D*_i | S])^2`. With `g_hat = e`, by (I1) that is `V_c + Delta_n`, where
   `Delta_n = (1/n^2) sum (taubar_i - psi_n)^2`. `Delta_n` is known exactly, because `m` is known. Under
   the matching superpopulation, which redraws the rows i.i.d.,
   `Var(psi_hat) = E[V_c] + Var(psi_n)` and `Var(psi_n) ≈ E[Delta_n]`. So **the SE ratio is read
   against `sqrt(s^2 + Delta_n)`**, where `s^2` is the draws' variance. It is then calibrated to
   first order for `g_hat = e`.
   - With a continuous outcome and no clipping, `Delta_n = 0`.
   - On L2, a rough calculation from the sketch's arm means puts `Delta_n / s^2` near 0.01, so the
     correction moves the ratio by well under 1%. The pilot prints the measured value. It is
     applied anyway because it is exact.
   - With `g_hat ≠ e`, the SE also counts the spread of `b_i`, which a conditional design freezes.
     The ratio then reads high by about `(1/n^2) sum (b_i - bbar)^2 / s^2`. This is stated in the
     reading, and it is why section 6 tests the ratio on P-ins.
4. **Coverage** is read against the superpopulation-equivalent error. On draw `r` the truth is
   jittered as `psi_n + sqrt(Delta_n) Z_r`, with `Z_r` from the test's own seed stream, and a draw
   counts as covered when `|psi_hat_r - psi_n - sqrt(Delta_n) Z_r| <= 1.96 se_r`. With `g_hat = e`
   that reproduces, to first order, the interval's coverage of a redrawn sample's truth. With
   `Delta_n = 0` it is the plain count.
5. **Other targets.** The identities (I1) and (I2) hold for any target whose influence function is
   linear in the two arm means given `e`, with that target's own influence function: the levels,
   the ATT and ATC, and RR and OR through the delta method on the log scale. `Delta_n` is
   `(1/n^2) sum (E[D*_i | S])^2` with the target's `D*` at the generated law. Every term is known
   per unit.

**Which readings stay calibrated for a valid pipeline.** All three bands keep their meaning for a
pipeline whose propensity learner recovers `e`, with its second-order remainder small. That is the
reassignment law's version of "valid". On the real law a pipeline can be valid in a second way: a
correct outcome model with a propensity model that misses the real propensity. On the reassignment
law such a pipeline has `b_i ≠ 0`. Its systematic part is small, because the outcome is close to
correct apart from the imputation residue (2.5), but it carries the frozen term `F_n` (bias of
random sign) and a high SE ratio. Section 6's P-qg measures how often that turns into a confident
fail. If it does too often, the declared fallback widens the bias interval by the frozen scale of
2.4 under a fresh pilot declaration.

### 2.4 Readings

These are per test, with no generators:

- **Verdict readings** (the existing `EquivalenceBands` defaults, 0.20 SD, (0.85, 1.15) and
  (0.88, 0.99), at 400 draws or more; below that they print at `L1` with no verdict, as today):
  - bias in SD of the draws, against `psi_n`, with `truth_variance = 0`;
  - the SE ratio against `sqrt(s^2 + Delta_n)`;
  - coverage with the jittered truth.

  Each reading states one of three places: inside, not shown inside, or outside
  (`_band_place`). The test's `passed` is true when every licensed reading lies inside its band.
  This keeps the generated tests' contract; it is a statement about readings, not about learners.
  The probability that an ideal pipeline passes, from the bands alone, is printed: 0.927 at
  `V_T = 0` and 400 draws (rev 26's computation). The implementation recomputes it with the
  `Delta_n` jitter and prints its own figure.
- **Descriptive lines**, which carry no verdict:
  - *Outcome-only bias.* The mean over draws of the refit's untargeted plug-in
    `(1/n) sum (Q_hat_1 - Q_hat_0)`, from `nuisance.outcome.arms`, less `psi_n`, in SD units with
    its interval. It reads what the outcome learner leaves for targeting to correct, and it is not
    blind when the propensity learner recovers `e`. A flexible learner's plug-in is biased at first
    order, so it has no band.
  - *Propensity recovery.* The mean over draws of the root mean square of `g_hat - e`, and
    `1 - mean (g_hat - e)^2 / Var_n(e)`, the share of `e`'s variation the pipeline recovered. When
    the share is near 1, the bias reading cannot show an outcome error (2.3, item 1). The scope
    text says so with the number, and applies no threshold.
  - *Frozen scale.* `sqrt(Var_n(b_hat) / n) / s`, with `b_hat_i` from (I1) at each refit's `g_hat` and
    initial `Q_hat`, averaged over draws. A bias reading of about this size or less can come from
    this sample's own outcomes rather than from the pipeline.
  - *The propensity selection table:* each learner's out-of-fold log loss on the real treatment,
    the chosen one, the user's own learner's row, and the share of `e` at the clip.
  - The reference effect, `Delta_n / s^2`, and the count of failed refits.

### 2.5 Why each construction choice (and the alternatives inside the design)

- **Cross-fitted `e`, not in-sample.** If `e_i` uses `A_i`, then `e_i - E[e_i | W_i]` correlates with
  `A_i - g0(W_i)`. The kept outcome holds `taubar0_i (A_i - g0_i)` through the real effect, so `e_i`
  correlates with the row's own outcome deviation `nu_i`. The generated treatment then follows the
  frozen outcome noise, which confounds the generated law through a variable no pipeline can
  adjust for. That gives a systematic bias of order `kappa E[g0(1 - g0) taubar0]`, with `kappa` the
  in-sample overfit share, for every pipeline, P-ok included. In the sketch, in-sample boosting
  read P-mis on L1 at 1.5 to 4.6 SD, against a true 1.62, and cross-fitted boosting read -0.21 to
  1.20. Out-of-fold, `e_i` depends on other rows only, which are independent of `nu_i` given `W_i`.
  The fold-to-fold differences in the fitted model make `e` slightly dependent on the fold as well
  as on `W`. No pipeline can learn that part, and it adds only to the frozen term. A unit test
  carries an exact witness of the leak (section 10, T3).
- **Selection by log loss over a fixed library, including the user's learner.** The bias reading is
  informative to the extent that `e` carries the real propensity's structure. The most that can be
  claimed honestly is "the structure your data show". Out-of-fold log loss is the proper scoring
  rule for that claim. If the user's own propensity learner wins, the data show no structure
  beyond it, and the recovery line and the scope sentence say that the bias reading is then silent
  on the outcome model. A convex Super Learner combination was considered: it averages members and
  smooths, and its weights are less readable. Discrete selection keeps the winner's structure. This
  is open question 8.
- **Impute the other arm, rather than keep `Y` as `Y~(0)`.** Keeping `Y_i` as both potential
  outcomes, the placebo-like null, makes the generated outcome surface
  `mu0(W) = E[Y | W] = m0(0, W) + g0(W) taubar0(W)`. The term `g0 taubar0` is a propensity-shaped
  surface that a correctly specified outcome model does not contain. In the sketch P-ok read -0.23
  to -0.32 SD on L1 in all four samples, against a true value within 0.03 SD. The imputed design
  gives `E[Y~(a) | W] = m0(a, W) + (g0(W) - a)(taubar0(W) - tau_hat)`: the real arm surfaces, plus a
  residue that only the effect's heterogeneity produces. P-ok then read +0.10 and -0.05 SD on two
  samples.
- **A constant reference effect** (default) rather than a fitted CATE `tau_hat(W)`. A constant keeps
  `Delta_n = 0` on a continuous outcome and adds no fitted shape. It erases effect heterogeneity
  from the generated law (CATE `= tau_hat`). That is Advani, Kitagawa and Słoczyński's critique of
  the placebo design: it removes the misspecification that non-parallel outcome surfaces cause, so
  a regression that misses it looks unbiased (their section 3.2.2, read through a fetched summary;
  see section 12). In the sketch, P-mis's reading on L1 fell from 1.49 (outcome kept) to 1.08
  (imputed, constant), against a true 1.62. Part of what P-mis misses on L1 is effect
  heterogeneity (`A W1`, `A B2`). A fitted CATE restores heterogeneity as far as the reference
  learner finds it, at the cost of a noisy fitted shape. The pilot runs `effect="cate"` as a printed
  secondary arm so the choice is made on data (open question 1).
- **No two-sample realism tests.** `W` and the observed outcomes are real. The synthetic parts are
  the assignment, whose law is printed, and the imputed shift. The withdrawn `RealismTest` checked
  generated covariates and noise, which no longer exist.

### 2.6 What it cannot show (the scope sentence)

`SCOPE_SENTENCE` (new text):

> The readings describe your pipeline on your own rows with a new treatment drawn from a propensity
> model fitted to your treatment, and with each row's other potential outcome imputed by a
> reference effect, so the truth is known exactly. Your covariates and outcomes are real; the
> treatment assignment and the imputed outcomes are not. Your outcome model's error can show in
> the bias reading only through structure in the generated propensity that your propensity model
> misses: where your propensity model recovers it (see "propensity recovery"), the bias reading is
> silent about your outcome model, and the outcome-only line is the one to read. The generated law
> has no unmeasured confounding, its effect heterogeneity is the reference effect's, and its
> propensity is smoother than the real one wherever your data cannot show more structure, so a
> misspecified pipeline can read less biased here than on the real law. A reading whose interval
> lies wholly outside its band is strong evidence of a problem on a law like your data; a reading
> not shown inside its band is common even for a valid pipeline. Neither a pass nor the size of a
> reading bounds your pipeline's error on the real law.

What it cannot show, item by item, for `methods-learners.md` and `validation-methods.md`:

1. The propensity learner on the real propensity. The treatment is synthetic. Part A's calibration
   check reads the real propensity fit.
2. Outcome misfit along propensity structure the data cannot show.
3. Effect-heterogeneity misfit beyond the reference effect.
4. Unmeasured confounding, positivity worse than the clip, and the real effect.
5. It reads this sample. The readings are conditional on the fitted rows, and a pipeline whose
   propensity misses `e` carries a frozen part of random sign (2.3).

## 3. Rejected alternatives

| alternative | why rejected |
| --- | --- |
| (b) The learned plasmode with rougher generators, or a family of perturbed laws around the fitted surfaces | Its reading depends on an injected roughness with no calibration to the data. Too smooth reads P-mis as fine (rev 27). Too rough makes false alarms for any finite learner. A family's spread is a sensitivity to arbitrary perturbations, not the pipeline's error on a law like the data. It still needs smoothed covariates, a noise model and a Monte Carlo truth. Its first-order content is a residual-orthogonality test of the outcome learner, which the outcome-only line gives more directly. |
| (a, as stated) Keep `Y` as `Y~(0)` and add `tau(W)` or a flip, all rows reassigned | The surface becomes `E[Y | W]`, which carries `g0 taubar0` (2.5). That makes false alarms for correctly specified outcome models: P-ok read -0.25 SD in 4 of 4 L1 samples. Kept as `effect=0.0`'s idea only after imputation. |
| The placebo design: controls only, zero effect, logit propensity (Huber, Lechner and Wunsch 2013, as summarized in Advani et al. sec. 2.1) | It drops the treated rows, and with them the treated arm's surface and noise (Advani et al. sec. 3.2.1). Its main-terms logit propensity is exactly the double-robustness trap of 1.1. Advani et al. sec. 5.1 report its absolute-bias rankings as worse than random on their benchmark. |
| Keep the real `(W, A)`, construct the outcome (treatment-real plasmode) | This is symmetric to the chosen design, with the constructed nuisance on the outcome side. It needs a learned or declared outcome surface and a noise model, which brings back rev 27's smoothing and the residual pool. A binary outcome has the same learning-from-binary-labels problem that sank L2. |
| Bootstrap or `m`-out-of-`n` resampling of rows, to get superpopulation draws | A bootstrap duplicates rows across folds, and with the real outcome kept, a copy carries the row's own noise: memorizing learners are flattered (`plan.md` 2.1's reason). Subsamples of `m < n` change the pipeline's `n`, and they shrink the frozen term and the misspecification signal by the same factor (2.3, item 2), so the ratio of signal to frozen noise is not improved. |
| Worst case over propensities in a likelihood confidence set | The adversarial direction is the outcome residual itself, an overfit. A smoothness ball makes it a residual test. It is not a reading of the pipeline's error, and its size has no calibration. |
| Negative-control outcomes or exposures | They need a variable the user knows to be unaffected, so they cannot be a default. They could be a later, separate check. |
| (c) Readings only, with no bands | Adopted in part. The outcome-only, recovery and frozen-scale lines carry no verdict. If section 6 shows the SE ratio cannot see P-ins, the SE ratio ships as a reading without a verdict. Bias and coverage keep their bands only if the pilot passes. |

## 4. Public API (relative to `283903c6`)

**Removed for good** (never merged; nothing to migrate): `LearnedLaw`, `Generator`,
`FrozenLearnedLaw`, `LawTruth`, `RealismTest`, the `learned_plasmode` test name, the `learned_law=`
keyword, `SIBLING_EPSILON`, `TRUTH_KAPPA`, `TRUTH_MAX_POINTS`, `TRUTH_MAX_SECONDS`, `TRUTH_CHUNK`,
`ATOM_SHARE`, `DISCRETE_LEVELS`, `REALISM_SENTENCE`, the covariate sampler, the residual pool, the
streamed population truth, `smoothed_target_refusal`, `row_order_refusal`, and the
`band_readings(truth_in_coverage=)` keyword.

**Added** (`src/cleverly/validation/_reassignment.py`, plus `_reassignment_test.py` for the
refutation, mirroring the old split):

```python
@dataclass(frozen=True)
class ReassignmentLaw:
    propensity: Any = None          # None: select by out-of-fold log loss over `library`;
                                    # a learner: cross-fit that learner only
    library: tuple[tuple[str, Any], ...] | None = None  # None: the default four plus "yours"
    folds: int = 10
    effect: Literal["constant", "cate"] | float = "constant"   # float: 0.0 only in A3
    reference_learner: Any = None   # None: HistGradientBoosting per arm

    def fit(self, result, *, seed: int = 0) -> FrozenReassignment: ...

@dataclass(frozen=True, eq=False)
class FrozenReassignment:
    propensity: np.ndarray          # e, clipped, one per row
    selection: PropensitySelection  # learner names, out-of-fold log losses, chosen, clip share
    reference_effect: float         # tau_hat, or (P0_hat, P1_hat) for a binary outcome
    unit_means: np.ndarray          # (n, 2) m_{a i}
    def truth(self, estimand: str) -> float: ...           # exact; reading scale via target.ratio
    def unit_variance(self, estimand: str) -> float: ...   # Delta_n
    def draw(self, seed: int) -> CausalData: ...

@dataclass(frozen=True)
class PropensitySelection:
    names: tuple[str, ...]
    log_loss: tuple[float, ...]
    chosen: str
    clipped_share: float
```

- `refute(result, tests=("reassignment",), reassignment=ReassignmentLaw(...), n_replicates=400)`.
  `"reassignment"` joins `_KNOWN_TESTS` and `_GENERATED_TESTS` (`refute.py:851,866`),
  `CHECKPOINTED_TESTS`, `_planned_refits` (`R` refits, plus the selection's `5 K` fits and the
  reference's `2 K`), and the vocabulary. It returns one `RefutationTest` whose readings carry no
  generator label. Its `extras` hold the descriptive lines of 2.4, and `scope_sentence` holds 2.6.
- `result.diagnostics.learners(checks=(..., "reassignment"), n_replicates=400)`: an opt-in check
  that replaces the withdrawn `plasmode` check, with `planned_fits` shown first.
- `band_readings(..., unit_variance: float = 0.0, jitter_seed: int | None = None)`. `unit_variance`
  enters the SE-ratio denominator and the coverage jitter (2.3, items 3 and 4). The existing
  generated tests pass 0 and are unchanged.
- `ReassignmentLaw`, `FrozenReassignment` and `PropensitySelection` are exported from
  `cleverly.validation` and listed in `docs/api/sensitivity-validation.md` and
  `object-index.rst`.

## 5. Refusals

- **Not a TMLE fit:** `API_REDIRECTION`, as `learner_tools_refusal` does today.
- **Weighted fit:** `IMPLEMENTATION_GAP`, roadmap X82. Text: "reassignment keeps each row once, and
  a weighted fit's rows describe a reweighted law that a reassigned treatment does not follow."
- **Categorical arm (three or more):**
  `IMPLEMENTATION_GAP`, X130. Text: "the reassignment law imputes one other arm per row with one
  reference effect; more arms need an effect per arm pair and a multinomial selection, which A3
  does not build."
- **Continuous treatment, missing outcome or treatment, intermediate, or clustered fit:**
  `IMPLEMENTATION_GAP`, X130, Part B. Text: "the reassignment law for <structure> is Part B of
  X130; until it ships, the declared-process plasmode (`tests=("plasmode",)`) runs on this fit."
- **Outcome family other than Gaussian or binomial (counts, survival):** `IMPLEMENTATION_GAP`, X130.
  Text: "a shift by a reference effect does not keep a count's support; the imputation for
  <family> is not built."
- **Target outside the levels, ATE, ATT, ATC, RR and OR** (natural course, interventions, tilts,
  MSM, strata are allowed only if Eric answers open question 2 so): `IMPLEMENTATION_GAP`, X130.
  Text: "the reassignment readings are derived for targets linear in the two arm means; <kind> is
  not covered by its pilot or study."
- **Binary outcome with a reference arm mean of 0 or 1:** `INVALID_DECLARATION`. Text: "the
  binary imputation needs both reference arm means strictly between 0 and 1; arm <a> is <value>."
- **`effect` other than "constant", "cate" or 0.0, or "cate" on a binary outcome:**
  `INVALID_DECLARATION`.
- **A library member without `predict_proba`:** `INVALID_DECLARATION`, the withdrawn code's text.
- **Fewer than `_MINIMUM_BAND_DRAWS` replicates:** refused, and between that and `minimum_draws`
  the readings print at `L1`, as today.

## 6. The separating pilot (declared before any study)

**Purpose.** Show, on each declared law, that the readings separate P-ok from P-mis and keep a
substantial part of P-mis's error. Measure the design's false-alarm channel (P-qg) and the SE
ratio's sight of a short SE (P-ins). No study is declared unless the gates hold.

**Laws.** L1 (continuous) and L2 (binary, `c1 = 0.5` as phase 0 chose), from
`tests/studies/_learner_assessment_laws.py`, unchanged. `n = 1000`. The `n = 4000` cell goes to the
study (section 8).

**Pipelines.**

- P-ok, P-mis and P-ins: as declared (`PIPELINES`).
- **P-qg (new):** P-par's outcome learner on L1's own basis (least squares on L1, logistic on L2,
  where the logit is linear in that basis), with P-mis's main-terms logistic propensity. On both
  real laws it is correct by its outcome model, a doubly robust valid pipeline whose propensity
  misses the real one, so it is the witness for the frozen-term channel of 2.3.
  - Entry: its direct simulation (`R = 2000` per law at `n = 1000`) puts each reading's 95%
    interval inside its band.
  - If it fails entry, it leaves the pilot and that is reported.

True values for P-ok, P-mis and P-ins come from phase 0. P-mis's bias is 1.62 SD on L1 and 0.68 SD
on L2. P-ins's SE ratio is 0.577 and 0.569.

**Design per sample.** The real samples are `draw_law(law, 1000, seed)` with fresh seeds under a
stream label `a3-pilot`, disjoint from phase 0 and Part A, and a smoke never touches them.

- O = 30 samples each for P-ok, P-mis and P-qg, and O = 10 for P-ins, per law.
- On each sample the tool runs as shipped: `ReassignmentLaw()` defaults, `R = 400`.
- Secondary arm, printed and gating nothing: `effect="cate"` (L1 only) for P-ok and P-mis on
  10 samples each.

**Events.** A *confident fail* is a licensed reading whose 95% interval lies wholly outside its
band. It is *right-signed* for P-mis when it is the bias above its band or coverage below its band.

**Gates** (each law separately). Clopper-Pearson two-sided 95% bounds; figures for `O = 30`.

- **S1, detection.** P-mis's right-signed confident-fail count has its lower bound at least 0.5,
  that is, at least 21 of 30. Power if the true rate is 0.75 is 0.80; at 0.8 it is 0.94.
- **S2, false alarms.** P-ok's confident-fail count (any reading) is at most 2 of 30 (upper bound
  0.221). P(pass) is 0.94 at a true rate of 0.03 and 0.81 at 0.05.
- **S3, separation.** P-mis's lower bound (S1) exceeds P-ok's upper bound.
- **S4, the error is kept, not just flagged.** P-mis's mean bias reading over its 30 samples has a
  95% t-interval whose lower end is at least one third of its true bias: 0.54 SD on L1 and
  0.23 SD on L2. The withdrawn tool's mean was -0.07 on L2, so this gate is what separates "keeps
  the error" from "flags by noise". The fraction itself, with its interval, is printed and goes
  into the docs. The docs never claim it bounds the bias.
- **S5, false-alarm channel.** P-qg's confident-fail count is at most 2 of 30, the same cap as S2.
- **S6, the SE ratio.** P-ins's SE-ratio reading lies wholly below its band in at least 7 of 10
  samples. If not, the SE ratio ships as a reading with no verdict. A3 still proceeds on bias and
  coverage.

**Mutation controls**, each of which must fail as stated. They use no new pipelines.

- **(m1)** Truth replaced by the mean of the tool's own refits, so the bias reads 0: P-mis fails S1
  on the bias reading. Coverage is printed. No new fits.
- **(m2)** The propensity replaced by the cross-fitted main-terms logistic, P-mis's own class (the
  double-robustness trap): P-mis fails S1 and S4 on both laws. P-mis refits only: 2 × 30 × 400.
- **(m3)** The jitter removed: on L2, P-ok's SE ratio moves by the predicted `Delta_n` factor, to
  within its Monte Carlo error. This is a check that the correction is wired, from the same refits.

**Decision rule.**

- All of S1 to S5 hold on both laws: A3 proceeds to the implementation review and the study
  declaration (section 8). S6 decides the SE ratio's verdict.
- S1, S3 or S4 fails on a law: the tool does not ship bias or coverage verdicts for that outcome
  type. The measured rates go to Eric with two options, a readings-only release with the measured
  rates quoted, or withdrawal for that type. No law, pipeline, band or library changes after the
  data are seen, except under a fresh declaration that says what changed and why (`guide/studies.md`,
  "Never game").
- S2 fails: P-ok's failing readings are diagnosed first. The likely causes are the imputation
  residue (the `cate` arm shows whether it is) or the selected propensity's class. Any fix
  re-pilots under a fresh declaration.
- S5 fails: the declared fallback runs under a fresh declaration. It adds the frozen scale of 2.4
  to the bias interval in quadrature, and re-reads S1 to S5 on new samples. The P-mis power loss
  that causes is reported.

**What is printed.**

- Every sample's three readings with places, the descriptive lines and the selection table.
- P-ok's mean readings against its phase 0 values (its fidelity), with no rule.
- The `cate` arm's readings.
- The between-sample SD of each reading.

**CPU estimate** (timings from the sketch: P-ok 1.5 s per fit on L1 and 0.9 s on L2, P-mis
0.04 s, P-qg about 0.05 s; P-ins assumed about 1 s, measured in the smoke):

| piece | fits | CPU-h |
| --- | --- | --- |
| P-ok, 2 laws × 30 × 400 | 24,000 | 8.0 |
| P-mis, 2 × 30 × 400 | 24,000 | 0.3 |
| P-qg, 2 × 30 × 400, plus its direct simulation 2 × 2000 | 28,000 | 0.4 |
| P-ins, 2 × 10 × 400 | 8,000 | 2.2 |
| (m2), P-mis 2 × 30 × 400 | 24,000 | 0.3 |
| `cate` arm, P-ok and P-mis, L1, 10 × 400 each | 8,000 | 1.7 |
| selection (5 learners × 10 folds) and reference AIPW per sample, 220 samples | | about 0.8 |
| smoke (scale 0.01) | | 0.2 |
| total | | about 14 |

That is about 3.5 hours of wall time on 4 cores. The pilot script and its outputs go to the project
files under `x130/a3-pilot/`, with `run.py`, one `jsonl` per law and pipeline, and `summary.txt`.

## 7. Pilot sketch (run for this plan; not a declared pilot)

Run in `/tmp/claude-0/a3-pilot/` (`pilot.py`, `pilot2.py`, `pilot3.py`; outputs `*.jsonl`) on the
declared laws at `n = 1000`, real-sample seeds 401 to 404. About 25 CPU-minutes. It used the
current study pipelines through `_learner_assessment_laws.fit` and `EquivalenceBands` readings.
`R = 200` for P-mis and `R = 100` for P-ok, so its intervals are wider than the tool's.

It ran the null-plus-shift construction, not the imputed one, except where noted:

- L1: `Y~ = Y + 1.25 A~`, a constant 1.25 added to the observed outcome.
- L2: `Y~ = Y`, the null.
- The binary imputation of 2.1 was not sketched.

| cell | P-mis bias readings by sample (SD) | confident fails |
| --- | --- | --- |
| L1, `e = g0` (oracle) | 1.62, 1.57, 1.58, 1.78 | 4 of 4 |
| L1, `e` pairwise, in sample | 2.27, 1.22, 1.11, 1.83 | 4 of 4 |
| L1, `e` pairwise, cross-fitted (the selected learner) | 2.11, 1.05, 0.74, 2.06 | 4 of 4 |
| L1, `e` boosting, in sample | 1.54, 2.13, 4.64, 3.01 | 4 of 4, over-read (leak, 2.5) |
| L1, `e` boosting, cross-fitted | 1.20, -0.21, 0.93, 0.96 | 3 of 4 |
| L1, `e` additive spline, in sample / cross-fitted | 0.06, -0.07, 0.97, 0.10 / -0.01, -0.37, 0.48, -0.29 | 1 / 2 of 4 (the -0.37 is wrong-signed) |
| L1, `e` main terms | -0.22, -0.15, -0.05, 0.00 | 0 of 4 |
| L1, imputed constant effect, `e` selected | 1.86, 0.70, 0.39, 1.36 | 4 of 4 |
| L2, `e = g0` (oracle) | 0.83, 0.48, 0.81, 0.71 | 4 of 4 |
| L2, `e` pairwise, cross-fitted (selected) | 0.79, 0.05, 0.50, 0.53 | 3 of 4 |
| L2, `e` boosting, cross-fitted | 0.32, 0.25, 0.51, 0.20 | 1 of 4 |
| L2, `e` additive spline, cross-fitted | -0.00, 0.02, 0.41, 0.05 | 1 of 4 |
| L2, `e` main terms | 0.09, -0.02, 0.03, 0.04 | 0 of 4 |

P-ok, with `e` selected (pairwise, cross-fitted):

| law | construction | bias readings by sample (SD) | SE ratio | coverage | confident fails |
| --- | --- | --- | --- | --- | --- |
| L1 | observed outcome plus 1.25 | -0.23, -0.24, -0.32, -0.23 | 1.08 to 1.25 | 0.92 to 0.97 | 0 of 4; every bias interval crossed the -0.2 edge |
| L1 | imputed, constant effect (samples 401, 403) | +0.10, -0.05 | 1.01, 1.11 | 0.92, 0.96 | 0 of 2 |
| L2 | observed outcome, null | -0.11, -0.15, +0.01, -0.01 | 1.02 to 1.07 | 0.93 to 0.95 | 0 of 4 |

What the sketch supports:

1. Keeping the real outcome with the true propensity reproduces P-mis's error. The oracle's
   between-sample SD is 0.10 (L1) and 0.16 (L2). So most of the spread under a fitted `e` comes
   from estimating `e` from `n` binary labels.
2. Double robustness through the generated propensity is the failure mechanism (1.1).
3. Cross-fitting is necessary (in-sample boosting over-reads).
4. Imputing the other arm removes P-ok's L1 bias under the observed-outcome construction, on 2
   samples.

What it does not support:

- Any rate. There are 4 samples per cell.
- The binary imputation, which was not run.
- P-qg and P-ins, which were not run.
- `n = 4000`.

L2 sample 402 read P-mis at 0.05 SD with the selected `e`, against 0.48 with the oracle. Per-sample
detection on L2 is uncertain, and S1's power on L2 is the pilot's main risk.

## 8. The later study (outline; declared only if section 6 passes)

`learner-assessment-reassignment` follows the refuter-calibration pattern, with the design review
of `guide/studies.md`, a smoke, a runner brief and registration. Fresh seed streams.

- **Cell R1, separation** on L1 and L2 at `n = 1000` and `4000`.
  - O = 80 for P-ok, and 30 each for P-mis and P-qg.
  - Rules: S1 to S5 at the study's `O`, with P-ok's false-alarm cap recomputed from the binomial at
    `O = 80`.
  - P-mis's mean-reading fraction (S4) is printed with its interval for each cell.
- **Cell R2, the SE-ratio reading** (P-ins, `O = 30` per law at `n = 1000`): S6's rule. It is run
  only if the pilot kept the SE-ratio verdict.
- **Cell R3, controls**: (m1) and (m2) on every cell, and (m3) on L2.
- **Fidelity, printed:** P-ok's readings against its phase 0 direct simulation, with no rule.
  Phase 0's control (a) showed P-ok sits within `delta` of nominal on most cells, which leaves a
  fidelity rule with little power (review 20, m1).
- **Publication policy** `"reporting"`. A red cell follows the red-cell procedure.
- **Budget** (P-ok at `n = 4000` taken as about 5 s per fit; the smoke measures it):

  | `n` | piece | CPU-h |
  | --- | --- | --- |
  | 1000 | P-ok | 21 |
  | 1000 | P-ins | 7 |
  | 1000 | others | 2 |
  | 4000 | P-ok | 89 |
  | 4000 | P-qg and P-mis | about 3 |
  | | **total** | **about 120** |

  `O = 40` for P-ok at `n = 4000` would halve its share (open question 7).
- **CI.** The study's tests join the tier lists (`tests/tiers.py`) and `tests/ci-budget.json`. The
  validation grid row is recomputed from committed artifacts.

## 9. Docs claims (after the study; only what it measured)

- **`methods-learners.md`, "Choosing and checking learners"**, adds the reassignment check after
  `learners()`. One paragraph says what it keeps (rows, covariates, outcomes) and what it makes up
  (the treatment, the other arm's outcome). It gives the scope sentence's three limits, in this
  order:
  1. outcome error shows only through propensity structure the pipeline misses, so read the
     recovery and outcome-only lines;
  2. the propensity is smoother than the real one where the data cannot show more;
  3. effect heterogeneity is the reference's.

  It states the study's measured rates: P-mis's confident-fail share, P-ok's and P-qg's false-alarm
  shares with their intervals, and P-mis's mean-reading fraction. It cites Advani et al. on the
  limits of empirically calibrated simulations, but only after the first-hand reading of
  section 12.
- **`validation-methods.md`** gets a technical section:
  - the construction (2.1);
  - the exact truth (2.2);
  - identities (I1) and (I2) and the three consequences (2.3), including the frozen term and the
    `Delta_n` correction, as this plan's derivation;
  - the readings and the ideal pass rate;
  - the leak argument for cross-fitting;
  - the refuter-table row.
- **`refutation.md`**: "Check against a known answer" gains `reassignment`, and "Every test and
  argument" gains `reassignment=`.
- **`nuisance-learners.md`**: the tool list gains the check, and the rev 27 sentence about the
  withdrawn plasmode is replaced by one about A3's reassignment check.
- **`scope-and-refusals.md`**: section 5's refusals. **`evidence.md`**: the study's instrument.
- **API**: `sensitivity-validation.md`, `object-index.rst` and `results-assessment.md` (the
  `learners()` check).
- **`docs/references.md`**: Advani et al. (after the first-hand reading). Franklin et al. stays.
- **`roadmap.md`**: the X130 entry lists A3 with its PR.
- The handoff runs `python -m tests.docs_impact --worktree` and fixes what it lists.

## 10. Tests (unit, fast tier; each with a nonzero witness)

- **T1 exact truth.** On a small fit, the truth equals the brute-force finite sum for continuous
  (clipped and unclipped), binary in both effect directions, ATT, RR and OR. Witnesses: the
  imputation's sign flipped (`A - a` for `a - A`) moves the continuous truth by `2 tau_hat` and fails
  the test; a thinning ratio inverted fails the binary case.
- **T2 identities.** For `n = 8`, enumerate all 256 assignments and check (I1) and (I2) exactly
  with an arbitrary `Q`. With `g = e`, `b = 0`; with `g ≠ e`, a nonzero `b` witness.
- **T3 leak witness.** Exact expectation over assignments on a constructed law: an in-sample `e`
  that uses `A_i` produces a nonzero conditional bias for an oracle-`Q` AIPW, and the cross-fitted
  `e` produces none.
- **T4 the SE excess.** By enumeration, `E[(1/n^2) sum D*_i^2] = V_c + Delta_n` when `g = e`. The
  `band_readings(unit_variance=)` ratio and jitter match it, and `unit_variance=0` reproduces
  today's readings bit for bit.
- **T5 draws.** Row order, every non-treatment and non-outcome field and the declarations are
  kept. Both arms appear. The draws are seeded and reproducible.
- **T6 selection.** Picks the smallest out-of-fold log loss. The user's learner appears as
  "yours". A known mechanism skips selection.
- **T7 refusals.** One per bullet of section 5, each checking its text and reason.
- **T8 summary.** The summary contract of the existing generated tests (fixtures in
  `tests/unit/summary_fixtures/`), with the scope sentence and the descriptive lines.

## 11. Open questions for Eric

1. **Effect default.** Continuous outcomes default to a constant reference effect, which loses
   effect-heterogeneity misfit (2.5). `"cate"` is offered and piloted as a printed arm. Should the
   default switch to `"cate"` if its P-ok false-alarm count meets S2 and P-mis's S4 fraction rises?
   Recommendation: yes, decided on the pilot's printed arm under the rule stated now.
2. **Targets in A3.** Levels, ATE, ATT, ATC, RR and OR only, or every `PointTarget`? The truth is
   exact for all of them, including row-indexed interventions, but the pilot and study read the
   ATE. Recommendation: the six, with the rest refused until a study reads one.
3. **Gate levels.** S1's lower bound of 0.5, S2's and S5's cap of 2 of 30, and S4's one third.
   They are proposed now, after a 4-sample sketch that this plan reports in full (section 7).
   Accept as declared, or set others before the pilot?
4. **S5 fallback.** If the frozen term causes false alarms on P-qg, should the bias interval widen
   by the frozen scale (the declared fallback, costing P-mis power), or should bias ship as a
   reading without a verdict?
5. **Name.** `reassignment`, with `ReassignmentLaw`. Alternatives: `treatment_plasmode`,
   `outcome_kept_plasmode`.
6. **Verdict field.** Keep `passed`, which means the readings are inside their bands, as the
   generated tests do, or report places only?
7. **The study's size at `n = 4000`.** `O = 80` for P-ok, about 120 CPU-h in all, or `O = 40`,
   about 75 CPU-h.
8. **Library.** Fixed four plus the user's learner, by discrete out-of-fold log loss.
   Alternatively, a convex Super Learner, or no user learner in the library.
9. **Part B, C and D.** Their learned-law pieces wait for A3 (`plan.md` rev 27). The reassignment
   idea extends to a continuous treatment, with a cross-fitted conditional density for the new
   dose and a shift for the imputed outcome, and to the longitudinal nodes. Each would be a plan
   revision of its own part. Confirm that A3 covers point binary arms only.

## 12. Sources

**Read, through a fetched summary of the PDF.** This is not a full first-hand reading, so it
must be re-read before review.

- Advani, Kitagawa and Słoczyński, "Mostly Harmless Simulations? Using Monte Carlo Studies for
  Estimator Selection", arXiv 1809.09527v2 (17 Apr 2019). Taken:
  - sec. 2.1: the placebo design keeps control rows only, with a logit propensity from the original
    data and zero effect;
  - sec. 3.2.1: the treated arm's variance is not replicated;
  - sec. 3.2.2: the placebo removes misspecification from non-parallel outcome equations, so OLS
    looks unbiased;
  - sec. 5.1: absolute-bias selection worse than random on their benchmark, MSE better.

  The plan's own sources [1] to [6] (`sources.md`) are used only as `plan.md` uses them.

**Unread sources** (named, not cited from memory; the plan's derivations do not rest on them):

- Huber, Lechner and Wunsch (2013), "The performance of estimators based on the propensity
  score", *Journal of Econometrics*. The placebo design's original statement.
- Knaus, Lechner and Strittmatter (2021), empirical Monte Carlo evidence for heterogeneous effects,
  *The Econometrics Journal*. A placebo design with effect heterogeneity, relevant to open
  question 1.
- Abadie, Athey, Imbens and Wooldridge (2020), "Sampling-based versus design-based uncertainty in
  regression analysis", *Econometrica*. Relevant to the conditional readings and the `Delta_n`
  correction.
- Imbens (2004), the review of average-effect estimation under exogeneity, *Review of Economics
  and Statistics*. The conditional average treatment effect and its variance.
- Neyman (1923, transl. 1990) on the conservative finite-population variance. The `Delta_n` term is
  its analogue here.
- The full text of Advani et al., for its sec. 3 conditions, and its published version (*Journal
  of Applied Econometrics*, locators not verified).
