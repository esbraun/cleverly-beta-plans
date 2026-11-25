# P1 PR 3: diagnosis of the two red gated cells in the declared `projection-methods` run

Run: `c566a4c2` on `claude/p1-pr3` (declared commit `32f9d8ac`, 2,400 / 5,600 reps, exit
"statistical property gates failed"). Every other gate passed. Not committed. No study code, gate,
threshold, seed or artifact was changed, and the study was not rerun.

**Summary.** Neither red is an estimator defect. Both are planning-prediction errors in the
law-P quadrature, of the same kind as F1. The quadrature models the outcome regression's limit
`Qbar*` as moved only by the equation (8) projection fluctuation, with equations (9) and (10)
treated as vanishing at a correct mechanism. Equation (9) does vanish there. Equation (10) does
not: its covariate `1_a g_r2,j / g_r1` goes to zero, but the fitted fluctuation along it grows
like `sqrt(n)`. The product therefore moves `Qbar*` by an amount that does not vanish with n (in
the probe below, ending a fit without equation (10) brings back the quadrature's numbers
exactly). This move shrinks the `dr_glm` intercept's conservative ratio from 1.19 to about 1.12
to 1.14. Under a slow mechanism, the active equation (10) also takes up roughly half of the
intercept's `R_3` term. On top of that, a positive finite-sample bias appears at n = 1,000.

- Cell 1 goes to a **redesigned cell with fresh seeds**: a corrected prediction and R = 8,800.
- Cell 2, under the declared reading for a control that does not detect, is a **red of the
  study**. The claim it guards is withheld until a redesigned ladder (4k / 16k / 64k) on fresh
  seeds is run under a new declaration.
- Both rows of this run publish as recorded, in red.

## 1. `dr_glm__intercept__conservative`

**Clause that failed.** `one_wrong_inference_verdicts`, rule C
(`tests/studies/evidence/property_verdicts.py:2339`):
`passed = ratio.low > margins.calibration_se_ratio[1] and floor and bias`.

| clause | threshold | observed | result |
| --- | --- | --- | --- |
| 99% bootstrap SE-ratio interval wholly above the band | lower > 1.07 (`Margins.calibration_se_ratio[1]`) | lower 1.0661 (point 1.1076, upper 1.1514) | **fail, by 0.0039** |
| coverage floor | `coverage_ci_lower` >= 0.90 | 0.9570 (coverage 0.9675) | pass |
| bias equivalent | +-0.25 SD (margin 0.00342) | 0.00075, CI (0.00003, 0.00147) | pass |

The interval itself is conservative. The SE-ratio CI excludes 1 from above, and the coverage CI
(0.957 to 0.976) lies wholly above 0.95. The row is not a calibration row, so the
finite-sample-to-`reporting` reading does not apply to it, and its intervals would not qualify
anyway.

**Evidence on the cause.** Each probe ran on a private seed stream, not on any study stream.
`tests/studies/projection_methods_properties._replicate` reproduces the run's replicates 0 to 4 of
`dr_glm_4k` and `dr_slow_1k` bit for bit, so the probes use the same code.

1. *Large-n fits, n = 200,000.* For each guard I compared the reported curve SD x sqrt(n) with the
   SD of that curve after removing its projection on the mechanism GLM's scores `(1, W1, W2)(A - g)`.
   The second number is the true curve under a correct parametric mechanism, as in
   `LawP.conservative_ratio`.

   | guard | equations solved | reported SD, intercept / slope | true SD, intercept | ratio, intercept / slope |
   | --- | --- | --- | --- | --- |
   | `()` | (8) | 1.031 / 1.093 (quadrature `D*`: 1.032 / 1.082) | 0.839 | 1.229 / 1.002 |
   | `("Q",)` | (8), (9) | **0.994 / 1.036** (quadrature 0.993 / 1.024) | **0.837** (quadrature 0.835) | **1.188** / 1.000 (quadrature **1.189** / 1.000) |
   | `("g",)` | (8), (10) | 0.972 / 1.103 | 0.860 | 1.129 / 1.002 |
   | `("Q", "g")`, declared | (8), (9), (10) | 0.967 / 1.024 (seed 2: 0.962 / 1.025) | 0.842 (0.846) | **1.148 / 1.001 (1.137 / 1.001)** |

   The quadrature is exact for the estimator that solves (8) and (9). Equation (10) is what moves
   the limit. At n = 100,000 the declared fit leaves `Qbar*` up to 0.98 (mean 0.085) from the
   quadrature's `Qbar*` on arm 1. The declared mechanism is also tilted cumulatively, by up to 0.043.
   This explains the earlier n = 60,000 reading of SDs about 3% below the prediction: 0.967 against
   0.993.
