# X130 Part A3: the reassignment plasmode (plan)

Rev A3-2, 2026-12-02. Code is cited at cleverly-tmle main `f87df5c7` (main is now `d502d02d`, a
docs-only change; the cited lines are unchanged). The withdrawn shapes are at `283903c6`
(`_learned_law.py`, `_learned_plasmode.py`). This file plans A3 only. It does not edit `plan.md`,
whose rev 27 paragraph withdrew the learned plasmode and asked for this redesign. A3's rule from
rev 27 governs here: the design must keep the pipeline's error on the generated law, and it must
pass a pilot that separates an adequate pipeline from a misspecified one before any study is
declared. A tool that marks a broken pipeline as fine is worse than one that is underpowered, so
reporting only what can be read honestly is acceptable.

The three principles in `plan.md`'s header frame everything below: users bring and validate their
own learners, and this tool reads their pipeline without a verdict that a learner is adequate.
Estimators stay TMLE.

## Changes from A3-1

Review 1 (`plan-review-A3-1.md`: amend, then implement; 1 blocker, 5 majors, 7 minors, 5 nits) and
the thread's decisions on the open questions drive this revision. Its remediation table records
each finding's disposition. In short:

- **B1.** Every reading now carries the sample-level variance `U_n`, not only `Delta_n`. That is
  the bias half-width, the SE-ratio denominator and the coverage jitter (2.3, 2.4). The "one
  false-alarm channel ... small" language is gone.
- **M1.** A new pipeline, **P-ok2**, is the false-alarm witness. It has P-ok's outcome Super
  Learner and a shallow boosted propensity that is not the selected class. It enters by direct
  simulation.
- **M2.** The count is corrected to 4 distinct data sets, not 8. A printed stress arm drops the
  pairwise member from the library, and the docs claim is narrowed.
- **M3.** No bias or coverage verdict is given when "yours" is selected or ties within one paired
  SE. The selection table prints paired SEs.
- **M4.** The SE ratio is read against `sqrt(s^2 + U_n)`. If S6 fails, the SE question goes to the
  X129 full-refit bootstrap.
- **M5.** The gates are re-declared, with a pass probability per gate and for the family. The
  mutation controls are ones that can fail. S3 is dropped as implied by the others.
- **Minors and nits.** All are fixed or answered in place. Section 0 leads with the shipped
  construction.
- **Thread decisions.**
  - Binary outcomes get readings only. Eric chose this (option A, 2026-12-02 02:45Z). The pilot
    measures binary detection at `n = 1000` and `4000`, with no gate.
  - A3 ships the levels, ATE, ATT, ATC, RR and OR, and refuses the other point targets with a
    reason.
  - A3 covers point binary treatments only.
  - `passed` exists only where a verdict exists, and is `None` elsewhere.
- **New evidence.** Section 7.2 reports this revision's checks, about 34 CPU-minutes in all.

## 0. Decision in one paragraph

Replace the learned plasmode, which generated both nuisances, with a **reassignment plasmode**.
It keeps every fitted row's covariates and observed outcome, in place and once each. It draws a new
treatment for each row from a cross-fitted propensity model of the real treatment, chosen by
out-of-fold log loss. The other arm's outcome is imputed by a one-parameter shift: a constant
reference effect for a continuous outcome, and a constant-ratio flip for a binary one. So the
outcome surface, its noise and the covariate law are the data's own. The truth is an exact finite
sum over the rows, and every row-indexed declaration stays valid. All three readings add back the
sample-level variance `U_n` that a conditional design withholds. Continuous outcomes get bias and
coverage verdicts, subject to the pilot. Binary outcomes get readings only.

Evidence on the shipped construction (imputed other arm, cross-fitted selected `e`, `R = 400`,
`n = 1000`):

| | L1, P-mis (true bias 1.62 SD) | L2, P-mis (true 0.68 SD) | P-qg (valid on the real law) |
| --- | --- | --- | --- |
| mean bias reading, 12 samples (review 1) | 1.37 (SD 0.46) | 0.42 (SD 0.27) | 0.01 (L1), -0.08 (L2) |
| confident fails, plain interval | 12 of 12 | 8 of 12 | 5 of 24 (false alarms) |
| confident fails, with `U_n` | 11 of 12 | 2 of 12 | 0 of 24 (limit-based); 0 of 12 (refit-based, section 7.2) |

`U_n` removes P-qg's false alarms and keeps L1 detection. On L2 at `n = 1000`, detection falls to
2 of 12, which is why binary outcomes print readings only. Detection also depends on the library
holding the real propensity's class. Without the pairwise member, selection lands on main terms
and P-mis reads about 0 (section 7.2, stress arm). The pilot (section 6, about 19.5 CPU-h) decides
the continuous verdicts and measures binary separation by sample size.

## 1. Why the learned plasmode failed, and the constraint every redesign faces

### 1.1 The mechanism: the bias of a TMLE is a product, and the generated propensity decides it

For the ATE, the pipeline's error on any law with propensity `e` and outcome means `m_a` is
governed by the doubly robust remainder

`Rem2(Q, g) = E[(e - g)(W) {(m_1 - Q_1)(W)/g(W) + (m_0 - Q_0)(W)/(1 - g(W))}]`,

evaluated at the pipeline's nuisance limits `(Q, g)`. This is the standard identity
`psi(Q) + P D*(Q, g) - psi = Rem2(Q, g)`. A finite-population version is derived in 2.3 and holds
exactly there. A pipeline with a misspecified outcome model (P-mis) shows bias on a generated law
only where the generated propensity holds structure that the pipeline's propensity learner misses.

Rev 27 guessed that the generators' outcomes were too smooth. A diagnostic sketch (section 7.1)
shows that the propensity side decides it. It keeps the real outcome (`Y + 1.25 A~` on L1, the null
on L2) rather than imputing it, which is not the shipped construction:

