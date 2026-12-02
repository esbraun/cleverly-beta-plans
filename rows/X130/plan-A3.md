# X130 Part A3: the reassignment plasmode (plan)

Rev A3-6, 2026-12-02. Code is cited at cleverly-tmle main `f87df5c7` (main is now `d502d02d`, a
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

## Changelog

- **A3-6** (this revision). Remediates review 3 (`plan-review-A3-3.md`; its remediation table
  records each finding).
  - **M1, option (a).** The A3-5 reserve is declared as P-ok4 (P-ok's Super Learner with the
    early-stopped booster). It is a second gated B2 witness, the flexible-outcome one. In stage 0b
    and the pilot, each witness has its own seed blocks, entry and stop rule. B2 holds only if every
    witness that runs holds. Each witness's Super Learner weights are recorded.
  - **M2.** A witness's SE-ratio count enters S6 only if its entry SE-ratio interval lies inside
    (0.85, 1.15); otherwise the count is printed.
  - **The witness change is recorded under the red-cell procedure.** P-ok2's L2 entry failure
    stays as a finding, and no further swap is allowed without a stage 0b reading.
  - **The minor findings:**
    - the S6 text is updated;
    - the pooled predictive rows are labelled indicative, with their 1-of-20 rows added;
    - the "marginal" label is corrected;
    - `run.py combine` declares the step that combines the two results branches;
    - the weights are recorded.
  - The binary pass probability is recomputed: 0.53 after a clean stage 0b (0.66 before A3-6). The
    restart now costs about 23.5 CPU-h.
- **A3-5**. Records stage 0 and restarts cell B (section 6, "Stage 0 result" and
  "Stage 0b"; section 7.4).
  - Stage 0 marked cell C GO, and its pilot runs as declared. Cell B stopped: P-ok2 failed entry
    on L2 at `n = 4000` on bias, +0.157 SD [0.113, 0.201] against a band of 0.20. P-qg entered at
    both L2 sizes.
  - The diagnosis is a rate product. P-ok2's depth-2 booster is underfit on this law's extreme
    propensities (RMSE 0.116, against 0.034 for the selected class). The outcome Super Learner
    misses L2's step term (RMSE 0.06). Their product is +0.126 SD, and replacing either nuisance
    with a good one removes it.
  - The new cell B witness is P-ok3: P-ok2's booster propensity, with P-ok's outcome library plus
    P-qg's outcome learner as a third member. Its entry and 10 reassignment samples run first, as
    stage 0b on a fresh stream, under the stage 0 stop rule. Cell B's other arms are unchanged.
  - Code: `run.py stage0b`, `decide0b`, `pilot --cells B` and `summarize --cells B`, with a restart
    brief and its own results branch. Cell C's code paths are unchanged.
  - Q4 is decided (Eric, 06:08Z). The binary readings-only switch becomes a historical note.
- **A3-4**. Remediates review 2 (`plan-review-A3-2.md`; its remediation table
  records each finding), and makes the pilot runnable.
  - Stage 0 comes first: the entry simulations, then 10 P-ok2 reassignment samples per gated cell,
    under a declared stop rule. Pass probabilities are recomputed (section 6).
  - The engine's oracle-outcome P-ok2 figures are removed (M1).
  - A fail-only test state gets its own verdict word, report text, `learners()` reading and
    `bool()` behaviour, pinned in T8 (M3; sections 2.4, 4 and 10).
  - The coverage jitter is `Delta_n + 2 Cov_n/n`, not `U_n` (m1). The frozen-outcome bootstrap's
    figures are labelled oracle bounds (m2). The `n = 4000` refits are labelled `R = 200` with
    plain coverage (m3). B4 uses phase 0's 1.19 SD (m4).
  - Every committed script is self-contained (N1).
  - The pilot code, its smoke and the runner brief are in place (section 6.1).
- **A3-3**. It follows the binary-detection research (`a3-binary/report.md`,
  section 7.3) and the thread's decisions.
  - `passed` is `False` or `None`, never `True`, for every outcome type. The only verdict is a
    confident fail (2.4).
  - Yes/no outcomes report confident fails like continuous ones, on the recommended option of
    Eric's open card. The earlier readings-only rule is kept as a switch (section 11).
  - L2's gated cell moves to `n = 4000` (cell B), and L2 at `n = 1000` becomes a printed arm with
    one false-alarm gate (B5).
  - `U_n` is documented as conservative by about 22% in SD, with the frozen-outcome parametric
    bootstrap named as the exact alternative (2.3).
  - A per-sample resolution sentence of about one estimate-SD is added to the scope sentence and
    the docs.
  - Section 3 gains three rejected rows: the paired contrast, log-scale targets and arm levels, and
    half-sample copies. `cate` stays refused for binary outcomes.
  - The reference-effect correlation and P-qg's drift with `n` are printed.
  - M3's withholding becomes a note, a design call that follows from never passing.
  - The pilot is re-sized to about 26 CPU-h, with the family pass probability recomputed (section 6).
- **A3-2.** Remediates review 1. Details are in the next section, which is kept as written then.
  Its binary readings-only rule and its `passed = True` are superseded by A3-3.
- **A3-1.** The first draft.

## Changes from A3-1 (rev A3-2)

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
sample-level variance `U_n` that a conditional design withholds. `U_n` is conservative, by about 22%
in SD on L2. A reading wholly outside its band is reported as a confident fail, on any outcome type,
subject to the pilot. No reading is ever reported as a pass.

Evidence on the shipped construction (imputed other arm, cross-fitted selected `e`, `R = 400`,
`n = 1000`):

| | L1, P-mis (true bias 1.62 SD) | L2, P-mis (true 0.68 SD) | P-qg (valid on the real law) |
| --- | --- | --- | --- |
| mean bias reading, 12 samples (review 1) | 1.37 (SD 0.46) | 0.42 (SD 0.27) | 0.01 (L1), -0.08 (L2) |
| confident fails, plain interval | 12 of 12 | 8 of 12 | 5 of 24 (false alarms) |
| confident fails, with `U_n` | 11 of 12 | 2 of 12 | 0 of 24 (limit-based); 0 of 12 (refit-based, section 7.2) |
| L2 at `n = 4000` (true 1.19 SD), 20 refits at `R = 200`, coverage plain (section 7.3) | | 1.00 (SD 0.17); 20 of 20 with `U_n` | 0 of 20 with `U_n` (2 of 20 plain) |

At `n = 4000` on L2 the binary-detection research's refits (`R = 200`, 20 samples) read P-mis at
1.00 SD (SD 0.17), against phase 0's direct-simulation truth of 1.19 (population limit 1.22). All 20 were confidently outside with
`U_n`. P-qg had 0 of 20 false alarms with `U_n`, and 2 of 20 without (section 7.3).

`U_n` removes P-qg's false alarms and keeps detection wherever the misspecification exceeds about
one estimate-SD. That is the design's per-sample resolution, for any outcome type, because the
frozen sample error does not shrink in SD units as `n` grows (2.3, item 2). On L2 at `n = 1000`,
P-mis's true bias is only 0.65 SD, and even an oracle construction detects about half the samples.
The law limits detection there, not the method.

The tool's only verdict is a confident fail, for every outcome type, and it never reports a pass
(2.4). Detection also depends on the library holding the real propensity's class: without the
pairwise member, selection lands on main terms and P-mis reads about 0 (section 7.2, stress arm).
The pilot (section 6: stage 0 about 7.7 CPU-h, then the gated pilot about 23.5) gates continuous verdicts on L1 at `n = 1000` and binary
verdicts on L2 at `n = 4000`. Stage 0 has run. Cell C is GO. Cell B stopped, because P-ok2's
two nuisance errors multiply into a bias of 0.16 SD on L2 at `n = 4000` (section 7.4). Cell B
restarts behind its own stage 0b with two gated witnesses (about 7 CPU-h, then about 16 for cell B's
arms). P-ok3's outcome library holds the law's class. P-ok4 is flexible on both sides (rev A3-6).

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
   cross-fitted and scored, even then, so the blind note (2.4) can apply. An array of probabilities is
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

   **Per-sample resolution.** Both `F_n` and the draws' SD scale as `n^{-1/2}`, so in SD units of
   the estimate the frozen term's SD does not shrink with `n`. A fixed misspecification's signal
   grows like `sqrt(n)` in the same units. The binary research measured the frozen SD at 0.19
   (exact) to 0.24 (`U_n`) on L2, and 0.25 for P-mis on L1. A reading is therefore confidently
   outside the 0.20 band only beyond about 0.6 to 0.7 SD. The design resolves a misspecification
   of about one estimate-SD per sample, for any outcome type (section 7.3). On L2 at `n = 1000`,
   P-mis's true bias is 0.65 SD, and even an oracle construction detects 0.49 of samples. At
   `n = 4000` it is 1.22 SD, and the shipped construction detects 20 of 20 refits.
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
   real-law 0.925 and 0.919. That check used the `sqrt(U_n)` jitter, which A3-4 replaces for
   coverage (item 4). A unit test checks the identity exactly (T4).

   **`U_n` overstates the frozen variance.** `U_n` treats each row's whole outcome deviation as
   sample error. But the pipeline's refit absorbs part of it: the outcome learner fits some of the
   row's own noise, and that part cancels from `b`. On L2 at `n = 1000`, the frozen SD under the
   true outcome law, with the construction held fixed, was 0.181, against 0.243 from `U_n`. So
   `U_n` overstates by about 22% in SD (section 7.3). An attribute-residualized `U_n`, after Abadie
   et al.'s Lemma 3, did not shrink it.

   A **frozen-outcome parametric bootstrap** could measure the frozen variance directly. It would
   redraw the observed outcomes from a *fitted* outcome law given `(W, A)`, rebuild the selection,
   the reference and the construction on each redraw, refit the pipeline, and take the spread of
   the bias reading. Review 2 (m2) pointed out that the research's figures come from an oracle
   version: it redrew outcomes from the true law and held `e` and the reference fixed. So 0.181 is
   exact only under the true law with the construction fixed, and the research's detection lift on
   L2 at `n = 1000`, from 0.17 to 0.28, is an upper bound. A shipped version needs a fitted outcome
   law, which brings back rev 27's smoothing problem. It would cost at least 5 times the refits.
   A3 does not build it, and section 11 leaves a later row open.

   **Direction of the overstatement.** For the bias reading, it is conservative: it costs
   detection power, not false alarms. For the SE ratio, `U_n` in the denominator makes the reading
   low by the same overstatement, which moves it toward the lower edge, that is, toward an "SE
   short" fail. For coverage, A3-4 no longer adds `U_n` (item 4).
4. **What each reading uses `U_n` for.**
   - **Bias.** The half-width is `1.96 sqrt(s^2/R + U_n)`. The bias reading asks about the
     pipeline's systematic error on laws like this sample, the signal. The sample's `bbar` holds
     the signal plus `F_n`, whose variance over samples is the `b`-spread part of `U_n`. The
     `Delta_n` and covariance parts do not enter `psi_hat - psi_n`, so the interval is
     conservative by `Delta_n + 2 Cov_n(taubar, b)/n`. That is 0 for a continuous unclipped
     outcome. Review 1 asked for `U_n` in all three readings, and the plan keeps one quantity for
     simplicity, at that stated cost on binary outcomes. On L2, `Delta_n/s^2` was 0.002 to 0.020
     (review 1), small beside the `b`-spread. Binary outcomes now carry a one-sided verdict, and
     extra conservatism costs them only detection power. Separately, `U_n` overstates the frozen
     variance itself (item 3).
   - **SE ratio.** The ratio is `mean SE / sqrt(s^2 + U_n)`. It reads low by `U_n`'s
     overstatement (item 3). The pilot's S6 rule counts P-ok2's and P-qg's "SE short" fails, so
     that effect is measured where it matters.
   - **Coverage** (changed in A3-4; review 2, m1). The frozen deviation `F_n` is already realized
     in `psi_hat - psi_n`, through `bbar`. The only part of the superpopulation error that the
     conditional design does not realize is `psi_n`'s own spread. So on draw `r` the truth is
     jittered as `psi_n + sqrt(J_n) Z_r`, with `J_n = max(0, Delta_n + 2 Cov_n(taubar, b)/n)` and
     `Z_r` from the test's own seed stream. A draw counts as covered when
     `|psi_hat_r - psi_n - sqrt(J_n) Z_r| <= 1.96 se_r`. `J_n` is 0 for a continuous unclipped
     outcome, and small on L2.

     A3-3 jittered by `sqrt(U_n)`. That counts the `b`-spread a second time, on top of `U_n`'s
     own overstatement. Under a fail-only verdict it also moves coverage toward a "coverage low"
     fail. At `U_n/s^2 = 0.16` the jitter alone takes nominal coverage to about 0.931. The pilot
     prints coverage three ways: as shipped (`J_n`), with the `sqrt(U_n)` jitter, and plain.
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
- coverage with the truth jittered by `sqrt(J_n)`, `J_n = max(0, Delta_n + 2 Cov_n/n)` (2.3, item 4).

Each reading states one of three places: inside, not shown inside, or outside (`_band_place`).

**The verdict is one-sided: a confident fail, never a pass** (decided in the thread, 2026-12-02,
from Eric's standing principle that no tool prints a verdict that a learner is adequate). It
applies to every outcome type. Eric decided (2026-12-02 06:08Z) that yes/no outcomes report a
confident fail whenever the data support one, so there is no binary-specific readings-only rule
(section 11, Q4).

- A reading that carries a verdict and lies wholly **outside** its band is a confident fail. Its
  text says what kind: bias above or below the band, the SE short or long, coverage low or high.
- **Inside** and **not shown inside** are printed as places, and they are never called a pass. An
  inside bias reading needs `U_n/s^2 < 0.0079` at `R = 400` (from `1.96 sqrt(1/R + U_n/s^2) <
  0.20`). That needs `b` to be nearly constant, which in practice means a propensity that nearly
  reproduces `e`. That is exactly when the bias reading cannot see the outcome model, so an inside
  place carries no information about the outcome learner.
- **`passed`** is `False` when any verdict-carrying reading is confidently outside its band, and
  `None` otherwise. It is never `True`, for any outcome type.
- **The fail-only state** (review 2, M3). Today `passed is None` means "descriptive" or "no
  registered study licenses a verdict", and the summaries say so. A reassignment test whose
  readings carry verdicts and showed no confident fail is neither. So the test carries an explicit
  flag, `fail_only = True`, and its no-fail state has its own wording everywhere it is rendered:
  - `RefutationTest.verdict` returns `"no_confident_fail"` (not `"descriptive"`) when `fail_only`
    is set and `passed is None`, and `"failed"` when `passed is False`;
  - the refute summary's evidence words and readings, and `learners()`'s reading, print: "No
    reading is confidently outside its band. This check never reports a pass.";
  - `LearnerCheck.flagged` is `True` after a confident fail and `None` otherwise, never `False`,
    which would read as "not flagged";
  - a reassignment test whose type's verdicts did not ship (a failed pilot gate) has
    `fail_only = False`, and it renders as descriptive, as today.

  **`bool(report)`.** `RefutationResult.passed` keeps its rule: `False` if any test failed,
  otherwise `None` if any test has `passed is None`, otherwise `True`. A report holding a fail-only
  test with no confident fail therefore has `passed is None`, even beside generated tests that
  passed, because that test never vouches. `bool(report)` then raises `TypeError` with its own
  text: "this report holds a fail-only check (reassignment), which never reports a pass, so its
  truth value is undefined; read report.passed is False for a confident fail, and each test's
  verdict". A report with any confident fail is `False`. The docs state this, and T8 pins it.
- **Bias and coverage** carry a verdict on every outcome type, subject to the pilot's gates for that
  type (section 6). If a type's gates fail, its readings print with no verdict, and `passed` is
  `None` for it.
- **The SE ratio** carries a verdict only if the pilot's S6 holds. Otherwise it is a reading, and
  the summary points to the X129 full-refit bootstrap for the SE question.

**When your own propensity learner is selected (M3, now a note).** In A3-2, bias and coverage
carried no verdict when the chosen learner was "yours", or "yours" lay within one paired SE of the
chosen log loss. The reason was that a guaranteed inside place would read as a pass. With no pass
in the vocabulary, that reason is gone. A confident fail in the blind case is still evidence of a
problem, for example a coverage fail from a short SE. So A3-3 keeps the readings' verdicts there.
It replaces the withholding with a note printed on the bias and coverage readings: "the generated
propensity is one your propensity model already fits (`yours_tied`), so the bias reading cannot
see your outcome model; read the outcome-only line, and do not read the absence of a fail as
reassurance." The selection table still prints the paired SEs. This is a design call made here,
and section 11 lists it for the thread.

**The ideal false-fail rate** (replacing A3-2's ideal pass rate, N4). The implementation computes,
from the bands alone, the probability that a pipeline with `g_hat = e`, no bias and a calibrated SE
shows a confident fail on any verdict-carrying reading, at the test's `R` and measured `U_n/s^2`,
and it prints that figure. At `R = 400` it is below 0.001: each reading would have to sit about 6
of its own SDs beyond its band edge.

**Descriptive lines**, which carry no verdict:

- *Outcome-only bias.* The mean over draws of the refit's untargeted plug-in
  `(1/n) sum (Q_hat_1 - Q_hat_0)`, less `psi_n`, in SD units with its interval. It reads what the
  outcome learner leaves for targeting to correct, and it is not blind when the propensity learner
  recovers `e`. A flexible learner's plug-in is biased at first order, so it has no band. It does
  not reliably flag a misspecified outcome model either. In section 7.2's stress arm it read -0.33
  to -0.06 SD for P-mis on L1. In the binary research's engine stress arm it read -0.19 SD against
  a real-law +0.47 (section 7.3).
- *Propensity recovery.* The mean over draws of the root mean square of `g_hat - e`, and
  `1 - mean (g_hat - e)^2 / Var_n(e)`, the share of `e`'s variation the pipeline recovered.
- *Withheld variance.* `U_n / s^2`, split into its `Delta_n` and `b`-spread parts, with the note
  that `U_n` is conservative (2.3, item 3).
- *The propensity selection table:* each learner's out-of-fold log loss on the real treatment,
  its paired SE against the chosen learner, the chosen one, the "yours" row and `yours_tied`, and
  the share of `e` at the clip.
- *The reference effect* (`tau_hat`, or `P0_hat` and `P1_hat`), and the count of failed refits.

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
  them. If "yours" wins or ties, the readings carry the blind note (2.4). A convex Super Learner combination was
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
  Q1 in section 11). For binary outcomes `cate` stays refused. The binary research found that
  fitted latent couplings detect P-mis on L2 at `n = 1000` in 0.05 of samples, against 0.17 for
  the thin and flip (section 7.3). A coupling built on the true surfaces reached 0.25, but those
  surfaces are unavailable.
- **The binary imputation's residue follows the reference effect.** On L2 the bias reading
  correlates with the cross-fitted reference effect `P1_hat - P0_hat` at -0.55 for P-mis and -0.47
  for P-qg (section 7.3). The imputation's residue moves with the reference's own estimation
  error. That error shrinks with `n`, but in SD units a fixed residue grows like `sqrt(n)`. The
  engine put P-qg's mean at -0.06, -0.05 and -0.10 SD at `n = 1000`, 2000 and 4000. The pilot and
  the study print both quantities (section 6). The thin and flip still keeps 69% of P-mis's true
  bias at `n = 1000`, and 81% at `n = 4000`.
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
> from this sample's own outcomes, so a misspecification smaller than about one standard deviation
> of your estimate is usually not shown confidently, which is typical of binary outcomes at
> moderate sample sizes. A reading whose interval lies wholly outside its band is reported as a
> confident fail and is strong evidence of a problem on a law like your data. The check never
> reports a pass: a reading inside or near its band says nothing about whether your learners are
> adequate, and the size of a reading does not bound your pipeline's error on the real law.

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
7. **Resolution.** Bias smaller than the band plus the interval's half-width, about one
   estimate-SD per sample, for any outcome type (2.3, item 2). On L1 with P-mis's propensity, the
   half-width with `U_n` was 0.41 to 0.78 SD (review 1). On L2 it was 0.39 to 0.48 SD at
   `n = 4000` (section 7.3). So a bias is shown confidently only beyond about 0.6 to 1.0 SD for such
   a pipeline. Binary outcomes at moderate `n` often fall below that.
8. **A pass.** The check reports confident fails only (2.4).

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
| (c) Readings only, with no bands | Adopted for the descriptive lines, and for the SE ratio if S6 fails. The banded readings keep a one-sided verdict, a confident fail, where the pilot's gates for the outcome type hold. A3-2's binary readings-only rule became a switch in A3-3, and Eric's decision of 2026-12-02 06:08Z retired it (section 11, Q4). |
| Paired contrast with a reference pipeline: read the user's estimate minus a reference pipeline's on the same draws (binary research, option b) | It cancels no frozen error: the contrast's SD was 0.16 to 0.19, the same as a single reading's. What it identifies is a disagreement between two outcome learners, which is a ranking of learners, against principle 3. The reference's own error shifts the valid P-qg by -0.18 SD, and the shift grows with `n` (section 7.3). |
| Read log-RR, log-OR or the arm levels instead of the ATE, or add a sign test or a one-sided test, to gain power on binary outcomes (option c) | No gain. The log scales read 0.44 and 0.45, against 0.45 for the ATE, with the same frozen term. The arm levels carry `sqrt(U_n)` of 0.5 to 0.6. A sign test has nothing to work with, because one sample shares one frozen term. A one-sided test detects only 0.17 to 0.23 at `n = 1000`. The shipped targets are still read on their own scales (2.3); they are not used as a power device. |
| Half-sample copies, cross-fitting the construction, or a jackknife, to remove the frozen term (option a) | With continuous `W`, `sum c_i Y_i` is the only estimator unbiased for every outcome surface, and its variance is the frozen term. So no rearrangement of the rows removes it. Half-sample copies also halve the pipeline's `n`. The frozen term can only be measured, by `U_n` (conservative) or by the frozen-outcome bootstrap (exact, about 5 times the refits; 2.3, item 3). |
| Widen only by the frozen scale, `b`-spread alone, in the bias interval | It is exact for the bias reading's target. The thread asked for one `U_n` in all three readings. For continuous outcomes `U_n` equals the `b`-spread. On binary outcomes `U_n` is conservative by `Delta_n + 2 Cov_n/n` (2.3, item 4). On L2, `Delta_n/s^2` was 0.002 to 0.020, small beside the 22% overstatement that both share (2.3, item 3). The exact fix for both is the frozen-outcome bootstrap, not the `b`-spread alone. |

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
    yours_tied: bool  # "yours" chosen, or within one paired SE of the chosen loss (blind note)
    clipped_share: float
```

- `refute(result, tests=("reassignment",), reassignment=ReassignmentLaw(...), n_replicates=400)`.
  `"reassignment"` joins `_KNOWN_TESTS` and `_GENERATED_TESTS` (`refute.py:851,866`),
  `CHECKPOINTED_TESTS`, `_planned_refits`, and the vocabulary. The planned refits are `R`, plus the
  selection's `5 K` fits and the reference's `2 K`.
- `RefutationTest` gains `fail_only: bool = False`. `verdict` returns `"no_confident_fail"` for a
  fail-only test with `passed is None`. `vocabulary.EVIDENCE_WORDS` and `REFUTATION_READINGS` gain
  matching fail-only entries, `_opt_in_reading` gains its fail-only text, and
  `RefutationResult.__bool__` gains the fail-only `TypeError` text (2.4).
- It returns one `RefutationTest` whose readings carry no generator label. Its `extras` hold the
  descriptive lines of 2.4, and `scope_sentence` holds 2.6. Its `passed` follows 2.4. It is `False`
  when a verdict-carrying reading is confidently outside its band, and `None` otherwise. It is
  never `True`. Each reading records whether it carries a verdict, and why not when it does not.
  Readings record the blind note when `yours_tied` holds.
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
- **`effect` other than "constant", "cate" or 0.0:** `INVALID_DECLARATION`.
- **`effect="cate"` on a binary outcome:** `IMPLEMENTATION_GAP`, X130. Text: "a fitted effect for a
  binary outcome needs a coupling of the two potential outcomes; the fitted couplings tried lost
  most of the reading's sensitivity, so A3 imputes binary outcomes with the constant-ratio flip
  only." A3-2 used `INVALID_DECLARATION`. This is a well-posed request that A3 does not build, so
  the gap reason fits.
- **A library member without `predict_proba`:** `INVALID_DECLARATION`, the withdrawn code's text.
- **Fewer than `_MINIMUM_BAND_DRAWS` replicates:** refused. Between that and `minimum_draws`, the
  readings print at `L1`, as today.

## 6. The separating pilot (declared before any study)

**Purpose.** For each outcome type, decide whether the bias and coverage verdicts ship. A verdict
here is a confident fail, never a pass (2.4). The verdicts ship if the readings separate P-mis from
valid pipelines, keep a substantial part of P-mis's error, and rarely fail a valid pipeline. The
pilot also decides whether the SE ratio gets a verdict (S6).

**Cells.**

- **Cell C (continuous):** L1 at `n = 1000`, gated.
- **Cell B (binary):** L2 at `n = 4000`, gated. The binary research (section 7.3) shows that on L2
  at `n = 1000` the law limits detection, not the method: P-mis's true bias is 0.65 SD, and even an
  oracle construction detects 0.49 of samples. At `n = 4000` the true bias is 1.22 SD, comparable
  to L1's 1.62 at `n = 1000`.
- **L2 at `n = 1000`:** a readings arm. It is printed, except for one false-alarm gate (B5).
  Confident fails are reported at every `n`, so a binary false-alarm rate at the smaller size is
  worth gating, and P-qg makes that cheap.

**Laws.** L1 (continuous) and L2 (binary, `c1 = 0.5` as phase 0 chose), from
`tests/studies/_learner_assessment_laws.py`, unchanged.

**Pipelines.**

- **P-ok, P-mis and P-ins:** as declared (`PIPELINES`). True values come from phase 0's direct
  simulations: P-mis's bias is 1.62 SD on L1 and 0.68 SD on L2 at `n = 1000`, and 1.19 SD on L2 at
  `n = 4000` (`R = 2000`; `plan.md` phase 0 results and review 20's check table). P-ins's SE ratio
  is 0.577 on L1. B4 uses phase 0's 1.19, so its threshold is 0.40 SD, and no new P-mis entry run
  is needed (review 2, m4). The population limit, 1.22, agrees.
- **P-qg:** P-par's outcome learner on L1's own basis (least squares on L1, logistic on L2), with
  P-mis's main-terms logistic propensity. Review 1's direct simulation (1000 draws, `n = 1000`)
  puts every reading inside its band on both laws: bias -0.009 and -0.013, SE ratio 0.935 and
  0.905, coverage 0.925 and 0.919.
- **P-ok2 (M1):** P-ok's outcome Super Learner with
  `HistGradientBoostingClassifier(max_depth=2, max_iter=100, learning_rate=0.1, min_samples_leaf=40,
  early_stopping=False)` as its propensity. That is a flexible propensity outside the selected
  class: in section 7.2 it was never within one paired SE of the pairwise member (z 1.8 to 4.9).
- **P-ok3 (rev A3-5), cell B's witness:** P-ok2's booster propensity, with P-ok's outcome Super
  Learner library plus P-qg's outcome learner (logistic regression on L1's basis) as a third
  member. It replaces P-ok2 in cell B, where P-ok2 failed entry ("Stage 0 result" below; section
  7.4). Its propensity is outside the selected class and never near a tie: in 20 L2 samples at
  `n = 4000`, the booster's out-of-fold log loss sat 6.8 to 10.1 paired SEs above the selected
  pairwise member's. Its outcome library holds L2's class, as the selection library holds the
  propensity's. P-ok2 stays cell C's witness. In the screen (section 7.4) it tracked the basis-only
  reference to within 0.03 SD, so in effect it is P-qg's outcome learner with a booster
  propensity (review 3, M1). It certifies the class-holding case only.
- **P-ok4 (rev A3-6), cell B's flexible-outcome witness:** P-ok's outcome Super Learner, with a
  depth-2 booster that stops early on a 10% validation split (up to 1000 rounds). It is the A3-5
  reserve. Its propensity is outside the selected class and never ties (z at least 5.0 in the
  screen). Neither nuisance carries the law's class, so its validity rests on a small remainder,
  about +0.09 SD (section 7.4). B2 needs both witnesses because they certify different cases:
  - P-ok3: no false alarm when the outcome is right and the propensity is a mis-shaped booster;
  - P-ok4: no false alarm when both nuisances are flexible and imperfect.
- **Entry** is part of stage 0 (below): direct simulations at `R = 2000` of P-ok2 and P-qg on L1 at
  `n = 1000` and on L2 at `n = 4000`, and of P-qg on L2 at `n = 1000`. A witness enters a cell if
  its bias and coverage readings' 95% intervals lie inside the bands there. Its SE ratio is
  recorded. Review 2's direct simulation of P-ok2 on L1 (600 draws) read bias 0.081 (0.001,
  0.161), SE ratio 0.989 (0.934, 1.047) and coverage 0.937 (0.914, 0.955). At `R = 2000`, entry on
  L1 then fails with probability about 0.05.

**P-ok** is printed on L1. Its "yours" is the always-chosen pairwise member, so it carries the
blind note on every sample (2.4). It is a structurally easy false-alarm case, and a check that
the note is wired.

**Stage 0 (declared now, run first; review 2, M2).** P-ok2 is about 60% of the pilot's cost, and
its two false-alarm gates carry the lowest predictive pass probabilities. Stage 0 settles it before
any gated fit.

1. **The entry simulations**, as listed above (budgeted; moved first, no added cost).
2. **Ten P-ok2 reassignment samples per gated cell** (cells C and B), at `R = 400`, run as shipped,
   on their own stream label `a3-stage0`. They are printed and never reused in a gate.

**The stop rule**, applied mechanically by `run.py decide` after stage 0, for each outcome type:

- **Continuous (cell C) stops** if P-ok2 or P-qg fails entry on L1, or if P-ok2 has at least 2
  confident fails (bias or coverage, as shipped) in its 10 stage-0 samples.
- **Binary (cells B and L2 at `n = 1000`) stops** if P-ok2 or P-qg fails entry on L2 at `n = 4000`,
  P-qg fails entry on L2 at `n = 1000`, or P-ok2 has at least 2 confident fails in its 10 stage-0
  samples in cell B.
- A stopped type's result goes to the thread for diagnosis. A reserve witness, if one is needed,
  is declared then, under a fresh declaration, before any gated fit. The other type runs as
  declared.
- Otherwise the pilot runs on fresh blocks. The caps and gates do not move after stage 0.

At a true P-ok2 confident-fail rate of 0.03 the rule stops a type with probability 0.035; at 0.05,
0.086; at 0.10, 0.26. The predictive probability, from the 3 samples in hand, is 0.31.

**Stage 0 result** (2026-12-02; results branch `claude/project-thread-vt4nh2-a3-run` at
`47557b1`, `results/stage0/`).

| entry, `R = 2000` | bias (SD) | SE ratio | coverage | place |
| --- | --- | --- | --- | --- |
| P-ok2, L1, `n = 1000` | +0.116 [+0.072, +0.160] | 0.971 [0.941, 1.002] | 0.930 [0.918, 0.941] | enters |
| P-qg, L1, `n = 1000` | -0.046 [-0.090, -0.003] | 0.937 [0.907, 0.967] | 0.932 [0.920, 0.943] | enters |
| P-ok2, L2, `n = 4000` | +0.157 [+0.113, +0.201] | 0.887 [0.860, 0.916] | 0.903 [0.890, 0.916] | **fails**: the bias interval's upper end, 0.201, is outside 0.20 |
| P-qg, L2, `n = 4000` | +0.022 [-0.021, +0.066] | 0.935 [0.907, 0.964] | 0.925 [0.913, 0.937] | enters |
| P-qg, L2, `n = 1000` | -0.002 [-0.046, +0.042] | 0.925 [0.896, 0.954] | 0.926 [0.914, 0.937] | enters |

- P-ok2's reassignment samples had 0 of 10 confident fails in cell C and 0 of 10 in cell B.
  Cell B's SE-ratio readings were 0.85 to 0.94, none confidently outside.
- The stop rule marked cell C GO and cell B STOP. Cell C's pilot runs as declared, and its results
  stay as they are.
- P-ok2's failure on L2 is the bias of a product of two nuisance errors, which grows like
  `sqrt(n)` in SD units (section 7.4). Cell B restarts with P-ok3 and P-ok4 through stage 0b.

**Red-cell record: the witness change** (`guide/studies.md`; cleverly's method-benchmarking "Red
cells").

- **What was red:** P-ok2's entry on L2 at `n = 4000`, a bias of +0.157 SD [0.113, 0.201].
- **Diagnosis:** a design bug that makes the cell measure the wrong thing. The gated witness is not
  a valid pipeline on the real law, so B2 could not read false alarms. The cause is a rate
  product (section 7.4), not a defect in the readout.
- **Route:** fix the design under a fresh declaration commit (A3-5, then A3-6), which states what
  changed and why.
- **What changed:** B2's witness. P-ok3, chosen after stage 0, passes by carrying the law's
  outcome class, which is the easier direction (review 3). So A3-6 also declares P-ok4, the
  flexible-outcome witness, so that B2 is not made easier than P-ok2's declaration intended.
- **What did not change:** the law, the bands, the caps, cell C, and every other cell B arm. Entry
  and the pilot run on fresh streams. The candidates were screened on seeds no stream uses.
- **Kept as a finding:** the flexible booster-propensity pipeline P-ok2 is biased by +0.16 SD on L2
  at `n = 4000`. Section 9 reports it with the study's rates, and the docs' learner guidance may
  cite it.
- **No further swap.** No witness is added, dropped or replaced without its stage 0b reading. A
  witness that stage 0b stops is not replaced under this declaration.

**Stage 0b (rev A3-5 and A3-6, cell B's restart; declared before it runs).** It runs on a fresh
stream, `a3-stage0b` (seeds from 9,400,000), which no run or probe has used. Each witness has its
own blocks.

| witness | entry block (direct simulation, `R = 2000`, chunks of 100) | sample block (10 samples, `R = 400`) | pilot block (30 samples) |
| --- | --- | --- | --- |
| P-ok3 | `e0b-B-ok3` (offset 0) | `s0b-B-ok3` (10,000) | `B-ok3` in `a3-pilot` (8,000) |
| P-ok4 | `e0b-B-ok4` (20,000) | `s0b-B-ok4` (30,000) | `B-ok4` in `a3-pilot` (9,000) |

Entry uses the rule above. The reassignment samples are printed and never reused.

**The stop rule (stage 0b),** applied mechanically by `run.py decide0b`:

- **Each witness** stops if it fails entry, or if it has at least 2 confident fails in its 10
  samples. Bias and coverage count, as in stage 0. SE-ratio fails do not count: they belong to S6
  (review 3, N1).
- **The binary type** stops if either of stage 0's P-qg entries on L2 had failed (both entered,
  and they are kept as recorded, not rerun), or if no witness is GO.
- **Otherwise cell B's pilot arms run,** with B2 on each GO witness. A stopped witness's pilot arm
  does not run, and it is not replaced. Every other cell B arm runs as declared: their blocks have
  never been run.
- **B2 holds only if every witness that ran holds** under the cap of 2 of 30.
- **If P-ok4 stops,** B2's claim narrows to the class-holding case. The summary says so: "the
  flexible-outcome binary case is untested (P-ok2 invalid on L2 at `n = 4000`; P-ok4 stopped at
  stage 0b)".
- **If P-ok3 stops,** B2's claim narrows to P-ok4's case.
- **If both stop,** the binary type has no verdict from this pilot, and the result goes to the
  thread.

The count rule stops a sound witness with probability 0.035 at a rate of 0.03, and 0.086 at 0.05.
Predicted from the `R = 600` screens (section 7.4):

| witness | screen at `R = 600` | P(fails the `R = 2000` entry) |
| --- | --- | --- |
| P-ok3 | bias +0.008 SD [-0.072, +0.088]; SE ratio 0.894; coverage 0.918 [0.893, 0.939] | about 0.03, almost all from coverage |
| P-ok4 | bias +0.063 SD [-0.017, +0.143]; SE ratio 0.979; coverage 0.927 [0.903, 0.946] | about 0.03, almost all from bias |

The bias interval would fail only above 0.156, about 2 screen SEs above P-ok4's estimate. Its
expected `R = 2000` interval is about [+0.02, +0.11]. The remainder diagnostic, +0.09 SD, puts the
true bias near the upper half of that range.

**Samples.** The real samples are `draw_law(law, n, seed)`, with fresh seeds under the stream label
`a3-pilot`. They are disjoint from phase 0, Part A, review 1, this plan's checks and the binary
research, and a smoke never touches them. `draw_law` draws `(W, A)` before the outcome, so L1 and L2
share `(W, A)` for a seed. Each cell, and each gated pipeline within a cell, therefore gets its own
seed block. The gates are then independent given their rates, and each family probability is a
product.

On each sample the tool runs as shipped: `ReassignmentLaw()` defaults, the clip `5/(sqrt(n) log n)`
(the fits' recorded `g` bounds), and `R = 400`.

**Arms (after stage 0).**

| cell | arm | pipeline and samples | role |
| --- | --- | --- | --- |
| C | G1, G4 | P-mis, its block of 30 | gates |
| C | G2 | P-ok2, its 30 | gate |
| C | G3 | P-qg, its 60 | gate |
| C | S6 | P-ins, the first 10 of P-mis's block | decides the SE ratio's verdict |
| C | P-ok | first 10 of P-ok2's block | printed |
| C | stress | P-mis and P-qg with the library minus pairwise, first 10 of their blocks | printed (M2) |
| C | leak | P-qg and P-ok with in-sample boosting `e`, first 10 | printed, with a declared prediction |
| C | cate | P-mis, P-qg and P-ok2 with `effect="cate"`, first 10 | printed, under Q1's switch rule |
| C | other targets | P-mis and P-qg fitted for the ATT and for `E Y(1)`, first 10 | printed |
| C | (c1) | P-mis with `e` forced to cross-fitted main terms, its 30 | control |
| C | (c2) | P-qg's G3 fits read without `U_n` | control |
| B | B1, B4 | P-mis, its 30 | gates |
| B | B2 | P-ok3, its 30 (rev A3-5; P-ok2 failed entry on L2) | gate, with P-ok4 |
| B | B2 | P-ok4, its 30 (rev A3-6; the flexible-outcome witness) | gate, with P-ok3 |
| B | B3 | P-qg, its 60 | gate |
| B | stress | P-mis and P-qg with the library minus pairwise, first 10 | printed |
| B | (c1) | P-mis with `e` forced to main terms, its 30 | control |
| B | (c2) | P-qg's B3 fits read without `U_n` | printed (below) |
| L2, `n = 1000` | B5 | P-qg, its 30 | gate |
| L2, `n = 1000` | detection | P-mis, its 30 | printed |

Stage 0's arms are the entry simulations and `s0-C-P-ok2` and `s0-B-P-ok2`, 10 samples each.
Stage 0b's are P-ok3's and P-ok4's entries and `s0b-B-P-ok3` and `s0b-B-P-ok4`, 10 samples each.

The report recommended `O = 10` for the `n = 1000` readings arm. This plan uses 30 each, because
P-qg's 30 carry B5 and P-mis's 30 give the docs a detection share with a usable interval. Together
they cost about 0.5 CPU-h.

**Events.** A *confident fail* is a reading whose 95% interval, as shipped (2.4), lies wholly outside
its band. It is *right-signed* for P-mis when it is the bias above its band or coverage below its band.
The gates count bias and coverage. The SE ratio's confident fails are counted separately for S6.
The blind note (2.4) does not change what is counted.

**Gates.** Clopper-Pearson two-sided 95% bounds.

| gate | cell | rule | bound |
| --- | --- | --- | --- |
| G1 | C | P-mis has at least 21 of 30 right-signed confident fails | lower 0.506 |
| G2 | C | P-ok2 has at most 2 of 30 confident fails | upper 0.221 |
| G3 | C | P-qg has at most 4 of 60 | upper 0.162 |
| G4 | C | P-mis's mean bias reading has a 95% t-interval lower end of at least one third of 1.62, that is, 0.54 SD | |
| B1 | B | P-mis has at least 21 of 30 right-signed confident fails | lower 0.506 |
| B2 | B | each witness that ran (P-ok3, P-ok4) has at most 2 of 30; B2 holds only if each does (rev A3-6) | upper 0.221 each |
| B3 | B | P-qg has at most 4 of 60 | upper 0.162 |
| B4 | B | P-mis's mean bias reading has a t-interval lower end of at least one third of 1.19, that is, 0.40 SD (phase 0) | |
| B5 | L2, `n = 1000` | P-qg has at most 2 of 30 | upper 0.221 |

**S6, the SE ratio** (outside both families). The SE ratio carries a verdict, for every outcome
type, only if all three hold:

- P-ins's SE-ratio reading lies wholly below its band in at least 7 of 10 samples (cell C);
- each counted witness's SE-ratio confident fails stay within its gate's cap: P-ok2 within G2's;
  P-ok3 and P-ok4 within B2's;
- P-qg's counted SE-ratio confident fails stay within the G3 and B3 caps.

**Which counts enter S6 (rev A3-6, review 3 M2).** A witness's count enters S6 only if that
witness's entry SE-ratio interval lies inside (0.85, 1.15). Otherwise its count is printed, not
gated, and S6's summary lists the witnesses it rests on (`design.S6_COUNTS` maps each count to
its entry).

- A short-SE witness's confident SE-ratio fail could be a correct detection, not a false alarm, so
  it cannot count against S6.
- From the recorded entries, P-ok2 on L1 (0.941 to 1.002), P-qg on L1 (0.907 to 0.967) and P-qg on
  L2 (0.907 to 0.964) enter S6.
- P-ok3 (screen 0.845 to 0.945) and P-ok4 (screen 0.923 to 1.037) are decided by their stage 0b
  entries. P-ok3's `R = 2000` interval will probably be about 0.86 to 0.92, inside the band.
- Every binary witness but P-ok4 reads near 0.9. So S6's binary false-alarm evidence is about SE
  ratios near 0.9, and P-ok4 is its only witness near 1.

Otherwise the SE ratio ships as a reading, and its summary routes the SE question to X129 tool 2
(the full-refit bootstrap; Advani et al. sec. 5.1). P-ins is printed with and without `U_n`.

S3 (separation) stays dropped: a detection lower bound of at least 0.506 always exceeds a
false-alarm upper bound of at most 0.221.

**Pass probabilities.** Each gate's probability is binomial at the stated rate. The blind note
withholds nothing, so detection is not discounted by a verdict share, as A3-2's G1 was. G4 shares
G1's fits, and B4 shares B1's. Both are near certain, so treating them as independent does not move
the product. The research engine's P-ok and P-ok2 use the true outcome surface as their outcome
model, so the engine says nothing about the real P-ok2 (review 2, M1). Its P-qg figures score bias
fails only. Neither enters the predictive column.

| gate | evidence in hand | P(pass), assumed rates | P(pass), pessimistic | predictive before stage 0 (Jeffreys) | predictive after a clean stage 0 (0 of 10) |
| --- | --- | --- | --- | --- | --- |
| G1 | 11 of 12 detected with `U_n` (review 1) | 1.00 (detection 0.90) | 0.99 (0.85) | 0.95 | 0.95 |
| G2 | P-ok2 0 of 3 on L1, `R = 100` | 0.94 (false alarms 0.03) | 0.81 (0.05) | 0.56 | 0.85 |
| G3 | P-qg 0 of 18 on L1 | 0.97 (0.03) | 0.82 (0.05) | 0.89 | 0.89 |
| G4 | mean 1.37, SD 0.46: t-lower near 1.20 at `O = 30` | about 1 | about 1 | about 1 | about 1 |
| B1 | 20 of 20 refits (CP lower 0.83) | 1.00 (0.97) | 1.00 (0.90) | 1.00 | 1.00 |
| B2 | P-ok2 0 of 3 refits, `R = 100` | 0.94 (0.03) | 0.81 (0.05) | 0.56 | 0.85 |
| B3 | P-qg 0 of 20 refits | 0.97 (0.03) | 0.82 (0.05) | 0.91 | 0.91 |
| B4 | mean 1.00, SD 0.17 over 20: t-lower near 0.94 | about 1 | about 1 | about 1 | about 1 |
| B5 | P-qg 0 of 18 on L2 at `n = 1000` (review 1 and section 7.2) | 0.94 (0.03) | 0.81 (0.05) | 0.90 | 0.90 |
| **cell C (G1 to G4)** | | **0.91** | **0.66** | **0.47** | **0.72** |
| **binary (B1 to B5)** | | **0.85** | **0.54** | **0.46** | **0.70** |
| **both types** | | **0.78** | **0.36** | **0.22** | **0.50** |

**Cell B after stage 0 (rev A3-5 and A3-6).** The table's B2 row was written for one witness,
P-ok2. B2 now needs both P-ok3 and P-ok4, and neither has a reassignment sample yet.

- **Assumed and pessimistic rates:** the same rates apply to each witness. B2 is 0.88 assumed and
  0.66 pessimistic, so the binary type is 0.81 and 0.44 (0.85 and 0.54 before), and both types
  together 0.73 and 0.29.
- **Predictive figures:** recomputed from the witnesses' own evidence. Each witness is taken as
  independent, so the product is the lower figure. The two share the plasmode, a positive
  association, and that raises P(both pass) toward the single-witness figure.

| stage 0b evidence | B2 predictive (Jeffreys) | binary type (B1 to B5) |
| --- | --- | --- |
| both witnesses 0 of 10 | 0.65 (product; up to 0.81) | **0.53** (up to 0.66) |
| one witness 1 of 10, the other 0 of 10 | 0.32 | 0.26 |
| one witness stopped, the other 0 of 10 (narrowed claim) | 0.81 | 0.66 |
| indicative only: each pooled with P-ok2's 0 of 10 in cell B, both 0 of 20 | 0.83 | 0.68 |
| indicative only: pooled, one at 1 of 20, the other 0 of 20 | 0.60 | 0.49 |

- **The declared figure** for the binary type after a clean stage 0b is 0.53.
- **The pooled rows** treat P-ok2's samples as evidence about a different pipeline. P-ok3 shares
  only its propensity, and P-ok4 only its outcome learner. They are readings, not the declared
  figures (review 3, m2).
- **Cell C** is unchanged: after stage 0's 0 of 10 its predictive figure is 0.72. Both types
  together come to about 0.38.

Each type ships independently, so the per-type rows are the ones that decide what users get. After
stage 0 with exactly 1 confident fail in 10, which the stop rule lets through, P-ok2's predictive
gate probability falls to 0.50, and the per-type figures to 0.42 (C) and 0.41 (B). A stop at 1 of
10 would stop a sound P-ok2 too often: at a rate of 0.03, P(at least 1 of 10) is 0.26. So the
declared rule stays at 2.

Raising the caps to 3 of 30 and 5 of 60 would lift "both types" to 0.95 (assumed) and 0.70
(pessimistic), at upper bounds of 0.265 and 0.184. Review 2 agreed with keeping the stricter caps,
and so does this plan: false alarms are the main harm of a tool whose only verdict is a fail. S6
passes with probability 0.88 at a P-ins detection rate of 0.8, and 0.99 at 0.9.

**Controls.** Each control is declared with what it must show, and each can fail to show it.

- **(c1) the double-robustness trap**, in cells C and B. P-mis's propensity is forced to the
  cross-fitted main-terms logistic, P-mis's own class. It must fail G1 and G4 (cell C), and B1 and
  B4 (cell B). Predicted: on L1 the stress arm's main-terms readings were -0.02 to 0.07 SD (section
  7.2), and on L2 the engine stress arm read 0.00 (section 7.3). At a detection rate of 0.1, G1
  passes with probability below 1e-14. The control fails to fail only if the reading sees P-mis's
  outcome error through a propensity it already fits, which would contradict 2.3.
- **(c2) `U_n` removed**, in cell C. P-qg's G3 fits, read with the plain intervals (bias without
  `U_n`, coverage without jitter), must exceed 4 of 60. Predicted: the plain rate on L1 was 3 of 18 (0.17), at which P(more than 4 of 60) is 0.98.
  It fails to fail only if the frozen term is small, which would mean `U_n` is not needed. It needs
  no new fits.
  - In cell B the same reading is printed, not gated. The plain rate there was 2 of 20 refits
    (the engine's bias-only rate was 0.12), at which P(more than 4 of 60) is only 0.73 to 0.86. A control that fails to fail
    with probability up to 0.27 would void the pilot by chance.
- **Leak arm, a declared prediction** (cell C). P-qg and P-ok run with an in-sample boosted `e`, 10
  samples each. Prediction under the imputed construction (2.5): the mean bias reading's 95%
  t-interval covers 0 for both, and with `U_n` at most 1 of 10 is confidently outside for each. A
  systematic sign would mean 2.5's analysis is incomplete, and it is reported before any study. T3
  carries the exact witness.
- A3-1's (m1) is a unit wiring test (T8), and (m3) is T4's exact equality.

**Decision rule.**

- **Cell C's gates hold:** continuous bias and coverage verdicts (confident fails) proceed to the
  implementation review and the study declaration (section 8).
- **B1 to B5 hold:** the same holds for binary outcomes.
- **S6** decides the SE ratio's verdict for both types.
- **G1 or G4 fails** (or B1 or B4): no verdict for that outcome type. Its readings print as
  readings, and the measured rates go to Eric.
- **A false-alarm gate fails** (G2, G3, B2, B3 or B5): the failing readings are diagnosed first.
  Likely causes are the imputation residue (the `cate` arm on L1, and the reference-effect
  correlation on L2, show whether it is), `U_n`'s plug-in error, or P-ok2's own real-law SE. Any
  fix re-pilots under a fresh declaration.
- **(c1) in either gated cell, or (c2) in cell C, fails to show its effect:** the pilot is void, and
  the design goes back to review.
- No law, pipeline, band, gate or library changes after the data are seen, except under a fresh
  declaration that says what changed and why (`guide/studies.md`, "Never game").

**What is printed.**

- Every sample's three readings with places, as shipped and plain, and coverage also with the
  `sqrt(U_n)` jitter (review 2, m1 and m3); the blind note where it applies; `U_n/s^2`, `Delta_n/s^2`
  and the coverage jitter's variance; the descriptive lines; and the selection table with paired
  SEs.
- P-ok's and the witnesses' mean readings against their direct-simulation values (fidelity), with no rule.
- Each witness's Super Learner weights: per entry draw, and per sample for the user's fit and the
  refits' mean (rev A3-6, review 3 m5).
- **Binary detection by size:** P-mis's confident-fail share and mean bias fraction at `n = 1000`
  and `4000`, with CP and t intervals. The docs quote these as the size at which binary readings
  start to separate.
- **The reference-effect correlation (L2):** the per-sample correlation between the cross-fitted
  reference effect (`P1_hat - P0_hat`) and the bias reading, for P-mis and P-qg, at both sizes. The
  binary research found -0.55 and -0.47 at `n = 1000`: the binary imputation's residue moves with
  the reference's own error.
- **P-qg's drift with `n` (L2):** P-qg's mean bias reading at `n = 1000` and `4000`, with the
  difference and its interval. The engine put it at -0.06, -0.05 and -0.10 SD at `n = 1000`, 2000
  and 4000, and the refits at -0.09 at `4000`. A fixed residue in estimate units grows like
  `sqrt(n)` in SD units, so this is the term to watch for false alarms at larger binary `n`.
- The `cate`, stress, leak and other-target arms, and (c2) in cell B.
- The between-sample SD of each reading.

**CPU estimate.** Threads are pinned to 1 for `nproc --all` parallel workers. Measured timings per
fit:

| pipeline | `n = 1000` | `n = 4000` |
| --- | --- | --- |
| P-ok | 0.85 s (L1) | not run |
| P-ok2 | 1.9 s (L1) | 2.5 s (L2, binary research) |
| P-mis, P-qg | 0.035 to 0.1 s | 0.06 to 0.07 s (binary research) |
| P-ins | about 1 s, assumed | not run |

Per sample, the user's fit, the selection and the reference AIPW took about 3.5 s at `n = 1000`
and 7 to 10 s at `n = 4000` in the smoke (section 6.1).

| stage | piece | fits | CPU-h |
| --- | --- | --- | --- |
| 0 | entry: P-ok2 on L1 (`n = 1000`) and L2 (`n = 4000`), `R = 2000` each | 4,000 | 2.45 |
| 0 | entry: P-qg in three cells, `R = 2000` each | 6,000 | 0.12 |
| 0 | P-ok2 reassignment, 10 samples in cell C, `R = 400` | 4,000 | 2.2 |
| 0 | P-ok2 reassignment, 10 samples in cell B, `R = 400` | 4,000 | 2.9 |
| **0** | **total** | | **about 7.7** |
| pilot | C: P-mis, O = 30 (G1, G4) | 12,000 | 0.17 |
| pilot | C: P-qg, O = 60 (G3, c2) | 24,000 | 0.53 |
| pilot | C: P-ok2, O = 30 (G2) | 12,000 | 6.3 |
| pilot | C: P-ins, O = 10 (S6) | 4,000 | 1.1 |
| pilot | C: P-ok, O = 10 (printed) | 4,000 | 0.95 |
| pilot | C: stress arm, P-mis and P-qg, O = 10 | 8,000 | 0.06 |
| pilot | C: (c1), P-mis, O = 30 | 12,000 | 0.17 |
| pilot | C: leak arm, P-qg and P-ok, O = 10 | 8,000 | 1.05 |
| pilot | C: `cate` arm, P-mis, P-qg and P-ok2, O = 10 | 12,000 | 2.25 |
| pilot | C: ATT and `E Y(1)` fits, P-mis and P-qg, O = 10 | 16,000 | 0.2 |
| pilot | B: P-mis, O = 30 (B1, B4) | 12,000 | 0.23 |
| pilot | B: P-qg, O = 60 (B3) | 24,000 | 0.47 |
| pilot | B: P-ok2, O = 30 (B2; replaced by P-ok3 in rev A3-5, costed below) | 12,000 | 8.3 |
| pilot | B: (c1), P-mis, O = 30 | 12,000 | 0.23 |
| pilot | B: stress arm, P-mis and P-qg, O = 10 | 8,000 | 0.16 |
| pilot | L2, `n = 1000`: P-qg (B5) and P-mis, O = 30 each | 24,000 | 0.47 |
| pilot | per-sample selection, reference and user fit, about 510 samples | | 0.8 |
| **pilot** | **total** | | **about 23.5** |
| | **stages 0 and pilot** | | **about 31** |

**Cell B's restart (rev A3-5 and A3-6).** These figures use the runner's measured times. Stage 0's
`s0-B-P-ok2` samples took 2.04 s per refit, including each sample's selection, reference and user
fit. In interleaved serial timings on 3 L2 draws at `n = 4000`, the medians were:

| pipeline | median per fit | refit time used |
| --- | --- | --- |
| P-ok2 | 2.63 s | 2.04 s (measured) |
| P-ok3 | 2.64 s | 2.05 s |
| P-ok4 | 2.79 s | 2.16 s |

| stage | piece | fits | CPU-h |
| --- | --- | --- | --- |
| 0b | entry: P-ok3, `R = 2000` | 2,000 | 1.15 |
| 0b | entry: P-ok4, `R = 2000` | 2,000 | 1.2 |
| 0b | P-ok3 reassignment, 10 samples, `R = 400` | 4,000 | 2.3 |
| 0b | P-ok4 reassignment, 10 samples, `R = 400` | 4,000 | 2.45 |
| **0b** | **total** | | **about 7.1** |
| pilot, cell B | B2: P-ok3, O = 30 | 12,000 | 6.8 |
| pilot, cell B | B2: P-ok4, O = 30 | 12,000 | 7.3 |
| pilot, cell B | B1, B3, B4, B5, (c1), stress and detection arms, as in the table above | 80,000 | 1.6 |
| pilot, cell B | each other sample's selection, reference and user fit (200 samples) | | 0.6 |
| **pilot, cell B** | **total** | | **about 16.3** |
| | **restart** | | **about 23.5** |

On 4 cores, stage 0b takes about 1.8 hours of wall time and cell B's arms about 4.1 hours. The
longest task is a P-ok4 sample, about 15 minutes. If a witness stops, its pilot arm does not run,
which saves about 7 CPU-h. The restart pushes to its own results branch, so it can run while
cell C's pilot finishes.

On 4 cores, stage 0 takes about 2 hours of wall time and the pilot about 6. The longest single
task, a cell-B P-ok2 sample, takes about 17 minutes. Stage 0 adds about 5.1 CPU-h to A3-3's budget,
which already held the entry simulations. If a type stops after stage 0, its pilot arms do not
run: about 13 CPU-h for continuous and 10 for binary.

### 6.1 The pilot code, the smoke and the runner

The pilot is implemented under `rows/X130/a3-pilot/`. It runs against cleverly-tmle `d816db67`
with no library change: it builds the reassignment law itself and fits through cleverly's public
estimation API and the study laws module.

- `design.py`: every declared quantity, including streams, seed blocks, arms, draw counts, bands,
  gates and the stop rule.
- `core.py`: the construction (2.1), the readings (2.3 and 2.4), and one task per sample.
- `run.py`: the stages (`stage0`, `decide`, `pilot`, `summarize`, `status`, `smoke`).
  - Each sample's seed is `stream base + block offset + index`. Draws, flips, fit seeds and the
    coverage jitter come from seed sequences keyed on (stream, sample seed, arm).
  - A sample's record is one JSONL line per arm file, written with `fsync` when the sample
    completes.
  - A rerun skips completed samples, and drops a line cut by a crash.
  - Threads are pinned to 1, with one worker per core.
- `summarize.py`: the stage 0 decision and the pilot's gates, controls and printed rows.
- `rows/X130/runner-brief-A3-pilot.md`: the mechanical runner brief.

**Rev A3-5 additions, for cell B's restart:**

- `design.py`:
  - pipeline `P-ok3` (in `core.py`), stream `a3-stage0b`, and blocks `e0b-B-ok3`, `s0b-B-ok3` and
    `B-ok3`;
  - `ENTRY0B` and `STAGE0B`;
  - `STAGE0_ENTRIES_KEPT`, stage 0's P-qg entries on L2 that stage 0b keeps;
  - the B2 arm `B-P-ok3`, replacing `B-P-ok2`, which never ran.
- `run.py`:
  - `stage0b` runs stage 0b.
  - `decide0b` applies its stop rule. It reads the kept P-qg entries from
    `results/stage0/decision.json`, and writes `results/stage0b/decision.json` and
    `summary_stage0b.txt`.
  - A type's latest decision is stage 0's, and stage 0b's replaces it for cell B.
  - `pilot --cells B` runs only cell B's arms.
  - `summarize --cells B` writes `gates-B.json` and `summary-B.txt`. Its S6 line waits for cell C's
    P-ins arm, which only a summary of both cells has.
- `push_results.sh` takes `RESULTS_BRANCH`, so the restart pushes to
  `claude/project-thread-vt4nh2-a3-run-b`.
- Cell C's code paths are unchanged. `decide`, rerun on stage 0's records, reproduces the recorded
  `summary_stage0.txt` byte for byte. P-ok2, P-qg, the selection, the reference and the readings
  are untouched.
- `rows/X130/runner-brief-A3-cellB-restart.md` is the restart's mechanical brief.

**Rev A3-6 additions (review 3):**

- `design.py`:
  - pipeline `P-ok4` (in `core.py`);
  - blocks `e0b-B-ok4` and `s0b-B-ok4` in `a3-stage0b`, and `B-ok4` in `a3-pilot`;
  - `ENTRY0B` and `STAGE0B` with both witnesses, and the pilot arm `B-P-ok4`;
  - `WITNESSES`, `WITNESS_ARMS`, and `S6_COUNTS`, S6's entry rule.
- `core.py` records each Super Learner pipeline's ensemble weights, averaged over the
  cross-fitting folds (P-ok, P-ok2, P-ok3 and P-ok4):
  - `sl_weights_user` for the user's fit, and `sl_weights_refits` for the refits' mean, in sample
    records;
  - `sl_weights` per draw, in entry records.
  - The fits keep their fold learners for this (`keep_learners=True`). That leaves every estimate
    and SE unchanged: equal to the bit on a check fit.
  - Cell C's records were written by the A3-4 code and carry no weights.
- `summarize.py`:
  - stage 0b's stop rule for each witness;
  - B2 over the witnesses that ran, with each witness's mean weights and a claim line;
  - S6's entry rule, with `counted` and `printed_only`.
- `run.py`:
  - `pilot` skips a stopped witness's B2 arm;
  - `summarize` reads every entry from both decision files;
  - `combine --c-results C --b-results B --out DIR` builds one folder (stage 0 and cell C's arms
    from `C`; stage 0b and cell B's arms from `B`) and summarizes both cells, so S6 is computed by
    code (review 3, m4). It refuses folders whose stage 0 decisions differ, a source holding the
    other cell's arms, and an `--out` that is a source.
- **The declared combining step.** It is run by the thread after both pilots end, not by a
  runner. With the two results branches checked out as separate worktrees `C` and `B`, it runs
  `run.py combine --c-results C/rows/X130/a3-pilot/results --b-results
  B/rows/X130/a3-pilot/results --out rows/X130/a3-pilot/results-combined`. Then `git add -f` the
  output on the plans branch. `results-combined/SOURCES.txt` names both sources.

Choices the code makes that the sections above leave open:

- **The clip** is the user's fit's recorded `g_bounds`. A fit of the arm's pipeline on the real
  sample gives it: 0.0229 at `n = 1000`, and the TMLE default at `n = 4000`.
- **`effect="cate"`** (L1 only) uses `tau_i = q_{1i} - q_{0i}` from the reference's cross-fitted
  per-arm fits, shifted so its mean is the AIPW `tau_hat`.
- **The printed ATT arm** uses `U_n^ATT` without the `A~`-ratio term of 2.3, item 5. It carries no
  gate.
- **A failed refit** is recorded with its error and never refilled. The readings use the
  successful refits.
- **A sample whose binary reference is refused** (2.1, item 3) is recorded as `refused`. It counts
  as a non-detection for P-mis and as no false alarm, and the summary lists it.

**Smoke.** `run.py smoke` ran both stages, with every arm, on 4 workers. It used one sample per arm,
`R = 5`, and 6 entry draws, on its own stream `a3-smoke`. It finished with exit 0: 37 tasks, every
record `status: ok`, no failed refits. It took about 1.5 minutes of wall time and about 4
CPU-minutes. At that scale the readings and the decision mean nothing: every entry "fails" on 6
draws. The smoke checks the code paths only: stop-rule evaluation, resume (a rerun skipped all 12
stage-0 tasks), the blind note (set for P-ok and the stress arms, not for P-ok2), the fallback
paths, and the gate tables.

**Smoke (rev A3-5).** `run.py smoke` now runs stage 0b too. It finished with exit 0: 40 tasks
(12 for stage 0, 3 for stage 0b, 25 for the pilot), every record `status: ok`, and no failed refits.
It took 225 s of wall time and about 4.7 CPU-minutes, on a machine another job was sharing.
P-ok3's stage 0b sample carried no blind note. A restart-path check ran in a scratch folder:

- `decide0b`, on stage 0's real records plus smoke-scale stage 0b records, kept the two P-qg
  entries as recorded.
- With stage 0b's decision set to GO by hand, `pilot --cells B` ran only the 8 cell B arms.
- `summarize --cells B` wrote `gates-B.json`, with S6 waiting for cell C.

**Smoke (rev A3-6).** `run.py smoke` now runs both witnesses in stage 0b, and ends by splitting its
folder into a cell C folder and a cell B folder and running `combine`. It finished with exit 0:

- 44 tasks (12 for stage 0, 6 for stage 0b, 26 for the pilot), every record `status: ok`, and no
  failed refits;
- 192 s of wall time and about 6.2 CPU-minutes;
- every Super Learner record carries its weights. P-ok3's basis member took 0.86 to 0.96 of the
  weight. P-ok4, P-ok2 and P-ok put 0.81 to 0.93 on the quadratic logistic.

A restart-path check ran in a scratch folder, on stage 0's real records and smoke-scale stage 0b
records:

- `decide0b` applied each witness's rule.
- With the decision set by hand to cell B GO, P-ok3 GO and P-ok4 STOP:
  - `pilot --cells B` ran 8 arms without `B-P-ok4`;
  - the summary's B2 rested on P-ok3, with the claim narrowed.
- With P-ok3's entry SE-ratio interval set inside the band and P-ok4's set across 0.85, S6 counted
  P-ok3 and listed P-ok4's count as printed.
- `combine` of a cell C folder (stage 0's real decision, C GO) and that cell B folder summarized
  both cells. Its S6 rested on the C and B counts whose entries lie inside the band.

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
- "Yours" is main terms here. A3-2 withheld these samples' verdicts, and under A3-3 they carry the
  blind note instead (2.4). No reading was confidently outside either way.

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
- Main terms was within one paired SE of it once (z from 1.0 to 4.4), so P-mis's and P-qg's
  readings carry the blind note in about 1 sample in 20. A3-2 withheld their verdicts there.
- The z-ranges for the other members were 1.4 to 4.9 for the spline, 2.9 to 6.6 for HGB, and 1.8
  to 4.9 for the shallow booster.

### 7.3 Binary-detection research (rev A3-3)

Eric asked for this on 2026-12-02. The report is `rows/X130/a3-binary/report.md`, and its
engine, refits and logs are in the same folder. It took about 65 CPU-minutes, and this plan ran
nothing new for A3-3. "Engine" rates are population-limit predictions (`engine.py`); "refits" are
real refits. For P-mis and P-qg the two agree: per-sample correlation 0.92 and equal means at
`n = 4000`, and within about 0.07 SD at `n = 1000`. Review 2 (M1) found two limits. The engine's
"P-ok" and "P-ok2" use the generated law's true outcome surface as their outcome model, so they are
oracle-outcome stand-ins, not the declared pipelines: on the three `n = 4000` seeds the engine's
P-ok2 had `U/s^2` 0.075, against the refits' 0.044, and a per-sample correlation of 0.08. The
engine also scores bias fails only, so its false-alarm rates miss coverage fails. This plan uses
no engine P-ok2 figure, and labels its P-qg figures bias-only.

**What limits L2 at `n = 1000`.**

- P-mis's true bias there is 0.65 SD as a population limit (0.68 by direct simulation).
- Every one-sample reading carries a frozen error of SD 0.19 (exact) to 0.24 (`U_n`), so a
  confident fail needs a reading of about 0.57 to 0.67 SD.
- An oracle construction (true propensity, true potential-outcome surfaces, exact frozen variance)
  detects 0.49 of samples. A construction keeping all of the bias would reach about 0.66.
- So the law limits detection, not the method.
- The frozen SD does not shrink with `n` in SD units, while the signal grows like `sqrt(n)`. The
  per-sample resolution is therefore about 1 estimate-SD, for any outcome type. On L1, P-mis reads
  1.37 against a frozen SD of 0.25. On L2 it reads 0.45 against 0.24.

**Where L2's signal goes** (P-mis mean reading, 60 engine samples at `n = 1000`):

- The selected propensity costs nothing when its class is in the library: 0.45, against 0.46 for
  the oracle propensity.
- The thin and flip imputation keeps 69% of the true bias at `n = 1000`, and 81% at `n = 4000`.
- The binary residue correlates with the cross-fitted reference effect: -0.55 for P-mis and -0.47
  for P-qg.

**Detection by size** (shipped construction; `U_n` intervals):

| `n` | engine P-mis detection | refits |
| --- | --- | --- |
| 1000 | 0.17 | review 1: 2 of 12 |
| 2000 | 0.63 | |
| 4000 | 0.97 | see below |

The refits at `n = 4000` (`rf_*_4000.jsonl`, seeds 3001 to 3020) are not the shipped readings in
two respects (review 2, m3). They used `R = 200` (P-ok2 `R = 100`), not 400, and their coverage is
the plain count, without a jitter:

| pipeline | mean bias reading (SD) | `U_n` half-width | confident with `U_n` | confident without | mean SE ratio |
| --- | --- | --- | --- | --- | --- |
| P-mis | 1.00 (SD 0.17) | 0.40 to 0.48 | 20 of 20 (CP lower 0.83) | 20 of 20 | 1.005 |
| P-qg | -0.09 (SD 0.17) | 0.39 to 0.47 | 0 of 20 | 2 of 20 | 0.974 |
| P-ok2 (3 samples, `R = 100`) | 0.06 | 0.43 to 0.47 | 0 of 3 | 0 of 3 | 0.900 |

For P-mis, plain coverage was confidently below its band in 15 of 20 samples. No coverage
false-alarm count with the shipped jitter exists yet for P-qg or P-ok2 at `n = 4000`. Stage 0 and
the pilot print it. P-qg's engine mean drifts
from -0.06 (`n = 1000`) to -0.05 (`2000`) and -0.10 (`4000`), and is printed (section 6).

**`U_n` against the frozen variance.** `U_n` overstates the frozen SD by about 22% (0.243 against
0.181 on L2 at `n = 1000`). It treats each row's whole outcome deviation as sample error, but the
pipeline's refit absorbs part of it. The 0.181 comes from `frozen_mc.py`, which redraws outcomes
from the *true* law and holds `e` and the reference fixed. So it is exact only under that oracle
law with the construction fixed, and the detection lift it implies on L2 at `n = 1000`, from 0.17
to 0.28, is an upper bound (review 2, m2). An attribute-residualized `U_n`, after Abadie et al.'s Lemma 3, did not shrink it.

**Options the research rejected** (section 3 has the rows):

- **Remove the frozen term.** With continuous `W`, `sum c_i Y_i` is the only estimator unbiased
  for every outcome surface, and its variance is the frozen term. Cross-fitting the construction,
  half-sample copies and a jackknife do not remove it.
- **A paired contrast with a reference pipeline.** It cancels no frozen error (contrast SD 0.16 to
  0.19). It ranks one outcome learner against another, which runs against principle 3. It shifts
  the valid P-qg by -0.18 SD through the reference's own error, and that shift grows with `n`.
- **Log-RR, log-OR, arm levels, the plug-in line, a sign test, or a one-sided test.**
  - The log scales read 0.44 and 0.45, against 0.45 for the ATE.
  - The arm levels have `sqrt(U_n)` of 0.5 to 0.6.
  - The plug-in's SD is 0.36 to 0.51.
  - A sign test has nothing to work with, because one sample shares one frozen term.
  - A one-sided test detects only 0.17 to 0.23.
- **Other binary imputations.**
  - Fitted latent couplings detect 0.05, against 0.17.
  - A true-surface coupling reaches 0.25, but it needs the true surfaces, which are unavailable.
  - The kept-`Y` null reads high through a propensity-shaped surface (P-qg +0.10).
- **A stronger binary law.** P-mis's real-law bias saturates in the slope `c1`: 0.65 to 1.22 SD at
  `n = 1000` over `c1 = 0.5` to 2.0. L2 at `n = 4000` gives the same 1.22 SD with the declared law
  unchanged.

**Propensity dependence (review 1, M2).** No option weakens it. By (I2) the reading is `Rem2_n`, a
product with `(e - g)`. In the engine's stress arm, where main terms is selected, the TMLE reading
is 0.00, and the plug-in line reads -0.19 against a real-law +0.47.

### 7.4 Why P-ok2 failed entry on L2 at `n = 4000` (rev A3-5)

The scripts and records are in `rows/X130/a3-sketch/rev5/`:

- `oracle.py`: oracle learners and the remainder diagnostics;
- `probe_b.py`: the swap probe, with variant sets `diagnosis`, `candidates` and `outcome`;
- `screen_g.py`: the propensity screen;
- `entry_cand.py`: the candidates' entry screens;
- the `analyze_*.py` readers and the `*.jsonl` records.

They took about 4.5 CPU-h on a 4-core machine that another job was sharing.

**The swap probe.** The probe refitted the first 203 of stage 0's 2000 entry draws, with the same
seeds and fit seeds. Its P-ok2 fits reproduce the recorded estimates exactly. Each draw was then
refitted with one nuisance swapped.

Each fit records its second-order remainder against the true law, from the cross-fitted initial
fits and the clipped `g_hat`:

`r2 = mean((g_hat - g)((Q1_hat - Q1)/g_hat + (Q0_hat - Q0)/(1 - g_hat)))`

SD units are P-ok2's entry SD, 0.0223. A paired difference with P-ok2 on the same draw is precise
even where a variant's own bias is not.

| variant | outcome | propensity | RMSE of `g_hat` | RMSE of `Q1_hat`, `Q0_hat` | mean `r2` (SD) | minus P-ok2, paired (SD) | implied bias (SD) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P-ok2 | P-ok's Super Learner | depth-2 booster, 100 rounds | 0.116 | 0.060, 0.059 | +0.126 ± 0.026 | 0 | +0.157 (stage 0) |
| selected class | same | pairwise logistic | 0.034 | same | +0.005 ± 0.013 | -0.136 ± 0.078 | +0.02 |
| true `g` | same | the law's `g` | 0 | same | +0.004 ± 0.001 | -0.135 ± 0.073 | +0.02 |
| true `Q` | the law's `Q` | booster | 0.116 | 0 | 0 | -0.150 ± 0.032 | +0.01 |
| L1 basis | P-qg's outcome | booster | 0.116 | 0.029, 0.021 | -0.006 ± 0.019 | -0.159 ± 0.023 | -0.00 |

The ± figures are 95% half-widths. "Implied bias" is stage 0's +0.157 plus the paired difference.

**Diagnosis: a rate product.** An underfit propensity meets a misspecified outcome.

- **The remainder accounts for the bias.** P-ok2's mean remainder is +0.126 SD. Replacing either
  nuisance with a good one moves the estimate down by 0.135 to 0.159 SD and leaves a remainder of
  about 0.
- **The booster is badly underfit.** At rate 0.1, 100 depth-2 rounds cannot reach L2's extreme
  propensities (L1 shares them):
  - where `g < 0.05` (mean 0.028) it predicts 0.075;
  - where `g > 0.95` (mean 0.973) it predicts 0.927;
  - its RMSE, 0.116, is 3.4 times the selected class's 0.034, and no better than main terms (0.115).
- **The outcome Super Learner on binary data is not the cause by itself.** With the selected class
  or the true propensity it reads about +0.02 SD. Its RMSE, 0.06, is twice the correct basis's. The
  error comes from L2's step at `W4 > 0.3`, which the quadratic logistic member cannot fit, and
  from the trees' noise.
- **Why it shows at `n = 4000`.** The product is second order, but it does not shrink fast enough:
  in SD units a fixed product grows like `sqrt(n)`. That is why P-ok2 entered on L1 at
  `n = 1000` (+0.116) and failed on L2 at `n = 4000` (+0.157).
- **The short SE is a separate, smaller effect.** P-ok2 read 0.887 at entry. Over 203 draws the
  booster variants read 0.89 to 0.92 and the good-propensity variants 0.91 to 0.97. The probe's
  intervals are about ±0.09, so it does not locate the cause. Entry does not gate the SE ratio, and
  P-ok2's coverage interval, [0.890, 0.916], was inside its band. The entry failure is the bias
  interval's upper end, 0.201.

**The propensity screen** used 20 fresh L2 samples at `n = 4000` (seeds from 9,600,000). The
selection library's pairwise member had RMSE 0.032 and was selected in all 20.

| propensity | RMSE | mean where `g < 0.05` (true 0.028) | where `g > 0.95` (true 0.973) | ties with the selected member | z against it, minimum |
| --- | --- | --- | --- | --- | --- |
| booster, 100 rounds (P-ok2) | 0.117 | 0.075 | 0.927 | 0 of 20 | 6.8 |
| booster, 500 rounds | 0.090 | 0.033 | 0.965 | 0 of 20 | 3.9 |
| booster, early stopping (up to 1000 rounds) | 0.100 | 0.057 | 0.944 | 0 of 20 | 5.0 |
| depth-3 booster, 300 rounds | 0.101 | 0.033 | 0.965 | 0 of 20 | 5.8 |
| additive splines | 0.117 | 0.061 | 0.943 | 0 of 20 | 6.3 |
| MLP, 32 units | 0.072 | 0.061 | 0.938 | 0 of 20 | 1.9 |

No flexible propensity outside the selected class comes near the pairwise member's error at
`n = 4000`. Trees cannot fit the logistic-linear tails, and the boosters that reach the tails
overfit them. A paired probe on 100 of stage 0's draws (`probe_b.py`, set `candidates`) showed
this:

- The 500-round and depth-3 boosters read SE ratios of 1.47 and 1.68, and coverage 0.99. They
  would fail the SE ratio confidently and sit at coverage's upper edge.
- The early-stopped booster kept the SE (0.99), but its remainder was still +0.092 ± 0.030 SD.

**On the outcome side**, a flexible learner without the law's class did no better. On one draw, a
spline-and-pairs logistic had RMSE 0.065, and P-ok's library with it added had 0.057. This was not
pursued. An outcome library that holds the law's class removes the systematic error, as the
selection library does for the propensity.

**The entry screens** used `R = 600` on fresh seeds (9,700,000 + `j`, `j < 600`), with every
candidate on the same draws, read by `band_readings` as at entry.

| candidate | draws | bias (SD) | SE ratio | coverage | mean `r2` (SD) | at `R = 600` |
| --- | --- | --- | --- | --- | --- | --- |
| P-ok's Super Learner, early-stopped booster | 600 | +0.063 [-0.017, +0.143] | 0.979 [0.923, 1.037] | 0.927 [0.903, 0.946] | +0.091 | enters |
| **P-ok3**: P-ok's library plus the basis member, P-ok2's booster | 600 | +0.008 [-0.072, +0.088] | 0.894 [0.845, 0.945] | 0.918 [0.893, 0.939] | +0.032 | enters |
| P-qg's outcome, P-ok2's booster (reference) | 60 | -0.100 [-0.353, +0.153] | 0.974 [0.821, 1.156] | 0.950 [0.861, 0.990] | +0.003 | |

On their 60 shared draws, P-ok3 minus the reference was +0.032 ± 0.008 SD (paired). An MLP candidate ran 42
draws before the shared machine forced a cut: bias +0.006 [-0.30, +0.31], mean remainder +0.100 SD.
It was not pursued.

**The choice.** P-ok3 keeps P-ok2's propensity, which is never near a tie, and changes the outcome
library only. It tracks the basis-only reference closely, and its remainder, +0.032 SD, is a
quarter of P-ok2's. Its SE ratio, 0.894, is short like P-ok2's 0.887: the booster propensity
carries that, as the probe above suggests. Entry does not gate the SE ratio. S6 counts B2's SE-ratio
confident fails against the cap, and P-ok2's ten cell B samples had none.

- **The early-stopped-booster pipeline** entered at `R = 600`, and it carries a remainder of about
  0.09 SD. Rev A3-5 called its `R = 2000` entry "marginal". That was wrong (review 3, m3): the expected
  interval is about [+0.02, +0.11], and entry fails with probability about 0.03. Its bias would
  grow at larger `n`, but that concerns the later study, not cell B. A3-5 left it as a reserve.
  A3-6 declares it as P-ok4, the second B2 witness (section 6).
- **The basis-only reference** is valid by double robustness, but it duplicates P-qg's outcome
  learner, so it adds no flexible-outcome case.

Timing: interleaved serial fits on 4 L2 draws at `n = 4000`, two each, took a median of 2.68 s for
P-ok2 and 2.71 s for P-ok3.

## 8. The later study (outline; declared only for the types whose pilot gates pass)

`learner-assessment-reassignment` follows the refuter-calibration pattern, with the design review
of `guide/studies.md`, a smoke, a runner brief and registration. It uses fresh seed streams and a
disjoint block per gated pipeline.

- **Cell R1, continuous verdicts**, on L1 at `n = 1000` and `4000`.
  - At `n = 1000`: P-mis O = 30, P-qg O = 60, P-ok2 O = 80.
  - At `n = 4000`: P-mis O = 30, P-qg O = 60, P-ok2 O = 40 (Q7).
  - Rules: G1 to G4 at the study's `O`. The false-alarm caps are recomputed from the binomial for
    each `O`, so that P(pass) is at least 0.9 at a rate of 0.03.
- **Cell R2, binary verdicts**, on L2 at `n = 4000`.
  - P-mis O = 30, P-qg O = 60, P-ok3 and P-ok4 O = 80 each (rev A3-6). Each witness gets O = 80 because this is the binary cell's
    only gated size.
  - Rules: B1 to B4, with caps recomputed as in R1.
  - Printed at `n = 1000` and `2000`: P-mis and P-qg, O = 30 each. B5's rule applies to P-qg at
    `n = 1000`. These rows give the docs their size sentence.
- **Cell R3, the SE-ratio verdict.** P-ins, O = 30 on L1 at `n = 1000`, plus the witnesses' and P-qg's
  SE-ratio counts from R1 and R2, under S6's rule. It runs only if the pilot kept the SE-ratio
  verdict.
- **Cell R4, controls.** (c1) on every gated cell, and (c2) on R1's cells.
- **Printed:**
  - P-mis's mean-reading fraction (G4 and B4), with its interval, for each cell;
  - fidelity: P-ok's and the witnesses' readings against their direct simulations, with no rule;
  - the reference-effect correlation and P-qg's drift with `n` on L2.
- **Publication policy** `"reporting"`. A red cell follows the red-cell procedure.
- **Budget.** P-ok2 is taken as about 3 s per fit on L1 at `n = 4000` (2.5 s was measured on L2);
  the smoke measures it.

  | cell | piece | CPU-h |
  | --- | --- | --- |
  | R1, `n = 1000` | P-ok2 O = 80 | 17 |
  | R1, `n = 4000` | P-ok2 O = 40 | 13 |
  | R1, both sizes | P-mis, P-qg, (c1) | 2 |
  | R2, `n = 4000` | P-ok3 and P-ok4, O = 80 each | 45 |
  | R2, all sizes | P-mis, P-qg, (c1), printed sizes | 2 |
  | R3 | P-ins | 3.3 |
  | | entry and selection | 3 |
  | | **total** | **about 85** |
- **CI.** The study's tests join the tier lists (`tests/tiers.py`) and `tests/ci-budget.json`. The
  validation grid row is recomputed from committed artifacts.

## 9. Docs claims (after the study; only what it measured)

- **`methods-learners.md`, "Choosing and checking learners"**, adds the reassignment check after
  `learners()`.
  - One paragraph says what it keeps (rows, covariates, outcomes) and what it makes up (the
    treatment, the other arm's outcome).
  - It says the check can show a problem but never says a pipeline is fine. Its only verdict is a
    confident fail, on any outcome type.
  - It gives the scope sentence's limits, in this order:
    1. Outcome error shows only through propensity structure the pipeline misses, so read the
       recovery and outcome-only lines. When your propensity model is the selected one, the bias
       reading cannot see your outcome model, and the absence of a fail means nothing.
    2. **Resolution.** A misspecification smaller than about one estimate-SD is usually not shown
       confidently. That is typical of binary outcomes at moderate `n`.
    3. The reading's sensitivity depends on whether the library can represent your real
       propensity. The measured claim is narrowed to laws whose propensity lies in a library
       class. With a propensity outside every class, the reading shrinks toward zero, and the
       stress arm's numbers are quoted.
    4. Effect heterogeneity is the reference's: constant for continuous outcomes, and
       propensity-shaped for binary ones.
    5. Arm-specific noise is not kept.
  - It states the study's measured rates, each labelled with the law, the size and the library:
    - P-mis's confident-fail share, and the witnesses' and P-qg's false-alarm shares, with their
      intervals, on L1 (`n = 1000` and `4000`) and on L2 (`n = 4000`);
    - P-mis's mean-reading fraction;
    - for binary outcomes, the detection share at `n = 1000`, `2000` and `4000`, as the size at
      which binary readings start to separate on L2;
    - which B2 witnesses the binary claim rests on (P-ok3, the class-holding case; P-ok4, the
      flexible case; or only one, if stage 0b stopped the other).
  - It reports the pilot's finding on learner choice (rev A3-6, red-cell record): a flexible
    pipeline with a shallow fixed-round booster as its propensity (P-ok2) was biased by +0.16 SD on
    L2 at `n = 4000`, through the product of its two nuisance errors. A pipeline can be invalid on
    the real law without being misspecified in the usual sense.
  - It cites Advani et al. (sources.md [12]) on the limits of empirically calibrated simulations,
    with sec. 3.2.1 and 3.2.2 for this design's own limits.
- **`validation-methods.md`** gets a technical section:
  - the construction (2.1), including the binary CATE and why `cate` is refused for binary
    outcomes;
  - the exact truth (2.2);
  - identities (I1) and (I2) for each shipped target, and which are exact or first order (2.3);
  - the frozen term, the per-sample resolution, and `U_n` with the order of its approximation;
  - that `U_n` overstates the frozen SD by about 22% on L2: conservative for the bias reading,
    while it pulls the SE ratio toward its lower edge; and that coverage is jittered by `J_n` only;
  - that a frozen-outcome bootstrap could measure the frozen variance, at an oracle-bound gain, and
    is not built;
  - the fail-only state and `bool(report)`'s `TypeError` (2.4);
  - the readings, the one-sided verdict, the blind note and the ideal false-fail rate;
  - the cross-fitting argument;
  - the refuter-table row.

  It says that the ATC, the levels other than `E Y(1)`, and RR and OR rest on derivation and exact
  unit tests, with no pilot cell.
- **`refutation.md`**: "Check against a known answer" gains `reassignment`, and "Every test and
  argument" gains `reassignment=`.
- **`nuisance-learners.md`**: the tool list gains the check, and the rev 27 sentence about the
  withdrawn plasmode is replaced by one about A3's reassignment check.
- **`scope-and-refusals.md`**: section 5's refusals. **`evidence.md`**: the study's instrument.
- **API**: `sensitivity-validation.md`, `object-index.rst` and `results-assessment.md` (the
  `learners()` check).
- **`docs/references.md`**: Advani et al. Franklin et al. stays.
- **`roadmap.md`**: the X130 entry lists A3 with its PR. It says Parts B to D will add their own
  reassignment pieces, and names the frozen-outcome bootstrap as a possible later refinement.
- The handoff runs `python -m tests.docs_impact --worktree` and fixes what it lists.

## 10. Tests (unit, fast tier; each with a nonzero witness)

- **T1 exact truth.** On a small fit, the truth equals the brute-force finite sum for continuous
  (clipped and unclipped), binary in both effect directions, the levels, ATT, ATC, RR and OR.
  Witnesses:
  - flipping the imputation's sign (`A - a` for `a - A`) moves the continuous truth by `2 tau_hat`,
    and the test fails;
  - inverting a thinning ratio fails the binary case;
  - swapping `e` for `1 - e` in the ATT weights fails.
- **T2 identities.** For `n = 8`, enumerate all 256 assignments, plus the flips where binary.
  - Check (I1) and (I2) exactly, with an arbitrary `Q` and `g`, for the ATE and both levels.
  - Check the estimating-equation expectations (I1-ATT) and the ATC's exactly.
  - For RR, OR and the ATT ratio, check the first-order identity to a stated tolerance in a
    large-`n` simulation.
  - Witnesses: with `g = e`, `b = 0`. With `g ≠ e`, `b` is nonzero, and flipping its sign fails.
- **T3 leak witness.** On a constructed law with `Cov(g0(1 - g0), taubar0) ≠ 0`, take the exact
  expectation over assignments under the imputed construction.
  - An in-sample `e` that uses `A_i` gives a nonzero conditional bias for an oracle-`Q` AIPW, of
    the predicted sign.
  - The cross-fitted `e` gives none.
  - A second law with the covariance at 0 gives zero systematic bias in both.
- **T4 the withheld variance.**
  - By enumeration, `E[(1/n^2) sum D*_i^2] = V_c + U_n` for `g ≠ e`, with `b` nonzero, and
    `U_n = Delta_n` when `g = e`.
  - The `band_readings(withheld_variance=)` bias half-width, ratio and jitter match it.
  - `withheld_variance=0` reproduces today's readings bit for bit.
  - The SE ratio moves by exactly `sqrt(1 + U_n/s^2)` (A3-1's (m3)).
- **T5 draws.** Row order, every non-treatment and non-outcome field, and the declarations are
  kept. Both arms appear. The draws are seeded and reproducible.
- **T6 selection.** The smallest out-of-fold log loss is picked. The user's learner appears as
  "yours". Paired SEs match a direct computation. `yours_tied` is set when "yours" is chosen or
  within one SE, and not otherwise. A known mechanism skips selection.
- **T7 refusals.** One per bullet of section 5, each checking its text and reason.
- **T8 summary and verdicts.**
  - The summary contract of the existing generated tests, with fixtures in
    `tests/unit/summary_fixtures/`, the scope sentence and the descriptive lines.
  - **`passed` is never `True`.** A fixture whose readings are all inside gives `None`. One
    confidently outside reading gives `False`. Both are checked for a continuous and a binary
    outcome.
  - **The fail-only state** (review 2, M3):
    - `verdict` is `"no_confident_fail"` for a fail-only test with no fail, `"failed"` after a
      confident fail, and `"descriptive"` for a reassignment test whose type's verdicts did not
      ship;
    - the rendered refute summary for a fail-only `None` uses the fail-only words ("No reading is
      confidently outside its band. This check never reports a pass."), against the withheld or
      descriptive words for a withheld `None`;
    - `learners(checks=("reassignment",))` prints the fail-only reading, with `flagged` `None`
      after no fail and `True` after a fail;
    - a report mixing a fail-only test with no fail and a passing generated test has `passed is
      None`, and `bool(report)` raises `TypeError` with the fail-only text. The same report with
      a confident fail is `False`.
  - The blind note appears exactly when `yours_tied` holds, and it does not change the verdict.
  - Wiring (A3-1's (m1)): with the truth replaced by the refits' mean, the bias reading is exactly
    0, and the test fails if the reading used any other truth.
  - The coverage jitter is `sqrt(J_n)`: for a continuous unclipped fixture it is exactly 0, and
    the coverage reading equals the plain count. A fixture with `Delta_n > 0` gives a different
    count (a nonzero witness).

## 11. Open questions

**Decided by the thread** (recorded, not open):

- **`passed`.** It is `False` when a verdict-carrying reading is confidently outside its band, and
  `None` otherwise. It is never `True`, for any outcome. This follows Eric's standing principle that
  no tool prints a verdict that a learner is adequate. It closes A3-2's open item 1.
- **Q2, targets.** A3 ships the levels, ATE, ATT, ATC, RR and OR, derived in 2.3 and enumerated in
  T2. The other point targets are refused with the reason in section 5.
- **Q9, scope.** A3 covers point binary treatments. Parts B to D add their own learned-law pieces
  later, and they inherit `U_n`.
- **The binary-detection research's recommendations** (section 7.3) are adopted:
  - keep the imputation and `U_n`, documented as conservative;
  - L2's gated cell moves to `n = 4000`;
  - the three rejected rows are added to section 3;
  - the resolution sentence goes into the scope sentence and the docs;
  - `cate` stays refused for binary outcomes;
  - the reference-effect correlation and P-qg's drift are printed.
- **Q4, binary outcomes** (Eric, 2026-12-02 06:08Z). Every outcome type reports confident fails
  and never a pass, so yes/no outcomes get fails, subject to cell B's gates. This is what A3-3 and
  A3-4 were written on. *Historical note:* A3-3 and A3-4 kept Eric's earlier choice (readings only
  for binary outcomes, option A of 02:45Z) as a switch, costed at about 3.3 CPU-h for stage 0 and
  18 for the pilot. The decision retires the switch, and nothing in the design depends on it.

**Design calls made here:**

- **M3 becomes a note** (2.4). With no pass in the vocabulary, withholding verdicts in the blind
  case no longer guards against a false certification. It would only hide a real fail, such as a
  coverage fail from a short SE. So the readings keep their verdicts, and the blind note says the
  absence of a fail means nothing there. If the thread prefers A3-2's withholding, cell C's G1 is
  discounted by the 0.95 verdict share again, which changes the figures by under 0.01 at assumed
  rates.
- **B5** gates P-qg's false alarms on L2 at `n = 1000`, because fails are reported at every size.
- **Q1, effect default.** Keep `"constant"`. The `cate` arm (P-mis, P-qg and P-ok2 on 10 L1 samples
  each) is printed. The default switches to `"cate"` only under a fresh declaration, and only if
  the arm shows both:
  - no confident fail with `U_n` for P-ok2 or P-qg;
  - a higher P-mis mean-bias fraction, with a paired 95% interval of the difference above 0.

  `cate` stays refused for binary outcomes. The research found that fitted couplings lose
  detection (0.05 against 0.17).
- **Q3, gate levels.** G1 to G4, B1 to B5 and S6, as above, with their pass probabilities. They were
  set after seeing review 1's samples, this plan's checks and the binary research, all reported in
  full.
- **Q5, name.** `reassignment`, with `ReassignmentLaw`.
- **Q7, study size.** P-ok2 is O = 40 on L1 at `n = 4000`, and P-ok3 and P-ok4 are O = 80 each in
  L2's single gated cell. The study enters its L1 `n = 4000` witness first: P-ok2's product bias grows like
  `sqrt(n)` in SD units (section 7.4), and it read +0.116 SD at `n = 1000`.
- **Q8, library.** Discrete selection over the fixed four plus "yours". The stress arms measure
  the cost of a library without the real class.

**Open, for the thread:**

1. **False-alarm caps.** At 2 of 30 and 4 of 60, "both types" passes with probability 0.78 at
   assumed rates and 0.36 pessimistic. After a clean stage 0 the predictive figure is 0.50. At 3 of
   30 and 5 of 60 the assumed-rate figures are 0.95 and 0.70, at CP upper bounds of 0.265 and
   0.184. Review 2 agreed with keeping the stricter caps, and so does this plan. Raising them after
   seeing these numbers would look like tuning.
2. **The cell B witnesses.** P-ok2 entered on L1 and failed on L2 at `n = 4000` (stage 0). That
   failure is recorded as a finding under the red-cell procedure (section 6). P-ok3 (the
   class-holding case) and P-ok4 (flexible on both sides) replace it, through stage 0b. A witness
   that stage 0b stops is not replaced, and B2's claim narrows to the other one. No further swap is
   allowed without a stage 0b reading.
3. **The frozen-outcome bootstrap.** A shipped version needs a fitted outcome law, and its gain on
   L2 at `n = 1000` is at most 0.17 to 0.28 (an oracle bound). It is not in A3. Whether it becomes
   a later row is for the thread.
4. **Two B2 witnesses** (design call, review 3 M1 option (a)).
   - P-ok3's outcome library holds L2's class. It passes by double robustness, and it certifies only
     the class-holding case.
   - P-ok4 holds neither class, and certifies the realistic flexible case at a remainder of about
     0.09 SD.
   - B2 needs both, at the cost of the binary type's predictive figure: 0.53 instead of 0.66.
   - Option (b), P-ok4 printed only with a narrowed claim, was the cheaper alternative. It was not
     taken.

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

**Read first-hand by the binary-detection research** (`a3-binary/report.md`; the texts are in that
research's `lit/` and are not copied here). This plan cites them through the report only:

- Abadie, Athey, Imbens and Wooldridge, arXiv 1706.01778v2: sec. 2, Comments 1 to 6, and sec. 4,
  Lemma 3. The Neyman and EHW variance is conservative for the sample effect. The
  attribute-residualized analogue was tested and does not shrink `U_n`.
- Knaus, Lechner and Strittmatter, arXiv 1810.13237v2: sec. 5.2, Table 3. Controls are kept, a
  pseudo-treatment is drawn from an estimated logit propensity, and `Y1 = Y0 + xi`. The individual
  effects are specified, not estimated, "because estimation might favor similar estimators under
  investigation". They use `n = 1000` and `4000`.
- Schuler et al., Synth-Validation, arXiv 1711.00083v1, sec. 3.1 (`sources.md` [1]): a
  treatment-real construction. Methods inside the generator's model space are correctly specified
  relative to it (p. 7).

**Unread sources** (named, not cited from memory; the plan's derivations do not rest on them):

- Huber, Lechner and Wunsch (2013), "The performance of estimators based on the propensity
  score", *Journal of Econometrics* 175. The placebo design's original statement. Known here only
  through Advani et al. sec. 2.1.
- The published versions of Knaus et al. (*The Econometrics Journal*, 2021) and Abadie et al.
  (*Econometrica*, 2020), whose arXiv versions the research read.
- Aronow, Green and Lee (2014), *Annals of Statistics* 42(3): sharp variance bounds for binary
  potential outcomes, relevant to a tighter `Delta_n` on binary outcomes.
- Fogarty (2018), *JRSS-B* (title and volume to be confirmed): finite-population variance
  estimation, relevant to `U_n`'s conservatism.
- Imbens (2004), the review of average-effect estimation under exogeneity, *Review of Economics
  and Statistics*. The conditional average treatment effect and its variance.
- Neyman (1923, transl. 1990) on the conservative finite-population variance. `Delta_n` is its
  analogue here.
- The published version of Advani et al. (*Journal of Applied Econometrics*; locators not
  verified).