2. *n = 4,000, 1,000 fresh replicates of `dr_glm_4k`*: empirical SD 0.01304 +- 0.0003, mean
   reported SE 0.01516, ratio **1.162**, coverage about 0.98. The mean per-fit "true SD" from the
   projection residual is 0.01338, which corresponds to a ratio of 1.133. The run's 0.01369 (ratio
   1.108) is 1.8 SE from the probe's figure. Pooling the two gives an SD of 0.01350 and a ratio of
   **1.123**. One earlier 150-replicate batch, whose seed was not recorded because of hash
   randomisation, read an SD of 0.0160. I could not reproduce it: four later recorded batches read
   0.0123 to 0.0143. I report it and do not rely on it.
3. *dr_known*: the run's mean reported SE is 0.01515 against the quadrature's 0.0157 (factor
   0.966), and the empirical SD is 0.01527. Calibration is unaffected, because the reported SE
   follows the fit's own `Qbar*`.

**Classification.** This is a planning-prediction error in a harness reading, of the same class as
F1. F1 moved the predictions from the untargeted GLM to the equation (8) limit, and the declared
estimator's limit also carries the equation (10) move. It is not a method defect. The estimator
stays consistent, the reported SE stays calibrated (`dr_known` rows 0.992 / 0.973), and the
conservative case holds (true ratio about 1.12 to 1.15, above 1). Equation (10) on a vanishing
covariate is part of the published DR-TMLE algorithm (`drtmle`'s `Qsteps = 2` backfit, which
`solve_with_reduction` follows), not something introduced here.

**Pass probability the design should have shown.** This uses the conservative-pass formula with the
run's observed bootstrap spread constant, `spread = 0.732 r / sqrt(R)`. That constant is 2.5%
wider than the design function's `sqrt(0.51)`. At R = 2,400 the pass probability is 0.39 at
r = 1.108, 0.66 at 1.12, 0.84 at 1.13 and 0.94 at 1.14. The design at 1.19 showed above 0.999.
The cell was undersized for the estimator actually run.

**Route.** This is not `reporting`: that reading is for calibration rows whose interval contains 1.
It is not a defect fix either, because the estimator has no defect. It is a **redesigned cell with
fresh seeds**:

- The red row of this run publishes as recorded, with the conservative claim withheld for this run.
- **Prediction, computed at the declared estimator's limit.** Replace `LawP.conservative_ratio` as
  the planning source with a fitted-limit reading. That means K >= 2 fits at n = 200,000 under the
  declared guard, each taking the reported curve over its residual after projection on
  `(1, W1, W2)(A - g)`. That reading gives 1.143 (1.148 and 1.137). Keep the quadrature's 1.189,
  relabelled as the equation (8)+(9) limit, as a witness that the harness reproduces it under
  `guard=("Q",)`. The finite-n figure at 4k is lower (pooled 1.123). Plan at **r = 1.12**, which
  also gives predicted coverage `2 Phi(1.96 x 1.12) - 1 = 0.972`. Set `PLANNING_RATIO` to 1.12 and
  `PLANNING_COVERAGE` to 0.972.
- **Sizing.** The design test's convention is pass probability > 0.999 at the planning ratio.
  Under the spread above, that needs R = **8,800** at r = 1.12. The same R gives about 0.98 at
  r = 1.11 and about 1 at r >= 1.13. For comparison, 0.99 needs 6,800 and 0.95 needs 4,800. At
  0.50 s per fit, 8,800 fits cost 1.22 CPU-h. The bias clause (half-width 0.00037 against a margin
  of 0.0034) and the coverage floor pass with probability about 1.