| diagnostic (not shipped): P-mis bias reading (SD), real outcome kept, `n = 1000`, 4 samples per cell (4 distinct `(W, A)` data sets, shared by L1 and L2) | L1 (true 1.62) | L2 (true 0.68) |
| --- | --- | --- |
| true propensity `g0` | 1.64 (SD between samples 0.10) | 0.71 (0.16) |
| additive spline logistic (the withdrawn `smooth` generator's propensity class), cross-fitted | -0.05 | 0.12 |
| main-terms logistic (P-mis's own class), in sample | -0.10 | 0.04 |
| pairwise logistic, cross-fitted (selected by log loss on each of the 4 data sets) | 1.49 | 0.47 |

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
which nuisance to construct, how to make it as informative as the data allow, and how to tell the
user when the reading is blind. Sections 2 and 3 answer it: construct the propensity, because a
binary treatment needs no noise model and the truth does not depend on it. The propensity is
fitted to the real treatment with the most structure the data support, cross-fitted so it cannot
leak, and the tool reports how much of it the pipeline recovered. The cost is that the reading's
sensitivity depends on whether the library can represent the real propensity, which the user
cannot check (M2; section 7.2's stress arm).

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

   The learner with the smallest out-of-fold log loss is chosen. Its out-of-fold predictions,
   clipped to the fit's `g` bounds, are `e_i`. When the fit records no bounds, the clip is
   `PLASMODE_G_BOUNDS = (0.01, 0.99)` (`_point_generated.py:22`). The TMLE default
   `5/(sqrt(n) log n)` is 0.0229 at `n = 1000`, and section 7.2 used it.

   The table also records, for every member, the paired SE of its log-loss difference from the
   chosen one: the SD of the per-row loss differences over `sqrt(n)` (M3).

   A fit that declares a known mechanism uses the mechanism itself, and no selection runs. A user
   may pass one learner, which is cross-fitted the same way, or a library. "Yours" is always
   cross-fitted and scored, even then, so M3's rule (2.4) can apply. An array of probabilities is
   not accepted, because the tool cannot check that it is out of sample (2.5).
3. **Reference effect.** This is a scalar that sets the size of the imputed shift. It comes from a
   cross-fitted AIPW of the two arm means, `P0_hat` and `P1_hat`, using `e` and a reference outcome
   learner. The default learner is `HistGradientBoostingRegressor`, or
   `HistGradientBoostingClassifier`, per arm, over `K` folds. It uses neither the user's pipeline
   nor its estimate. For a binary outcome, an AIPW arm mean outside `(0, 1)` falls back to that
   arm's cross-fitted plug-in mean. The plug-in is reported and, if it is also at 0 or 1, refused
   (section 5). Section 7.1's sketch used a T-learner plug-in instead (m6). Review 1 and section
   7.2 use the AIPW.
4. **Potential outcomes.** Each row keeps its observed outcome as its potential outcome under its
   real arm, and the other arm is imputed:
   - **Continuous.** `Y~_i(a) = Y_i + (a - A_i) tau_hat`, with `tau_hat = P1_hat - P0_hat`. If the fit
     declares outcome bounds (`q_bounds`), each `Y~_i(a)` is clipped to them, and the truth uses
     the clipped values. The unit effect is `tau_hat` for every unclipped row. The generated
     surfaces are `E[Y~(a) | W] = m0(a, W) + (g0(W) - a)(taubar0(W) - tau_hat)`, so the generated
     CATE is exactly `tau_hat`.
   - **Binary, with `P1_hat >= P0_hat`.** A real treated row keeps `Y~(1) = Y`, and gets
     `Y~(0) = Y T` with `T ~ Bernoulli(P0_hat / P1_hat)`: events are thinned at a constant ratio.
     A real control row keeps `Y~(0) = Y`, and gets `Y~(1) = max(Y, U)` with
     `U ~ Bernoulli((P1_hat - P0_hat) / (1 - P0_hat))`: non-events flip up at a constant rate.
     With `P1_hat < P0_hat` the roles mirror: a treated row's non-events flip up toward `Y~(0)` at
     rate `(P0_hat - P1_hat) / (1 - P1_hat)`, and a control row's events are thinned toward `Y~(1)`
     at ratio `P1_hat / P0_hat`. The flips are drawn fresh on each replicate. Each row's expected
     potential outcomes `m_{a i} = E[Y~_i(a)]` are known in closed form.
   - **The generated binary CATE is propensity-shaped (m3).** With `P1_hat >= P0_hat` and real arm
     risks `m0(a, W)`, it is
     `g0(W) m0(1, W) (1 - P0_hat/P1_hat) + (1 - g0(W)) (1 - m0(0, W)) u`, with
     `u = (P1_hat - P0_hat)/(1 - P0_hat)`. Its heterogeneity follows `g0`, not the real effect
     modification. When `g_hat ≈ e` this does no harm, because `b = 0`. Otherwise a binary
     pipeline's effect-modification misfit is read against this CATE, not the real one (2.6,
     item 3).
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
means. Write `taubar_i = m_{1i} - m_{0i}` and `pbar = (1/n) sum_i e_i`.

- **ATE:** `psi_n = (1/n) sum_i taubar_i`. With a continuous outcome and no clipping this is exactly
  `tau_hat`.
- **Arm level `a`:** `(1/n) sum_i m_{ai}`.
- **RR and OR:** the ratio, or odds ratio, of the two arm levels, read on the log scale as
  `refute` does.
- **ATT:** `sum_i e_i taubar_i / sum_i e_i`. **ATC:** `sum_i (1 - e_i) taubar_i / sum_i (1 - e_i)`.
  These are the expected-weight forms of the treated and control populations under the assignment
  law, as in Advani et al. sec. 4.2's constructed population (`Pr(D=1)^{-1} E[e(x)(Y(1) - Y(0))]`).

Each is a finite sum. `PointTarget.truth` (`_point_generated.py:489`) already computes these from
per-row arm means, a population weight and a mixture. The tool passes `m_{ai}` as the arm means and
`e` as the mechanism, so no new truth code is needed for these kinds. There is no Monte Carlo term:
no population stream, no ceiling, and no `truth_in_coverage` keyword. The rows keep their order, so
a target whose declaration closes over per-row arrays of the fit stays valid. The withdrawn design
had to refuse those targets (`row_order_refusal`).

### 2.3 First-order theory (derivations)

Condition on the fitted data `S`. Unit `i` has an independent assignment `A~_i ~ Bernoulli(e_i)`
and an independent potential-outcome pair with means `(m_{0i}, m_{1i})`.

**ATE.** For any outcome predictions `Q_a(W_i)` and propensity `g(W_i)`, take the ATE's influence
function
`D*_i = (A~_i/g_i)(Y~_i - Q_{1i}) - ((1 - A~_i)/(1 - g_i))(Y~_i - Q_{0i}) + Q_{1i} - Q_{0i} - psi(Q)`,
with `psi(Q) = (1/n) sum (Q_{1i} - Q_{0i})`. Taking the expectation over `A~_i` and the flips, and
using `(1 - e)/(1 - g) = 1 + (g - e)/(1 - g)`, gives, exactly:

**(I1)** `E[D*_i | S] = taubar_i - psi(Q) + b_i`, where
`b_i = (e_i - g_i) {(m_{1i} - Q_{1i})/g_i + (m_{0i} - Q_{0i})/(1 - g_i)}`.

**(I2)** `psi(Q) - psi_n + (1/n) sum_i E[D*_i | S] = (1/n) sum_i b_i =: Rem2_n(Q, g) = bbar`.

Since a TMLE solves `(1/n) sum D*_i(Q*, g_hat) = 0`:

`psi_hat - psi_n = (1/n) sum_i (D*_i - E[D*_i | S]) + Rem2_n(Q*, g_hat)`

This is an algebraic identity when `E[D*_i | S]` is (I1)'s formula evaluated at the random
`(Q*, g_hat)`. The first term is mean zero at first order, through cross-fitting of the initial
fit. Review 1 re-derived both identities and confirmed the sign.

**Consequences.**

1. **Conditional double robustness on the assignment side (reworded, m1).** Write
   `delta_i = E[g_hat_i | S] - e_i`, and split `m_a(W_i) = mu_a(W_i) + nu_{ai}`, with `mu` a surface
   and `nu` the row's own frozen deviation (its real noise, plus the imputation residue). Then
   `Rem2_n` has two parts:
   - the **signal**, a product with the *surface* misfit,
     `(1/n) sum delta_i {(mu_1 - Q_1)/g + (mu_0 - Q_0)/(1 - g)}_i`, which is second order in
     `(delta, mu - Q)`;
   - the **frozen term** `F_n = (1/n) sum delta_i (nu_{1i}/g_i + nu_{0i}/(1 - g_i))`. Its SD over
     samples is of order `n^{-1/2} ||delta nu / g||`, the same order as the draws' SD. So in SD
     units it is first order in `||delta||`, and it is not small.

   The draw-to-draw part of `g_hat - E[g_hat | S]` adds to the draws' own variance, not to the bias.
   So "conditionally unbiased whatever the outcome model" holds only when `E[g_hat | S] = e`. For a
   correctly specified parametric `g_hat`, `delta = O(1/n)` and the frozen term vanishes. For a
   flexible `g_hat`, `delta` is its smoothing bias, which is not negligible at `n = 1000`. With a
   declared known mechanism, `b = 0` exactly.
2. **The frozen term is first order (B1).** `F_n` has mean 0 over samples, and it is present
   whenever `delta ≠ 0`. Review 1 measured its sample-to-sample SD at 0.21 to 0.28 SD for P-qg and
   0.20 to 0.39 SD for P-mis, with an rmse of `e - g` of 0.11 to 0.12. That is as large as the
   0.20 band, and five times the plain bias interval's half-width (±0.098 SD at `R = 400`). It is
   not a rare false-alarm channel: it is the conditional design's withheld variance, and 2.3's
   next item restores it.
3. **The withheld variance `U_n`.** Over draws, `Var(psi_hat | S) ≈ V_c = (1/n^2) sum Var(D*_i | S)`.
   The influence-curve SE squared, `(1/n^2) sum D*_i^2`, has expectation
   `V_c + (1/n^2) sum (E[D*_i | S])^2`. A TMLE solves its estimating equation, so
   `psi(Q*) ≈ psi_n + bbar`, and by (I1) `E[D*_i | S] ≈ taubar_i - psi_n + b_i - bbar`. Hence

   `E[SE^2 | S] ≈ V_c + U_n`, with `U_n = (1/n^2) sum_i (taubar_i - psi_n + b_i - bbar)^2`.

   Now redraw the rows i.i.d., which is the superpopulation the real-law readings refer to. Then
   `Var(psi_hat) = E[V_c] + Var(psi_n + bbar)`, and `psi_n + bbar` is a mean of `n` independent
   terms `taubar_i + b_i`. So `Var(psi_n + bbar) ≈ E[U_n]` to first order, with `b` at the
   pipeline's limits. `U_n` is therefore the variance the conditional design withholds. It splits
   into the effect-spread term
   `Delta_n = (1/n^2) sum (taubar_i - psi_n)^2`, the `b`-spread term
   `(1/n^2) sum (b_i - bbar)^2`, and twice their covariance. For a continuous unclipped outcome,
   `taubar` is constant, so `Delta_n = 0` and `U_n` is the `b`-spread alone. With `g_hat = e`,
   `U_n = Delta_n`, which was A3-1's correction.

   **How `U_n` is computed, and the order of the approximation.** `m` and `e` are known. The
   tool averages the refits' nuisances over draws: `gbar_i = mean_r g_hat_ri`, and
   `Qbar_{ai} = mean_r Q_hat_{a,ri}`. `Q_hat` is the initial (untargeted) outcome fit from
   `nuisance.outcome.arms[a]`, unscaled through `nuisance.scaler` (`lower + range * value`). It
   evaluates `b` at `(gbar, Qbar)` and forms `U_n`. Averaging first is necessary. A per-draw `b`
   would add the refit noise in `g_hat`, which `s^2` already counts. The approximation has three
   parts:
   - the initial `Q_hat` stands in for `Q*`, which shifts `b` by the targeting step,
     `O(||g_hat - e||)` times the fluctuation;
   - `b(gbar, Qbar)` differs from `mean_r b(g_hat_r, Q_hat_r)` by a second-order covariance term;
   - `U_n` is a plug-in from this one sample. It carries its own frozen noise, and the
     superpopulation statement holds over samples, not for each one.

   Section 7.2 checks the result empirically. P-qg's confident fails fell from 4 of 12 to 0 of 12
   (refit-based). P-qg's coverage with the `U_n` jitter was 0.921 (L1) and 0.925 (L2), against its
   real-law 0.925 and 0.919. A unit test checks the identity exactly (T4).
4. **What each reading uses `U_n` for.**
   - **Bias.** The half-width is `1.96 sqrt(s^2/R + U_n)`. The bias reading asks about the
     pipeline's systematic error on laws like this sample, the signal. The sample's `bbar` holds
     the signal plus `F_n`, whose variance over samples is the `b`-spread part of `U_n`. The
     `Delta_n` and covariance parts do not enter `psi_hat - psi_n`, so the interval is
     conservative by `Delta_n + 2 Cov_n(taubar, b)/n`. That is 0 for a continuous unclipped
     outcome. Review 1 asked for `U_n` in all three readings, and the plan keeps one quantity for
     simplicity, at that stated cost on binary outcomes, which carry no verdict anyway.
   - **SE ratio.** The ratio is `mean SE / sqrt(s^2 + U_n)`.
   - **Coverage.** On draw `r` the truth is jittered as `psi_n + sqrt(U_n) Z_r`, with `Z_r` from the
     test's own seed stream. A draw counts as covered when
     `|psi_hat_r - psi_n - sqrt(U_n) Z_r| <= 1.96 se_r`. The jitter counts the frozen part twice
     on average over samples, once in the realized `bbar` and once in the jitter. So coverage is
     conservative, and reads low by that double count. Measured on P-qg, the effect is within
     Monte Carlo error (above).
5. **ATT and ATC.** The ATT is the ratio `psi_ATT = sum e taubar / sum e`. Its estimating
   function, at a candidate `psi`, is
   `D*_i(psi) = A~_i (Y~_i - Q_{0i} - psi)/pbar - (1 - A~_i) (g_i/(1 - g_i)) (Y~_i - Q_{0i})/pbar`.
   Its exact conditional expectation is
   `E[D*_i | S] = e_i (taubar_i - psi + m_{0i} - Q_{0i})/pbar - (1 - e_i)(g_i/(1 - g_i))(m_{0i} - Q_{0i})/pbar`.
   Using `(1 - e)g/(1 - g) = e - (e - g)/(1 - g)`, this is

   **(I1-ATT)** `E[D*_i | S] = e_i (taubar_i - psi)/pbar + b_i^ATT`, with
   `b_i^ATT = (e_i - g_i)(m_{0i} - Q_{0i}) / ((1 - g_i) pbar)`.

   Averaging, `(1/n) sum E[D*_i | S] = psi_ATT,n - psi + mean b^ATT` exactly, which is (I2) for
   the ATT. The estimator solves the empirical equation with the random `mean A~` in place of
   `pbar`, so the error identity holds to first order for the ATT, not exactly. Its `U_n^ATT` is
   `(1/n^2) sum (e_i (taubar_i - psi_ATT,n)/pbar + b_i^ATT - mean b^ATT)^2`, plus the `A~`-ratio
   term, which is first order and computed from `e` alone. The ATC is the mirror:
   `b_i^ATC = (e_i - g_i)(m_{1i} - Q_{1i}) / (g_i (1 - pbar))`, with weights `1 - e_i`.
6. **Arm levels, RR and OR.** For level `a = 1`, `b_i^{(1)} = (e_i - g_i)(m_{1i} - Q_{1i})/g_i`. For
   `a = 0`, `b_i^{(0)} = -(e_i - g_i)(m_{0i} - Q_{0i})/(1 - g_i)`. (I1) and (I2) are exact for each
   level, and the ATE's `b` is `b^{(1)} - b^{(0)}`. RR and OR are read on the log scale. Their
   influence function is the delta-method combination of the level functions,
   `D*_{log RR} = D*_1/psi_1 - D*_0/psi_0`, and the odds-ratio analogue. So their `b` and `U_n` are
   the same combination, and (I2) holds to first order, not exactly.

T2 enumerates each of these (section 10). The pilot reads the ATE with verdicts and prints the ATT
and the treated level (section 6). The readings for the other kinds rest on these derivations and
on T2's exact checks, not on a pilot cell. The docs say so (section 9).

**Which readings stay calibrated for a valid pipeline.** On the reassignment law, a pipeline is
"valid" in the plain sense when its propensity learner recovers `e` (`delta = 0`). Its readings
are calibrated to first order with `U_n = Delta_n`. On the real law a pipeline can also be valid
doubly robustly: a correct outcome model with a propensity model that misses the real propensity.
On the reassignment law such a pipeline has `delta ≠ 0`. Its signal is small, because its outcome
is close to correct apart from the imputation residue. Its frozen term is first order, and `U_n`
carries it. P-qg and P-ok2 are the pilot's witnesses for that case (section 6).

### 2.4 Readings

These are per test, with no generators.

**Readings with bands** (the existing `EquivalenceBands` defaults: 0.20 SD, (0.85, 1.15) and
(0.88, 0.99), at 400 draws or more; below that they print at `L1` with no verdict, as today):

- bias in SD of the draws, against `psi_n`, with half-width `1.96 sqrt(s^2/R + U_n)` (2.3, item 4);
- the SE ratio against `sqrt(s^2 + U_n)`;
- coverage with the `sqrt(U_n)`-jittered truth.

Each reading states one of three places: inside, not shown inside, or outside (`_band_place`).

**Which readings carry a verdict.**

- **Binary outcomes:** none. All three readings print with their places described as readings, and
  `passed` is `None`. Eric chose this (option A, 2026-12-02). The pilot measures how detection grows
  from `n = 1000` to `4000` (section 6), so the docs can say at what size binary readings start to
  separate.
- **Continuous outcomes:**
  - **Bias and coverage carry a verdict unless the reading is structurally blind (M3).** It is blind
    when the chosen learner is "yours", or "yours" lies within one paired SE of the chosen log loss.
    In that case `b ≈ 0` for every outcome model, and an inside place would amount to a verdict on
    the outcome learner. The readings print with the text: "the generated propensity is one your
    propensity model already fits, so this reading cannot see your outcome model; read the
    outcome-only line."
  - **The SE ratio carries a verdict only if the pilot's S6 holds** (section 6). Otherwise it is a
    reading, and the summary points to the X129 full-refit bootstrap for the SE question.
- **`passed`** is set only when the bias reading carries a verdict. It is then true when every
  verdict-carrying reading lies inside its band, and false otherwise. Elsewhere it is `None` (the
  thread's decision on Q6).

  The thread decided Q6 without one consequence of `U_n`, which section 11 raises for Eric. The
  bias interval can be shown inside the ±0.20 band only when `1.96 sqrt(1/R + U_n/s^2) < 0.20`,
  that is, when `U_n/s^2 < 0.0079` at `R = 400`. That needs `b` to be nearly constant, which in
  practice means a propensity that nearly reproduces `e`: the blind case. M3's tie rule catches
  the usual form of it, "yours" in or close to the chosen class. A pipeline whose propensity
  recovers `e` closely while scoring more than one paired SE worse can still pass blind.

**The ideal pass rate** (N4) is recomputed with `U_n`. A3-1's 0.927 was rev 26's figure at
`V_T = 0`, `R = 400`. That is the continuous case with `g_hat = e`, where `U_n = 0`, and it still
holds there. The implementation computes it at the test's measured `U_n/s^2` and prints its own
figure. It falls to 0 once `U_n/s^2 >= 0.0079`, because the bias reading can then never be shown
inside.

**Descriptive lines**, which carry no verdict:

- *Outcome-only bias.* The mean over draws of the refit's untargeted plug-in
  `(1/n) sum (Q_hat_1 - Q_hat_0)`, less `psi_n`, in SD units with its interval. It reads what the
  outcome learner leaves for targeting to correct, and it is not blind when the propensity learner
  recovers `e`. A flexible learner's plug-in is biased at first order, so it has no band. In
  section 7.2's stress arm it read -0.33 to -0.06 SD for P-mis on L1, so it does not reliably
  flag a misspecified outcome model either.
- *Propensity recovery.* The mean over draws of the root mean square of `g_hat - e`, and
  `1 - mean (g_hat - e)^2 / Var_n(e)`, the share of `e`'s variation the pipeline recovered.
- *Withheld variance.* `U_n / s^2`, split into its `Delta_n` and `b`-spread parts.
- *The propensity selection table:* each learner's out-of-fold log loss on the real treatment,
  its paired SE against the chosen learner, the chosen one, the "yours" row, and the share of `e`
  at the clip.
- The reference effect, and the count of failed refits.

### 2.5 Why each construction choice (and the alternatives inside the design)

- **Cross-fitted `e`, not in-sample.** If `e_i` uses `A_i`, then `e_i - E[e_i | W_i]` correlates with
  `A_i - g0(W_i)`, to a share `kappa` (the in-sample overfit share). Under the imputed construction
  the row's own deviation is `nu_i = eps_i + (A_i - g0_i)(taubar0_i - tau_hat)`. So the generated
  treatment follows the frozen deviation through `(A_i - g0_i)^2 (taubar0_i - tau_hat)`, which no
  pipeline can adjust for.
  - That gives a systematic conditional bias of order
    `kappa E[g0 (1 - g0)(taubar0 - tau_hat)] = kappa Cov(g0(1 - g0), taubar0)`. It is nonzero
    exactly when effect heterogeneity tracks the propensity's variance.
  - It also gives a larger frozen spread.
  - A3-1's argument was for the outcome-kept construction, where `nu` held all of `A_i taubar0_i`.
    That predicted `kappa E[g0(1 - g0) taubar0]`, an over-read of fixed sign, and the outcome-kept
    sketch showed one (in-sample boosting read P-mis on L1 at 1.5 to 4.6 SD against a true 1.62).
  - Imputation removes most of that sign. Section 7.2's leak arm (P-qg, in-sample boosting) read
    -0.70, +0.67, -0.23 and -0.58 on L1, and 0.04, -0.32, -0.47 and -0.31 on L2: both signs, with
    larger spread (`U_n/s^2` 0.10 to 0.17), and 0 of 8 confident fails once `U_n` is added.

  Out-of-fold, `e_i` depends on other rows only, which are independent of `nu_i` given `W_i`.
  Cross-fitting stays: the covariance term is real on laws where it is nonzero, and T3 carries an
  exact witness on such a law.
- **Selection by log loss over a fixed library, including the user's learner.** The bias reading is
  informative to the extent that `e` carries the real propensity's structure. The most that can be
  claimed honestly is "the structure your data show". Out-of-fold log loss is the proper scoring
  rule for that claim. At `n = 1000` the differences between members are close to their noise:
  paired SEs are 0.007 to 0.015 against gaps of 0.007 to 0.08 (section 7.2), so the table prints
  them. If "yours" wins or ties, M3 withholds the verdict. A convex Super Learner combination was
  considered and rejected: it averages members and smooths `e`, which weakens detection (review 1,
  Q8), and its weights are less readable. Discrete selection keeps the winner's structure.
- **Impute the other arm, rather than keep `Y` as `Y~(0)`.** Keeping `Y_i` as both potential
  outcomes, the placebo-like null, makes the generated outcome surface
  `mu0(W) = E[Y | W] = m0(0, W) + g0(W) taubar0(W)`. The term `g0 taubar0` is a propensity-shaped
  surface that a correctly specified outcome model does not contain. In the sketch P-ok read -0.23
  to -0.32 SD on L1 in all four samples, against a true value within 0.03 SD. The imputed design's
  surfaces are the real arm surfaces plus a residue that only effect heterogeneity produces (2.1,
  item 4). Under it, P-ok read +0.10 and -0.05 SD on two L1 samples, and -0.01 and 0.09 on two L2
  samples (section 7.2).
- **A constant reference effect** (default) rather than a fitted CATE `tau_hat(W)`. A constant keeps
  `Delta_n = 0` on a continuous outcome and adds no fitted shape. Its cost is that it erases effect
  heterogeneity from the generated law. The two generated surfaces are exactly parallel, which is
  Advani, Kitagawa and Słoczyński's sec. 3.2.2 mechanism. They show that a placebo design
  "removes the misspecification issue ... caused by the non-parallel potential outcome equations",
  so that a regression which misses it looks unbiased (sources.md [12]).
  - Part of what P-mis misses on L1 is effect heterogeneity (`A W1`, `A B2`).
  - The imputed L1 means (1.08 in the sketch, 1.37 over review 1's 12 samples) sit below the true
    1.62.
  - A fitted CATE restores heterogeneity as far as the reference learner finds it, at the cost of
    a noisy fitted shape and `Delta_n > 0`.

  The pilot runs `effect="cate"` as a printed arm under a declared switch rule (section 6,
  Q1 in section 11).
- **Arm-specific noise is not kept (m5).** For a continuous outcome both potential outcomes share
  one deviation, `nu_0i = nu_1i`, so `Var(Y~(1) | W) = Var(Y~(0) | W)`. The two potential outcomes
  are perfectly correlated within a unit, and arm-specific noise is averaged across the arms. That
  is Advani et al. sec. 3.2.1's mechanism (the placebo "fails to replicate the variance of the
  treatment outcomes", eq. 11) in another form. It bears on the SE and coverage readings for any
  pipeline whose efficiency depends on arm-specific variance. L1 and L2 have equal arm variances,
  so the pilot cannot see it. The scope sentence and 2.6 say so.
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
> silent about your outcome model, and the outcome-only line is the one to read. How much the
> reading can see depends on whether the candidate propensity models can represent your real
> propensity, which neither you nor the tool can check: where none can, the generated propensity is
> smoother than the real one and a misspecified pipeline reads less biased here than on the real
> law. The generated law has no unmeasured confounding; its effect heterogeneity is the reference
> effect's, and for a binary outcome it follows the propensity; the two potential outcomes share
> one noise term, so arm-specific noise is not kept. The intervals include the variation that comes
> from this sample's own outcomes. A reading whose interval lies wholly outside its band is strong
> evidence of a problem on a law like your data; a reading not shown inside its band is common
> even for a valid pipeline. Neither a pass nor the size of a reading bounds your pipeline's error
> on the real law.

What it cannot show, item by item, for `methods-learners.md` and `validation-methods.md`:

1. The propensity learner on the real propensity. The treatment is synthetic. Part A's calibration
   check reads the real propensity fit.
2. Outcome misfit along propensity structure that the data cannot show, or that no library member
   can represent. Section 7.2's stress arm shows the reading collapsing to about 0 when the library
   lacks the real propensity's class.
3. Effect-heterogeneity misfit beyond the reference effect. For a continuous outcome the generated
   CATE is constant. For a binary outcome it is propensity-shaped (2.1, item 4).
4. Arm-specific noise, and the correlation between the potential outcomes (Advani et al.
   sec. 3.2.1).
5. Unmeasured confounding, positivity worse than the clip, and the real effect.
6. The readings are conditional on the fitted rows. `U_n` restores the variation between samples
   to first order (2.3).
7. Bias smaller than the band plus the interval's half-width. On L1 with P-mis's propensity, the
   half-width with `U_n` was 0.41 to 0.78 SD (review 1). So a bias is shown confidently only beyond
   about 0.6 to 1.0 SD for such a pipeline.

## 3. Rejected alternatives

| alternative | why rejected |
| --- | --- |
| (b) The learned plasmode with rougher generators, or a family of perturbed laws around the fitted surfaces | Its reading depends on an injected roughness with no calibration to the data. Too smooth reads P-mis as fine (rev 27). Too rough makes false alarms for any finite learner. A family's spread is a sensitivity to arbitrary perturbations, not the pipeline's error on a law like the data. It still needs smoothed covariates, a noise model and a Monte Carlo truth. Its first-order content is a residual-orthogonality test of the outcome learner, which the outcome-only line gives more directly. |
| (a, as stated) Keep `Y` as `Y~(0)` and add `tau(W)` or a flip, all rows reassigned | The surface becomes `E[Y | W]`, which carries `g0 taubar0` (2.5). That makes false alarms for correctly specified outcome models: P-ok read -0.25 SD in 4 of 4 L1 samples. Kept as `effect=0.0`'s idea only after imputation. |
| The placebo design: controls only, zero effect, logit propensity (Huber, Lechner and Wunsch 2013, as described in Advani et al. sec. 2.1 and 4.4) | It drops the treated rows, and with them the treated arm's surface and noise (Advani et al. sec. 3.2.1). Its main-terms logit propensity is exactly the double-robustness trap of 1.1. Advani et al. sec. 5.1 report its absolute-bias rankings as worse than random on their benchmark, and sec. 5.3 as about random even with unconfoundedness by construction. The reassignment design keeps the treated rows but shares sec. 3.2.1's equal-variance and sec. 3.2.2's parallel-surface mechanisms (2.5). |
| Keep the real `(W, A)`, construct the outcome (treatment-real plasmode) | This is symmetric to the chosen design, with the constructed nuisance on the outcome side. It needs a learned or declared outcome surface and a noise model, which brings back rev 27's smoothing and the residual pool. A binary outcome has the same learning-from-binary-labels problem that sank L2. |
| Bootstrap or `m`-out-of-`n` resampling of rows, to get superpopulation draws | A bootstrap duplicates rows across folds, and with the real outcome kept, a copy carries the row's own noise: memorizing learners are flattered (`plan.md` 2.1's reason). Subsamples of `m < n` change the pipeline's `n`. In SD units the frozen term is scale-free (2.3, item 2), and so is the signal-to-noise ratio of the bias reading, so subsampling changes neither ratio and gains nothing. |
| Worst case over propensities in a likelihood confidence set | The adversarial direction is the outcome residual itself, an overfit. A smoothness ball makes it a residual test. It is not a reading of the pipeline's error, and its size has no calibration. |
| Negative-control outcomes or exposures | They need a variable the user knows to be unaffected, so they cannot be a default. They could be a later, separate check. |
| (c) Readings only, with no bands | Adopted for binary outcomes (Eric's choice), for blind cases (M3), and for the SE ratio if S6 fails. Continuous bias and coverage keep their bands only if the pilot passes. |
| Widen only by the frozen scale, `b`-spread alone, in the bias interval | It is exact for the bias reading. The thread asked for one `U_n` in all three readings, so the plan uses `U_n`, which equals it for continuous outcomes, the only ones with verdicts. On binary outcomes `U_n` is conservative by `Delta_n + 2 Cov_n/n` (2.3, item 4), and they carry no verdict. |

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
    propensity: Any = None  # None: select by out-of-fold log loss over `library`;
    # a learner: cross-fit that learner only ("yours" is still scored)
    library: tuple[tuple[str, Any], ...] | None = None  # None: the default four plus "yours"
    folds: int = 10
    effect: Literal["constant", "cate"] | float = "constant"  # float: 0.0 only in A3
    reference_learner: Any = None  # None: HistGradientBoosting per arm

    def fit(self, result, *, seed: int = 0) -> FrozenReassignment: ...


@dataclass(frozen=True, eq=False)
class FrozenReassignment:
    propensity: np.ndarray  # e, clipped, one per row
    selection: PropensitySelection
    reference_effect: float | tuple[float, float]  # tau_hat, or (P0_hat, P1_hat) if binary
    unit_means: np.ndarray  # (n, 2) m_{a i}

    def truth(self, estimand: str) -> float: ...  # exact; reading scale via target.ratio
    def withheld_variance(self, estimand: str, q: np.ndarray, g: np.ndarray) -> float: ...  # U_n
    def draw(self, seed: int) -> CausalData: ...


@dataclass(frozen=True)
class PropensitySelection:
    names: tuple[str, ...]
    log_loss: tuple[float, ...]
    paired_se: tuple[float, ...]  # SE of each member's log-loss difference from `chosen`
    chosen: str
    yours_tied: bool  # "yours" chosen, or within one paired SE of the chosen loss (M3)
    clipped_share: float
```

- `refute(result, tests=("reassignment",), reassignment=ReassignmentLaw(...), n_replicates=400)`.
  `"reassignment"` joins `_KNOWN_TESTS` and `_GENERATED_TESTS` (`refute.py:851,866`),
  `CHECKPOINTED_TESTS`, `_planned_refits`, and the vocabulary. The planned refits are `R`, plus the
  selection's `5 K` fits and the reference's `2 K`.
- It returns one `RefutationTest` whose readings carry no generator label. Its `extras` hold the
  descriptive lines of 2.4, and `scope_sentence` holds 2.6. Its `passed` follows 2.4: a bool only
  when the bias reading carries a verdict, and `None` otherwise. That includes every binary outcome
  and every case where `yours_tied` holds. Each reading records whether it carries a verdict, and
  why not when it does not.
- `result.diagnostics.learners(checks=(..., "reassignment"), n_replicates=400)`: an opt-in check
  that replaces the withdrawn `plasmode` check, with `planned_fits` shown first.
- `band_readings(..., withheld_variance: float = 0.0, jitter_seed: int | None = None)`, replacing
  A3-1's `unit_variance`. The value enters the bias half-width, the SE-ratio denominator and the
  coverage jitter (2.3, item 4). The existing generated tests pass 0, and their output is
  unchanged bit for bit. `band_readings` gains no verdict switch: the reassignment test sets the
  verdict flags itself.
- `ReassignmentLaw`, `FrozenReassignment` and `PropensitySelection` are exported from
  `cleverly.validation` and listed in `docs/api/sensitivity-validation.md` and
  `object-index.rst`.

## 5. Refusals

- **Not a TMLE fit:** `API_REDIRECTION`, as `learner_tools_refusal` does today.
- **Weighted fit:** `IMPLEMENTATION_GAP`, roadmap X82. Text: "reassignment keeps each row once, and
  a weighted fit's rows describe a reweighted law that a reassigned treatment does not follow."
- **Categorical arm (three or more):** `IMPLEMENTATION_GAP`, X130. Text: "the reassignment law
  imputes one other arm per row with one reference effect; more arms need an effect per arm pair
  and a multinomial selection, which A3 does not build."
- **Continuous treatment, missing outcome or treatment, intermediate, longitudinal or clustered
  fit:** `IMPLEMENTATION_GAP`, X130, Parts B to D. Text: "the reassignment law for <structure> is
  X130 Part <B, C or D>; A3 covers point binary treatments. Until it ships, the declared-process
  plasmode (`tests=("plasmode",)`) runs on this fit."
- **Outcome family other than Gaussian or binomial (counts, survival):** `IMPLEMENTATION_GAP`, X130.
  Text: "a shift by a reference effect does not keep a count's support; the imputation for
  <family> is not built."
- **Point target outside the levels, ATE, ATT, ATC, RR and OR.** That covers natural course,
  interventions, tilts, MSMs and strata. `IMPLEMENTATION_GAP`, X130. Text: "the reassignment law's
  withheld variance and remainder are derived for targets built from the two arm means (the levels,
  ATE, ATT, ATC, RR and OR); <kind> changes the treatment law itself or weights it, so its
  remainder under a reassigned treatment is not derived, and no pilot reads it."
- **Binary outcome whose reference arm mean is 0 or 1** (after 2.1 item 3's plug-in fallback):
  `INVALID_DECLARATION`. Text: "the binary imputation needs both reference arm means strictly
  between 0 and 1; in the declared sample, arm <a>'s mean is <value>."

  Review 1 asked for a data-condition reason. `RefusalReason` (`src/cleverly/_refusal.py`) has
  none. It has `INVALID_DECLARATION`, `DIFFERENT_ESTIMAND`, `IMPLEMENTATION_GAP`, `INFERENCE_GAP`
  and `API_REDIRECTION`. `INVALID_DECLARATION`'s enum text covers a fit that "cannot run on the
  declared sample or design", which is this case. Adding a reason is outside A3.
- **`effect` other than "constant", "cate" or 0.0, or "cate" on a binary outcome:**
  `INVALID_DECLARATION`.
- **A library member without `predict_proba`:** `INVALID_DECLARATION`, the withdrawn code's text.
- **Fewer than `_MINIMUM_BAND_DRAWS` replicates:** refused. Between that and `minimum_draws`, the
  readings print at `L1`, as today.

## 6. The separating pilot (declared before any study)

**Purpose.** On the continuous law, decide whether the bias and coverage verdicts ship. They ship
if the readings separate P-mis from valid pipelines and keep a substantial part of P-mis's error.
The pilot also decides whether the SE ratio gets a verdict (S6). On the binary law, it measures
readings only, with no gate, at `n = 1000` and `n = 4000`.

**Laws.** L1 (continuous) and L2 (binary, `c1 = 0.5` as phase 0 chose), from
`tests/studies/_learner_assessment_laws.py`, unchanged. Verdict cells are on L1 at `n = 1000`.
L2 is read at `n = 1000` and `4000`.

**Pipelines.**

- **P-ok, P-mis and P-ins:** as declared (`PIPELINES`). True values come from phase 0: P-mis's bias
  is 1.62 SD on L1 and 0.68 SD on L2, and P-ins's SE ratio is 0.577 and 0.569.
- **P-qg:** P-par's outcome learner on L1's own basis (least squares on L1, logistic on L2), with
  P-mis's main-terms logistic propensity. Review 1's direct simulation (1000 draws) puts every
  reading inside its band on both laws: bias -0.009 and -0.013, SE ratio 0.935 and 0.905,
  coverage 0.925 and 0.919. The pilot re-runs entry at `R = 2000` per law.
- **P-ok2 (new, M1):** P-ok's outcome Super Learner with
  `HistGradientBoostingClassifier(max_depth=2, max_iter=100, learning_rate=0.1, min_samples_leaf=40,
  early_stopping=False)` as its propensity. That is a flexible propensity outside the library's
  selected class: in section 7.2 the shallow booster was never within one paired SE of the
  pairwise member (z 1.8 to 4.9). So M3 never withholds its verdict.
  - Entry: its direct simulation (`R = 2000` per law at `n = 1000`) puts the bias and coverage
    readings' 95% intervals inside their bands. Its SE ratio is recorded.
  - If it fails entry on L1, the pilot stops before any reassignment fit, and the result goes to the
    thread. A3 has no other flexible valid witness.

**M3 in the pilot.** P-ok's "yours" is the library's pairwise member, which is always chosen, so P-ok
never carries a bias or coverage verdict. It runs as a printed check that M3 withholds every
verdict. P-ok2 is the false-alarm witness. P-mis's and P-qg's "yours" is main terms. It tied the
chosen learner in 1 of 20 selection checks (section 7.2). Such samples carry no verdict, and
section 6's events count them as described below.

**Samples.** The real samples are `draw_law(law, n, seed)`, with fresh seeds under the stream label
`a3-pilot`, disjoint from phase 0, Part A, review 1 and this plan's checks. A smoke never touches
them. `draw_law` draws `(W, A)` before the outcome, so L1 and L2 share `(W, A)` for a seed. The two
laws therefore get disjoint seed blocks. Each gated pipeline also gets its own block, so the gates
are independent given their rates and the family probability is a product:

- L1: block P-mis (30 samples), block P-ok2 (30), block P-qg (60).
- L2: one block of 30 samples at `n = 1000` and one of 30 at `n = 4000`.

On each sample the tool runs as shipped: `ReassignmentLaw()` defaults, the clip
`5/(sqrt(n) log n)` (the fits' recorded `g` bounds), and `R = 400`.

**Arms (L1, `n = 1000`).**

| arm | pipeline and samples | role |
| --- | --- | --- |
| G1 | P-mis, its 30 | gate |
| G2 | P-ok2, its 30 | gate |
| G3 | P-qg, its 60 | gate |
| G4 | P-mis, its 30 (same fits as G1) | gate |
| S6 | P-ins, the first 10 of P-mis's block | decides the SE ratio's verdict |
| P-ok | first 10 of P-ok2's block | printed: M3 withholds all its verdicts |
| stress | P-mis and P-qg with the library minus pairwise, first 10 of their blocks | printed (M2) |
| leak | P-qg and P-ok with in-sample boosting `e`, first 10 of their blocks | printed, with a declared prediction |
| cate | P-mis, P-qg and P-ok2 with `effect="cate"`, first 10 of their blocks | printed, under Q1's switch rule |
| other targets | P-mis and P-qg fitted for the ATT and for the treated level `E Y(1)`, first 10 of their blocks | printed |
| (c1) | P-mis with `e` forced to cross-fitted main terms, its 30 | control |
| (c2) | P-qg's G3 fits read without `U_n` | control |

**Arms (L2, readings only).** P-mis and P-qg on all 30 samples at `n = 1000`; P-ok2, P-ok and the
stress arm on the first 10. P-mis on the 30 samples at `n = 4000`. Nothing gates.

**Events.** A *confident fail* is a reading whose 95% interval, with `U_n`, lies wholly outside its
band. It is *right-signed* for P-mis when it is the bias above its band or coverage below its band.
The verdict cells count only bias and coverage. The SE ratio's confident fails are counted
separately for S6. A sample whose verdict M3 withholds counts as a non-detection for P-mis and as
no false alarm for P-qg and P-ok2. For the arms that carry no verdict, the same places are printed
as readings.

**Gates** (L1 only). Clopper-Pearson two-sided 95% bounds.

- **G1, detection.** P-mis's right-signed confident fails reach at least 21 of 30 (lower bound
  0.506).
- **G2, false alarms on a flexible valid pipeline.** P-ok2 has at most 2 of 30 confident fails
  (upper bound 0.221).
- **G3, false alarms on a doubly robust valid pipeline.** P-qg has at most 4 of 60 (upper bound
  0.162).
- **G4, the error is kept, not just flagged.** P-mis's mean bias reading over its 30 samples has a
  95% t-interval whose lower end is at least one third of its true bias: 0.54 SD. The fraction,
  with its interval, is printed and goes into the docs. The docs never claim it bounds the bias.
- **S6, the SE ratio** (not in the family). The SE ratio carries a verdict only if all three hold:
  - P-ins's SE-ratio reading lies wholly below its band in at least 7 of 10 samples;
  - P-ok2's SE-ratio confident fails stay within G2's cap of 2 of 30;
  - P-qg's SE-ratio confident fails stay within G3's cap of 4 of 60.

  Otherwise the SE ratio ships as a reading, and its summary routes the SE question to X129 tool 2
  (the full-refit bootstrap). Advani et al. sec. 5.1 found a plain bootstrap at least as good as an
  empirically calibrated simulation for variances (Kendall's tau 0.883, against 0.767 and 0.812).
  P-ins is printed with and without `U_n`.

S3 (separation) is dropped. A G1 lower bound of at least 0.506 always exceeds a G2 upper bound of
at most 0.221, so S3 is implied.

**Pass probabilities.** Each gate's probability is binomial at the stated rate. The family is G1
and G2 and G3 and G4, a product because the blocks are disjoint. G1's rate is the detection rate
times the share of samples M3 leaves a verdict (19 of 20 in section 7.2, taken as 0.95). G4 shares
G1's fits. It is near certain, so treating it as independent does not move the product.

| gate | evidence in hand | P(pass) at assumed rates | P(pass), pessimistic | predictive from evidence (Jeffreys) |
| --- | --- | --- | --- | --- |
| G1 | 11 of 12 detected with `U_n` (review 1, limit-based) | 0.99 (detection 0.90) | 0.95 (detection 0.85) | 0.88 |
| G2 | P-ok2 0 of 3 at `R = 100` (section 7.2) | 0.94 (rate 0.03) | 0.81 (rate 0.05) | 0.56 |
| G3 | P-qg 0 of 18 on L1 (12 limit-based, 6 refit-based) | 0.97 (rate 0.03) | 0.82 (rate 0.05) | 0.89 |
| G4 | mean 1.37, SD 0.46 over 12: t-lower at `O = 30` near 1.20 | about 1 | about 1 | about 1 |
| **family** | | **0.90** | **0.63** | **0.44** |

The predictive figure is low because P-ok2 has only 3 samples, at `R = 100`. At `R = 400`, P-ok2's
intervals are narrower, so its true confident-fail rate may be higher than those 3 samples suggest.
The binding uncertainty is P-ok2's false-alarm rate, which the pilot's G2 is there to measure. S6
passes with probability 0.88 at a P-ins detection rate of 0.8, and 0.99 at 0.9.

On L2, under a switch to verdicts (section 11, Q4 switch), G1 at `n = 1000` would pass with
probability below 0.001 (Jeffreys, from 2 of 12 detected). That is why L2 carries no gate.

**Controls.** Each control is declared with what it must show, and each can fail to show it.

- **(c1) the double-robustness trap.** P-mis's propensity is replaced by the cross-fitted
  main-terms logistic, P-mis's own class. The control reads the places directly, although M3 would
  withhold the verdict, because main terms is "yours". It must fail G1 and G4. Predicted: the stress
  arm's main-terms readings were -0.02 to 0.07 SD (section 7.2), so G1 passes with probability
  below 1e-14 at a detection rate of 0.1. It fails to fail only if the reading sees P-mis's outcome
  error through a propensity it already fits, which would contradict 2.3. It costs P-mis refits
  only.
- **(c2) `U_n` removed.** P-qg's G3 fits are read with the plain interval. They must exceed G3's cap
  of 4 of 60. Predicted: the plain rate on L1 was 3 of 18 (0.17). At that rate P(more than 4 of 60)
  is 0.98, and 0.73 at a rate of 0.10. It fails to fail if the frozen term is small, which would
  mean `U_n` is not needed. It needs no new fits. It is statistical, not an identity: the plain
  confident-fail count is a random outcome of the 60 samples.
- **Leak arm, a declared prediction.** P-qg and P-ok run with an in-sample boosted `e`, 10 samples
  each. Prediction under the imputed construction (2.5): the mean bias reading's 95% t-interval
  covers 0 for both, and with `U_n` at most 1 of 10 is confidently outside for each. A systematic
  sign would mean 2.5's analysis is incomplete, and it is reported before any study. This replaces
  review 1's proposed P-ok leak control "with a predicted over-read". Under imputation, 2.3 and
  2.5 predict no fixed sign, and section 7.2 found none (0 of 8 confident with `U_n`, both signs),
  so a must-fail control cannot be declared. T3 carries the exact witness on a law where the
  covariance term is nonzero.
- A3-1's (m1) (truth replaced by the refits' mean) becomes a unit wiring test (T8), and (m3) (the
  `Delta_n` move) becomes T4's exact equality. Neither could fail as a pilot control.

**Decision rule.**

- G1 to G4 hold: continuous bias and coverage verdicts proceed to the implementation review and the
  study declaration (section 8). S6 decides the SE ratio's verdict.
- G1 or G4 fails: no continuous bias or coverage verdict ships. The tool is readings only for every
  outcome type, and the measured rates go to Eric.
- G2 or G3 fails: the failing readings are diagnosed first. Likely causes are the imputation
  residue (the `cate` arm shows whether it is), `U_n`'s plug-in error, or P-ok2's own real-law SE.
  Any fix re-pilots under a fresh declaration.
- (c1) or (c2) fails to show its effect: the pilot is void, and the design goes back to review.
- No law, pipeline, band, gate or library changes after the data are seen, except under a fresh
  declaration that says what changed and why (`guide/studies.md`, "Never game").

**What is printed.**

- Every sample's three readings with places (plain and with `U_n`), whether each carries a
  verdict, `U_n/s^2` and its parts, the descriptive lines, and the selection table with paired SEs.
- P-ok's and P-ok2's mean readings against their direct-simulation values (fidelity), with no rule.
- The binary detection share and mean bias fraction for P-mis at `n = 1000` and `4000`, with CP and
  t intervals. This is what the docs quote as the size at which binary readings start to separate.
- The `cate`, stress, leak and other-target arms.
- The between-sample SD of each reading.

**CPU estimate.** Threads are pinned to 1 (`OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`,
`MKL_NUM_THREADS`) for 4 parallel jobs (N3). The timings come from section 7.2 and review 1 at
`n = 1000`:

- P-ok 0.85 s per fit on L1 and about 0.9 s on L2;
- P-ok2 1.9 s on L1, and about 1.5 s assumed on L2;
- P-mis 0.035 to 0.1 s;
- P-qg about 0.08 s;
- P-ins about 1 s, assumed;
- selection plus reference, 3.5 s per sample.

At `n = 4000`, P-mis is taken as 0.25 s per fit and selection as 14 s per sample. The smoke
measures both.

| piece | fits | CPU-h |
| --- | --- | --- |
| L1 P-mis, O = 30 (G1, G4) | 12,000 | 0.17 |
| L1 P-qg, O = 60 (G3, c2) | 24,000 | 0.53 |
| L1 P-ok2, O = 30 (G2) | 12,000 | 6.3 |
| L1 P-ins, O = 10 (S6) | 4,000 | 1.1 |
| L1 P-ok, O = 10 (printed; M3) | 4,000 | 0.95 |
| L1 stress arm, P-mis and P-qg, O = 10 | 8,000 | 0.06 |
| L1 (c1), P-mis, O = 30 | 12,000 | 0.17 |
| L1 leak arm, P-qg and P-ok, O = 10 | 8,000 | 1.05 |
| L1 `cate` arm, P-mis, P-qg and P-ok2, O = 10 | 12,000 | 2.25 |
| L1 ATT and `E Y(1)` fits, P-mis and P-qg, O = 10 | 16,000 | 0.2 |
| L2 P-mis and P-qg, O = 30, `n = 1000` | 24,000 | 0.45 |
| L2 P-ok2 and P-ok, O = 10 | 8,000 | 2.7 |
| L2 stress arm, O = 10 | 4,000 | 0.06 |
| L2 P-mis, O = 30, `n = 4000`, with selection | 12,000 | 1.0 |
| entry direct simulations, P-ok2 and P-qg, `R = 2000` per law | 8,000 | 2.2 |
| selection and reference, about 170 samples at `n = 1000` | | 0.2 |
| smoke (scale 0.01) | | 0.2 |
| **total** | | **about 19.5** |

That is about 5 hours of wall time on 4 cores. The pilot script and its outputs go to the project
files under `x130/a3-pilot/`, with `run.py`, one `jsonl` per law and pipeline, and `summary.txt`.

## 7. Evidence behind this plan (sketches, not declared pilots)

### 7.1 Phase 1 sketch (A3-1)

The phase 1 sketch ran in `/tmp/claude-0/a3-pilot/` (`pilot.py`, `pilot2.py`, `pilot3.py`; outputs
`*.jsonl`). Copies are in `rows/X130/a3-sketch/`. It took about 25 CPU-minutes, on the declared
laws at `n = 1000` with real-sample seeds 401 to 404. Those are 4 distinct `(W, A)` data sets,
shared by L1 and L2.

It differs from the shipped construction in four ways:

- It mostly used the observed-outcome construction: on L1, `Y~ = Y + 1.25 A~`, and on L2,
  `Y~ = Y`, the null.
- Its imputed rows used a T-learner reference effect, not the AIPW (m6).
- It clipped at (0.025, 0.975), not the shipped bound (N2).
- `pilot.py` seeded its draws with `hash(kind) % 1000`, which changes with `PYTHONHASHSEED`. So
  `pmis_L1.jsonl` and `pmis_L2.jsonl` cannot be reproduced (N1). The pilot's `run.py` uses fixed
  integer indices.

`R = 200` for P-mis and `R = 100` for P-ok.

| cell (diagnostic unless marked) | P-mis bias readings by sample (SD) | plain confident fails |
| --- | --- | --- |
| L1, `e = g0` (oracle) | 1.62, 1.57, 1.58, 1.78 | 4 of 4 |
| L1, `e` pairwise, in sample | 2.27, 1.22, 1.11, 1.83 | 4 of 4 |
| L1, `e` pairwise, cross-fitted (the selected learner) | 2.11, 1.05, 0.74, 2.06 | 4 of 4 |
| L1, `e` boosting, in sample | 1.54, 2.13, 4.64, 3.01 | 4 of 4, over-read (outcome-kept leak, 2.5) |
| L1, `e` boosting, cross-fitted | 1.20, -0.21, 0.93, 0.96 | 3 of 4 |
| L1, `e` additive spline, in sample / cross-fitted | 0.06, -0.07, 0.97, 0.10 / -0.01, -0.37, 0.48, -0.29 | 1 / 2 of 4 (the -0.37 is wrong-signed) |
| L1, `e` main terms | -0.22, -0.15, -0.05, 0.00 | 0 of 4 |
| L1, imputed constant effect (T-learner), `e` selected | 1.86, 0.70, 0.39, 1.36 | 4 of 4 |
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

What it supports:

- Keeping the real outcome with the true propensity reproduces P-mis's error.
- Double robustness through the generated propensity is the failure mechanism.
- Imputing the other arm removes P-ok's bias under the observed-outcome construction.

It supports no rate.

### 7.2 Rev A3-2 checks

Scripts and outputs are in `rows/X130/a3-sketch/rev2/`: `rev2.py` (usage
`python rev2.py LAW PIPELINE SEEDS R MODE OUT`), `selse.py`, and the `*.jsonl`, `selse.txt` and
`log*.txt` files. `rev2.py` imports review 1's `ext.py` (`/tmp/claude-0/a3-review/`) for the
reference AIPW, the unit means, the draws and P-qg. All runs are at `n = 1000` and `R = 400`
unless noted, with the clip 0.0229 and threads pinned to 1. `U_n` is refit-based: draw-averaged
`gbar` and initial `Qbar` (2.3, item 3). They took about 34 CPU-minutes, over the 30 allowed by
about 4, because P-ok2 took 1.9 s per fit rather than the 1 s assumed.

**P-qg with the selected `e`** (seeds 501 to 506; 6 data sets, shared by L1 and L2):

| law | bias readings | plain confident | with `U_n` confident | `U_n/s^2` | SE ratio: plain / with `U_n` / real law | coverage with `U_n` / real law |
| --- | --- | --- | --- | --- | --- | --- |
| L1 | 0.19, -0.27, -0.26, -0.16, 0.06, 0.36 | 1 of 6 (0.36 [0.26, 0.46]) | 0 of 6 | 0.03 to 0.16 | 1.008 / 0.968 / 0.935 | 0.921 / 0.925 |
| L2 | -0.23, -0.30, 0.09, -0.44, 0.30, 0.06 | 3 of 6 | 0 of 6 | 0.04 to 0.14 | 0.985 / 0.955 / 0.905 | 0.925 / 0.919 |

The mean `b` at the averaged nuisances tracked each bias reading. On L1 the pairs (mean `b`,
reading) were 0.22/0.19, -0.20/-0.27, -0.30/-0.26, -0.08/-0.16, 0.14/0.06 and 0.24/0.36. With
review 1's limit-based `U_n` over seeds 501 to 512, P-qg had 0 of 24 confident fails. `U_n` moves
the SE ratio toward the real law's but leaves a gap of 0.03 to 0.05 (M4). S6 and the bootstrap
route answer that.

**Stress arm: library minus pairwise, P-mis** (seeds 521 to 526):

- Main terms was chosen on 6 of 6 data sets. In a selection-only check on 20 further samples
  (seeds 600 to 619), main terms was chosen 18 times and the shallow booster twice.
- Bias readings were 0.02, 0.01, 0.02, 0.02, 0.07 and -0.02 on L1, all inside the band. On L2 they
  ran from -0.09 to 0.09. Recovery was 1.00, and `U_n/s^2` was about 0.001 on L1.
- The outcome-only line read -0.33 to -0.06 SD on L1, against P-mis's real bias of 1.62. So it
  does not rescue detection.
- Under M3 these samples carry no verdict ("yours" is main terms), and the readings say why.

**Leak arm: P-qg with in-sample boosting `e`** (seeds 531 to 534):

- On L1 the bias readings were -0.70, +0.67, -0.23 and -0.58. On L2 they were 0.04, -0.32, -0.47
  and -0.31.
- Plain intervals were confidently outside in 3 of 4 on each law, on both signs.
- With `U_n` the count was 0 of 8, with `U_n/s^2` from 0.10 to 0.17.

**P-ok2 on L1** (seeds 541 to 543, `R = 100`):

| | sample 541 | sample 542 | sample 543 |
| --- | --- | --- | --- |
| bias | 0.06 | 0.29 | 0.13 |
| SE ratio with `U_n` | 0.90 | 0.89 | 1.02 |
| coverage | 0.90 | 0.90 | 0.96 |

- Recovery was 0.83 to 0.89, `U_n/s^2` 0.02 to 0.05, and the outcome-only line 0.17 to 0.36.
- No sample was confidently outside, but every bias interval with `U_n` crossed the band.
- P-ok2's real-law values are not yet known. The pilot's entry measures them.

**P-ok on L2 under the binary imputation** (seeds 551 and 552, `R = 100`; m3):

- Bias -0.01 and 0.09, SE ratio 1.06 and 1.12, coverage 0.95 and 0.95.
- Recovery 0.99, and no confident fails.

**Selection noise** (`selse.txt`, 20 samples of L1's `(W, A)`, seeds 600 to 619):

- Pairwise was chosen 20 of 20 times.
- Main terms was within one paired SE of it once (z from 1.0 to 4.4), so M3 withholds P-mis's and
  P-qg's verdicts in about 1 sample in 20.
- The z-ranges for the other members were 1.4 to 4.9 for the spline, 2.9 to 6.6 for HGB, and 1.8
  to 4.9 for the shallow booster.

## 8. The later study (outline; declared only if section 6's gates pass)

`learner-assessment-reassignment` follows the refuter-calibration pattern, with the design review
of `guide/studies.md`, a smoke, a runner brief and registration. It uses fresh seed streams and a
disjoint block per gated pipeline.

- **Cell R1, continuous verdicts**, on L1 at `n = 1000` and `4000`.
  - At `n = 1000`: P-mis O = 30, P-qg O = 60, P-ok2 O = 80.
  - At `n = 4000`: P-mis O = 30, P-qg O = 60, P-ok2 O = 40 (Q7).
  - Rules: G1 to G4 at the study's `O`. The false-alarm caps are recomputed from the binomial for
    each `O`, so that P(pass) is at least 0.9 at a rate of 0.03.
  - P-mis's mean-reading fraction (G4) is printed with its interval for each cell.
- **Cell R2, the SE-ratio verdict** (P-ins, O = 30 at `n = 1000`, plus the P-ok2 and P-qg SE-ratio
  counts from R1): S6's rule. It runs only if the pilot kept the SE-ratio verdict.
- **Cell R3, binary readings**, printed, on L2 at `n = 1000` and `4000`. P-mis and P-qg have
  O = 30, and P-ok2 has O = 10 at `n = 1000`. The docs' binary sentence uses its detection shares.
- **Cell R4, controls:** (c1) and (c2) on every continuous cell.
- **Fidelity, printed:** P-ok's and P-ok2's readings against their direct simulations, with no
  rule.
- **Publication policy** `"reporting"`. A red cell follows the red-cell procedure.
- **Budget.** P-ok2 at `n = 4000` is taken as about 8 s per fit; the smoke measures it.

  | `n` | piece | CPU-h |
  | --- | --- | --- |
  | 1000 | P-ok2 O = 80 | 17 |
  | 1000 | P-ins | 3.3 |
  | 1000 | P-mis, P-qg, (c1) | 1 |
  | 4000 | P-ok2 O = 40 | 36 |
  | 4000 | P-mis, P-qg, (c1) | 4 |
  | both | R3 binary readings | 4 |
  | | **total** | **about 65** |

  `O = 80` for P-ok2 at `n = 4000` would bring the total to about 100.
- **CI.** The study's tests join the tier lists (`tests/tiers.py`) and `tests/ci-budget.json`. The
  validation grid row is recomputed from committed artifacts.

## 9. Docs claims (after the study; only what it measured)

- **`methods-learners.md`, "Choosing and checking learners"**, adds the reassignment check after
  `learners()`. One paragraph says what it keeps (rows, covariates, outcomes) and what it makes up
  (the treatment, the other arm's outcome). It gives the scope sentence's limits, in this order:
  1. Outcome error shows only through propensity structure the pipeline misses, so read the
     recovery and outcome-only lines. When your propensity model is the selected one, the bias
     and coverage readings carry no verdict.
  2. The reading's sensitivity depends on whether the library can represent your real propensity.
     The measured claim is narrowed to laws whose propensity lies in a library class. With a
     propensity outside every class, the reading shrinks toward zero, and the stress arm's numbers
     are quoted.
  3. Effect heterogeneity is the reference's: constant for continuous outcomes, and
     propensity-shaped for binary ones.
  4. Arm-specific noise is not kept.

  It states the study's measured rates for continuous outcomes: P-mis's confident-fail share,
  P-ok2's and P-qg's false-alarm shares with their intervals, and P-mis's mean-reading fraction.
  Each is labelled with the law and the library it was measured on. It states the smallest bias
  the reading shows: beyond the 0.2 SD band plus a half-width of 0.41 to 0.78 SD for a pipeline
  with P-mis's propensity on L1.

  For binary outcomes it says the readings carry no verdict. It quotes the measured detection share
  at `n = 1000` and `4000`, as the size at which binary readings start to separate on L2.

  It cites Advani et al. (sources.md [12]) on the limits of empirically calibrated simulations,
  with sec. 3.2.1 and 3.2.2 for this design's own limits.
- **`validation-methods.md`** gets a technical section:
  - the construction (2.1), including the binary CATE;
  - the exact truth (2.2);
  - identities (I1) and (I2) for each shipped target, and which are exact or first order (2.3);
  - the frozen term and `U_n`, with the order of the approximation, as this plan's derivation;
  - the readings, M3's blind rule, the `passed` rule and the ideal pass rate;
  - the cross-fitting argument;
  - the refuter-table row.

  It says the ATC, the levels other than `E Y(1)`, and RR and OR rest on derivation and exact unit
  tests, with no pilot cell.
- **`refutation.md`**: "Check against a known answer" gains `reassignment`, and "Every test and
  argument" gains `reassignment=`.
- **`nuisance-learners.md`**: the tool list gains the check, and the rev 27 sentence about the
  withdrawn plasmode is replaced by one about A3's reassignment check.
- **`scope-and-refusals.md`**: section 5's refusals. **`evidence.md`**: the study's instrument.
- **API**: `sensitivity-validation.md`, `object-index.rst` and `results-assessment.md` (the
  `learners()` check).
- **`docs/references.md`**: Advani et al. Franklin et al. stays.
- **`roadmap.md`**: the X130 entry lists A3 with its PR, and says Parts B to D will add their own
  reassignment pieces.
- The handoff runs `python -m tests.docs_impact --worktree` and fixes what it lists.

## 10. Tests (unit, fast tier; each with a nonzero witness)

- **T1 exact truth.** On a small fit, the truth equals the brute-force finite sum for these cases:
  continuous (clipped and unclipped), binary in both effect directions, the levels, ATT, ATC, RR
  and OR. Witnesses:
  - flipping the imputation's sign (`A - a` for `a - A`) moves the continuous truth by `2 tau_hat`,
    and the test fails;
  - inverting a thinning ratio fails the binary case;
  - swapping `e` for `1 - e` in the ATT weights fails.
- **T2 identities.** For `n = 8`, enumerate all 256 assignments, and the flips where binary. Check
  (I1) and (I2) exactly, with an arbitrary `Q` and `g`, for the ATE and both levels, and the ATT's
  estimating-equation expectation (I1-ATT) and the ATC's. For RR, OR and the ATT ratio, check the
  first-order identity to a stated tolerance in a large-`n` simulation. Witnesses: with `g = e`,
  `b = 0`; with `g ≠ e`, `b` is nonzero, and flipping the sign of `b` fails.
- **T3 leak witness.** On a constructed law with `Cov(g0(1 - g0), taubar0) ≠ 0`, take the exact
  expectation over assignments under the imputed construction. An in-sample `e` that uses `A_i`
  gives a nonzero conditional bias for an oracle-`Q` AIPW, of the predicted sign. The cross-fitted
  `e` gives none. A second law with the covariance at 0 gives zero systematic bias in both.
- **T4 the withheld variance.** By enumeration, `E[(1/n^2) sum D*_i^2] = V_c + U_n` for `g ≠ e`,
  with `b` nonzero, and `U_n = Delta_n` when `g = e`. The `band_readings(withheld_variance=)` bias
  half-width, ratio and jitter match it. `withheld_variance=0` reproduces today's readings bit for
  bit. This includes A3-1's (m3): the SE ratio moves by exactly `sqrt(1 + U_n/s^2)`.
- **T5 draws.** Row order, every non-treatment and non-outcome field, and the declarations are
  kept. Both arms appear. The draws are seeded and reproducible.
- **T6 selection.** The smallest out-of-fold log loss is picked. The user's learner appears as
  "yours". Paired SEs match a direct computation. `yours_tied` is set when "yours" is chosen or
  within one SE, and not otherwise. A known mechanism skips selection.
- **T7 refusals.** One per bullet of section 5, each checking its text and reason.
- **T8 summary and verdicts.**
  - The summary contract of the existing generated tests, with fixtures in
    `tests/unit/summary_fixtures/`, the scope sentence and the descriptive lines.
  - `passed` is `None` for a binary outcome and for `yours_tied`, and a bool otherwise.
  - Wiring (A3-1's (m1)): with the truth replaced by the refits' mean, the bias reading is exactly
    0, and the test fails if the reading used any other truth.

## 11. Open questions

**Decided by the thread** (recorded, not open):

- **Q4, binary outcomes.** Readings only. Eric chose option A on 2026-12-02 at 02:45Z.
  - Continuous outcomes keep bias and coverage verdicts, subject to G1 to G4.
  - Binary outcomes print readings with places, and `passed` is `None`.
  - The pilot and study measure binary P-mis detection at `n = 1000` and `4000`, with no gate.

  *Switch, for a later revisit on large binary data sets.* Binary verdicts would need G1 to G4 on
  L2 at a size where detection holds. Review 1 measured 2 of 12 at `n = 1000` with `U_n`, so G1
  there would pass with probability below 0.001. The revisit would declare a binary verdict cell at
  the smallest `n` where the pilot's and R3's detection shares make G1's predictive pass
  probability at least 0.9, with P-ok2 and P-qg caps as on L1. Until then the readings-only rule
  stands.
- **Q2, targets.** A3 ships the levels, ATE, ATT, ATC, RR and OR, derived in 2.3 and enumerated in
  T2. The other point targets are refused with the reason in section 5.
- **Q6, the verdict field.** `passed` exists only where a verdict exists, and is `None` elsewhere
  (2.4).
- **Q9, scope.** A3 covers point binary treatments. Parts B to D add their own learned-law pieces
  later. They inherit `U_n`, because any outcome-kept design carries the frozen term.

**Design calls made here, following review 1:**

- **Q1, effect default.** Keep `"constant"`. The `cate` arm (P-mis, P-qg, P-ok2 on 10 L1 samples
  each) is printed. The default switches to `"cate"` only under a fresh declaration, and only if
  the arm shows both:
  - no confident fail with `U_n` for P-ok2 or P-qg;
  - a higher P-mis mean-bias fraction, with a paired 95% interval of the difference above 0.
- **Q3, gate levels.** Re-declared as G1 to G4 and S6 above, with their pass probabilities and the
  family figure. They were set after seeing review 1's 24 samples and this plan's checks, which
  are reported in full.
- **Q5, name.** `reassignment`, with `ReassignmentLaw`.
- **Q7, study size at `n = 4000`.** P-ok2 O = 40, about 65 CPU-h in all. Revisit if the pilot's G2
  rate is near its cap.
- **Q8, library.** Discrete selection over the fixed four plus "yours". "Yours" stays, because it
  makes M3's blind case visible. The stress arm measures the cost of a library without the real
  class.

**Open, for Eric or the thread:**

1. **`passed` under `U_n`** (follows from Q6's decision). A bias reading can be shown inside only
   when `U_n/s^2 < 0.0079` at `R = 400`. In practice that needs the pipeline's propensity to nearly
   reproduce `e`, which is the blind case. M3's tie rule catches most of it, but a pipeline whose
   propensity recovers `e` while scoring more than one paired SE worse can still get
   `passed = True` with no sight of its outcome model.
   - Option A, as written: `passed` is a bool where a verdict exists.
   - Option B: `passed` is `False` when a verdict-carrying reading is outside, and `None`
     otherwise. The tool can then show a problem but never issue a pass.

   Recommendation: B. It follows principle 3 more closely, and it costs nothing a user could
   honestly read from `True`.
2. **P-ok2's entry.** Its real-law readings are unknown. If they fail entry on L1, A3 has no
   flexible valid witness and the pilot stops (section 6). A second candidate, such as a
   cross-validated L2-penalized logistic with splines, could be declared now as a reserve. The plan
   does not, to keep the pilot's declaration small.

## 12. Sources

**Read first-hand:**

- Advani, Kitagawa and Słoczyński, "Mostly Harmless Simulations? Using Monte Carlo Studies for
  Estimator Selection", arXiv 1809.09527v2 (17 Apr 2019). Review 1 read it first-hand. The entry
  is `sources.md` [12]. This plan uses:
  - sec. 1 and 6 (a bootstrap is at least as good for MSE and variance; "no silver bullet");
  - sec. 2.1 and 4.4 (the placebo design);
  - sec. 3.2.1 (arm variance not replicated) and sec. 3.2.2 (parallel surfaces remove
    misspecification), both of which apply to the reassignment design itself (2.5);
  - sec. 4.2 (a constructed population close to this design, with imputed potential outcomes,
    a perturbed estimated propensity and the ATT truth `Pr(D=1)^{-1} E[e(x)(Y(1) - Y(0))]`);
  - sec. 5.1 to 5.3 (Tables 1 to 3).

  The plan's own sources [1] to [6] (`sources.md`) are used only as `plan.md` uses them.

**Unread sources** (named, not cited from memory; the plan's derivations do not rest on them):

- Huber, Lechner and Wunsch (2013), "The performance of estimators based on the propensity
  score", *Journal of Econometrics*. The placebo design's original statement. Known here only
  through Advani et al. sec. 2.1.
- Knaus, Lechner and Strittmatter (2021), empirical Monte Carlo evidence for heterogeneous effects,
  *The Econometrics Journal*. A placebo design with effect heterogeneity, relevant to Q1.
- Abadie, Athey, Imbens and Wooldridge (2020), "Sampling-based versus design-based uncertainty in
  regression analysis", *Econometrica*. Relevant to the conditional readings and `U_n`.
- Imbens (2004), the review of average-effect estimation under exogeneity, *Review of Economics
  and Statistics*. The conditional average treatment effect and its variance.
- Neyman (1923, transl. 1990) on the conservative finite-population variance. `Delta_n` is its
  analogue here.
- The published version of Advani et al. (*Journal of Applied Econometrics*; locators not
  verified).