- **Fresh seeds.** Add a new stream pair (for example `property_2_sample` and
  `property_2_fold_partition`) used only by the redesigned groups, and make the design test assert
  it is unique. The redesigned `dr_glm_4k` group produces both of its rows. The slope's `valid`
  row passed here (ratio 0.957, coverage 0.940), and it reruns with the group under the same rule.
- Threshold, band and rule do not change.

## 2. `dr_slow_n1000__intercept__first_order`

**Clause that failed.** Rule F (`property_verdicts.py:2343-2353`), with predicted sign -1:
`beyond = bias_ci_upper < -bias_margin`, together with the SE ratio inside `UNION_MODEL_SE_BAND`
(0.1, 10).

| clause | threshold | observed | result |
| --- | --- | --- | --- |
| bias interval wholly beyond the margin, negative side | 99% upper < -0.25 x SD = -0.007415 | upper -0.005320 (bias -0.00774, -0.26 SD) | **fail** |
| SE ratio in the union band | 0.1 to 10 | 1.022 | pass |

**The rest of the ladder in the committed outputs.**

| rung | intercept bias (SD units) | slope bias (SD units) | verdict |
| --- | --- | --- | --- |
| 1k | -0.00774 (-0.26) | -0.01311 (-0.44) | intercept red, slope pass |
| 4k | -0.00842 (-0.63) | -0.00829 (-0.53) | pass |
| 16k | -0.00661 (-0.96) | -0.00628 (-0.80) | pass, coverage 0.879 / 0.874 |
| growth 1k to 16k | +0.70, CI (0.57, 0.83) | +0.36, CI (0.23, 0.49) | pass |

The prediction after F1 was -0.698 / -0.887 / -1.122 on the intercept and -0.518 / -0.659 / -0.835
on the slope. In raw units the intercept's prediction is -0.0219 / -0.0139 / -0.0088. The observed
bias is roughly flat at -0.007 to -0.008 instead of falling like n^(-1/3). Signs and growth are as
predicted, but the magnitude is 35% of the prediction at 1k, 60% at 4k and 75% at 16k.

**Evidence on the cause.** All probes used private streams.

- *The offset's own limit.* With the 1k offset `0.1 W2 (1 + W1)` at n = 16,000 (160 reps), the bias
  is -0.0116 +- 0.0005 on the intercept and -0.0131 +- 0.0006 on the slope. The quadrature's `R_3`
  proxy for the same offset is -0.0219 and -0.0168. With `g_r2` nonzero under the slow mechanism,
  equation (10) is active and absorbs about half of the intercept's remainder. The proxy
  (`LawP.remainder_displacement`, at the equation (8) `Qbar*`) does not model this.
- *Finite-sample bias at 1k.* `dr_glm` at n = 1,000 with no offset (600 reps) shows a bias of
  +0.0022 +- 0.0012 on the intercept and -0.0030 +- 0.0014 on the slope. The sum of the offset's
  limit and this finite-sample bias, -0.0094, roughly accounts for the run's -0.0077. A fresh
  400-replicate probe of the declared 1k cell read -0.0029 +- 0.0015 (-0.095 SD), 2.7 SE from the
  run. Either value fails the rung.
- *Scaling the offset does not rescue the intercept at 1k.* At 1k, 400 reps each, an offset of
  2 x the declared one gives -0.136 SD on the intercept and -0.633 on the slope. An offset of 3 x
  gives -0.244 and -0.799. The intercept's bias at small n saturates.

**Power the design should have shown.** At R = 1,000 the bias half-width is 0.081 SD. Passing with
probability 0.95 needs a true value of -0.383 SD or below. At the true value, about -0.1 to
-0.26 SD, no R reachable in this study passes the rung.

**Classification.** This is a planning-prediction error: an `R_3` proxy that ignores the active
equation (10), plus a finite-sample bias at n = 1,000. It is not an estimator defect. The other
five ladder cells and both growth cells detect as declared.

**Route (declared reading).** "A control that does not detect (... a ladder rung whose bias
interval does not clear the margin on the negative side ...) is a red of the study, not of the
estimator. ... That cell's claim is withheld until the control is repaired under a fresh
declaration." The intercept row publishes red. The claim the ladder guards stays withheld until a
**redesigned ladder on fresh seeds** passes.

**Redesign.**

- **Ladder (4k, 16k, 64k)** with the same law and the same offset `n^(-1/3) W2 (1 + W1)`, R = 1,000
  per rung, on fresh streams. Growth is read from 4k to 64k. All three rungs rerun, because the
  growth cells read the smallest and largest rungs.
- **Predictions by simulation, not by the `R_3` proxy.** At 4k the run gives -0.63 / -0.53 and at
  16k it gives -0.96 / -0.80 (intercept / slope). For 64k, the observed growth per factor of 4
  (about 1.5) extrapolates to about -1.4 / -1.2. The n^(1/6) rate gives at least -1.21 / -1.01.
  Before the declaration, a declared probe at 64k (about 40 fits on a probe stream) should pin it.
  The design test should pin the simulated rungs with their SEs. The quadrature can remain the sign
  and witness floor (plan 6.2): at 4k it is still above 0.4 SD on both terms.
- **Pass probabilities.** For the 4k rung at a pessimistic true value of -0.5 SD, discrimination is
  `Phi((0.5 - 0.331) / 0.0316)`, about 1. Growth from 4k to 64k is at least about 0.5 SD against an
  SE of about 0.045, so about 1.
- **Cost, unsmoked.** A 64k fit takes about 4 x 1.88 s = 7.5 s, so 2.1 CPU-h. With 4k at 0.19 and
  16k at 0.52, the ladder totals about 2.8 CPU-h, plus a smoke. A cheaper alternative is
  (4k, 16k, 32k), about 1.8 CPU-h, with the growth read over a factor of 8.
- Do not keep a 1k rung on the intercept, and do not make the margin one-sided-weaker. Either
  would lower a threshold or downgrade a cell.

## 3. Other findings to record

- **The docs' efficiency figures are off again.** `docs/technical-reference/conditional-effects.md:746-747`
  states 0.0157 / 0.0162 (DR-TMLE, mechanism declared) against 0.0163 / 0.0171 (TMLE). Those are
  equation (8)+(9) figures. The declared estimator's are about 0.0153 / 0.0162 (0.967 / 1.024 over
  sqrt(4000)), so DR-TMLE is about 6% tighter than TMLE, not 4% and 5%. The same applies to the F1
  table in the plan and to `READING_CLAIMS`.
- **The study's d_star readings are unaffected.** They are spread readings and carry no verdict
  (run: 1.033 / 1.008).
- **Probe cost.** The probes cost about 0.45 CPU-h, roughly 3,100 fits. That is more than the brief's
  "a few hundred", mostly in the 1,150-replicate `dr_glm_4k` check and the 1,200-replicate offset
  scaling. The scripts are `p1.py` to `p7.py` in
  `/tmp/claude-0/-home-user/f9635f3d-2d15-5643-88e8-7d8ff09fe129/scratchpad/pr3diag/`. Run them
  from `/home/user/p1-pr3` with `PYTHONPATH=src:.` and `OMP_NUM_THREADS=1`.

## 4. What the redesign declaration needs

1. A plan section, "Redesign after the declared run", stating the two errors above, the new
   predictions, R, streams and cost. It needs review before any code.
2. Code: a fitted-limit conservative reading, the new `PLANNING_*` values, `dr_glm_4k` at R = 8,800
   on new streams, `LADDER = (4_000, 16_000, 64_000)` with simulated pins, a 64k smoke timing, and
   the design-test updates. The quadrature's 1.189 is retained as the `guard=("Q",)` witness.
3. A declared run of the redesigned groups only, about 1.2 + 2.8 = 4 CPU-h. This run's rows stay in
   the record as red.
