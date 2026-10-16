# X43 pre-queue study design review: `categorical-incremental`

Reviewer: subagent (Opus), 2026-10-16. Subject: `X43-study-design.md` and the study code on the
local worktree branch `x43-study` at `f4394ba1` (not pushed). Plan: `X43-plan.md` rev 2.2,
section 5 and the Rev sections. Pilots: `reviews/x43/design-pilot/`. Interpreter:
`/home/claude/cleverly-tmle/.venv/bin/python` with
`PYTHONPATH=/home/claude/x43-study/src:/home/claude/x43-study` (checked: `cleverly.__file__` is
`/home/claude/x43-study/src/cleverly/__init__.py`). Probe scripts and logs are in
`/tmp/claude-0/x43-design-review/`. I did not run the registered study and edited no repository
file.

**Verdict: fix then queue.** The laws, truths, controls, sizes and budget hold. One major
finding: no gated cell depends on the K > 2 softmax fluctuation at first order, and a cheap cell
that does is feasible (probe below). The minors are declaration text and design-test hardening.

Counts: blocker 0, major 1, minor 7, nit 3.

The design test passes at `f4394ba1`: `pytest -q -n 1 tests/unit/test_categorical_incremental_design.py`,
exit 0, `40 passed in 28.60s` (`design_test.log`).

## Answers to the four flagged points

### 1. PRIMARY_N = 8,000 instead of the rung rule's 2,000: accept

The departure is sound, and 8,000 is the right choice.

- The plan's rung rule (pilot bias at most 0.25 in 400 draws) compares a noisy pilot estimate
  with the margin itself. It ignores the gate's 99% half-width (2.58 / sqrt(1,000) = 0.082) and
  the pilot noise (0.05). A row with true bias 0.20 meets the rung rule and fails the gate with
  probability about 0.9. Sizing n for pass probability is the brief's sizing principle applied to
  n, so the rule is the plan's defect, not the design's.
- The decay model holds where it can be computed exactly. The in-sample point fit with saturated
  learners is the plug-in of the empirical law (pilot movement exactly 0), so its bias is a
  function of the multinomial counts only. A Monte Carlo of that plug-in (1,000,000 count draws
  per n, no `cleverly`) gives the standardized bias of `ate_ipsi[T_a vs natural course]` as
  0.1145, 0.0809, 0.0584, 0.0406, 0.0281 at 1k, 2k, 4k, 8k, 16k (MC SE 0.0008). Each doubling
  multiplies it by 0.71 (`insample_exact_bias.txt`). The pilot trend fit gives c = 0.124 against
  the exact 0.1145.
- Family L drives the choice, and its bias is real. The 2,400-draw 8k pilot puts the L and L0
  contrasts at 0.077, 0.074, -0.067, -0.055 SD (2.7 to 3.8 MC SE from 0). The 1,600-draw 16k
  pilot puts them at 0.014 to 0.051. This fits a second-order remainder of about 6.7 / n.
- 8,000 is the smallest rung at 0.95 under every model I tried (`primary_models.txt`):

  | model | 2k | 4k | 8k |
  | --- | --- | --- | --- |
  | design test (trend, 400-draw rungs), P x L | 0.33 | 0.87 | 0.99 |
  | L, trend fitted to all pilots weighted by draws | 0.48 | 0.93 | 0.995 |
  | L, direct at 8k from the 2,400-draw pilot | | | 0.979 |
  | L, pooled, no decay | 0.92 | 0.92 | 0.92 |

- It is not gaming. An inconsistent estimator has a standardized bias that grows as sqrt(n), and
  a linear remainder gives a constant one. A larger n hides neither, and the gate gets stronger
  against inconsistency. The alternative, more replicates at 2,000 (R = 4,000 costs about the
  same CPU), would pass on precision while the true biases sit at 0.14 of a 0.25 margin. That is
  closer to buying a pass than raising n is.
- What 8,000 gives up is evidence at small n, where L has bias 0.10 to 0.15 SD. Publish the rung
  pilot as reported data and state the gated size on the evidence page (finding 6).

### 2. L0 SE ratio 0.958 at 8k: the reading is not justified; it is Monte Carlo, not finite-sample

A finite-sample excess variance should shrink with n. The L0 contrast's empirical SD x sqrt(n)
was 0.925 (2k), 0.920 (4k), 1.004 (8k), 0.946 (16k), against the bound 0.9597. Only 8k is high
(+3.1 SE), and it is non-monotone in n. The reported SE was on the bound at every n (0.961 to
0.969 x sqrt(n)), so the variance estimator is not biased at K = 3. History cells are not sparse
at 8k: the smallest L0 cell has probability 0.0054, which is 17 rows per learner fold.

Probe (`probe_l0.py`, fresh stream `SeedSequence([4343, 7, 8000, i])`, 1,200 draws, 833 s on
two processes; `probe_l0_8k_summary.txt`):

```text
draws 1200 sd*rtn 0.9642 (rel se 0.0204) meanSE*rtn 0.9616 ratio 0.9973 cov 0.9492 stdbias 0.0472
```

On fresh draws at 8k the ratio is 0.997 and the coverage 0.949. The pilot's 0.958 was a 3 SE
excursion of those 2,400 draws, and the probe does not reproduce it. No defect is indicated.
Keep `LONGITUDINAL_N = 16,000`: its own 1,600-draw pilot is independent data, and the arm-pooled
rule already accounts for it. Correct the stated reason (finding 3).

### 3. Verdicts on `mechanism_term_dropped` and `binary_blip`: keep them

- The shared rule `score_necessity_rule` (`evidence/property_verdicts.py:2626-2682`) judges
  controls "below calibration band" already. X19's registered `mechanism_term_necessity`
  (`longitudinal_incremental_properties.py:788-800`) and `treatment_score_necessity`
  (`incremental_intervention_properties.py:409-420`) use the same verdict. The failure
  accounting (`PROPERTY_RULES`, `categorical_incremental_properties.py:751-759`) matches it.
- The verdict adds a failure condition. It does not make the family easier to pass, and it turns
  "the instrument can see the omission" into a checked claim.
- The exact ratios 0.6136 and 0.7848 sit 0.32 and 0.15 below 0.93. The interval half-width at
  R = 3,600 is about 0.02, so the pass probability is 1.000 for each.
- Record it as a plan revision that supersedes the 5.2 row "controls, no verdict" (finding 8).

### 4. Calibration R = 3,600: accept

I reproduced the arm-pooled rule: family pass 0.735, 0.863, 0.931, 0.966, 0.983 at R = 2,400,
2,800, 3,200, 3,600, 4,000. Under perfect calibration a single cell passes with 0.977 at 2,400
and 0.999 at 3,600, so the brief's floor (0.90) holds with room to spare. The pooled rule binds
because of the between-cell spread. The one sensitivity is the L0 cell. At a true ratio of 0.97
its pass falls to 0.82. The fresh-seed probe (point 2) and the 16k pilot (1.016 +- 0.018) both
put the true ratio near 1, so 3,600 stands. The necessity family also reads 3,600 draws. It
needs fewer, but the cost is 8 CPU-minutes, so no change.

## Verified claims

| claim | check | result |
| --- | --- | --- |
| Truths do not depend on `cleverly` | `tests/discrete_law_categorical_ipsi_point.py`, `..._longitudinal.py`, `discrete_law_longitudinal_incremental.py`, `discrete_law_longitudinal.py`, `discrete_law.py` import only numpy, pandas, sklearn base; `tests/unit/test_oracle_independence.py:28` globs `discrete_law*.py` | holds |
| Point truths, two routes | design test `test_the_point_truths_by_a_second_route` (longhand cell sum) and the complex-step Gateaux check of the closed-form EIF to 1e-10 | holds |
| L truths | my longhand g-formula over (W, A1, L2, A2), written from `_conditional` and `_mean` only: natural course 3.126253263590, T_a 4.052998352816, T_b 2.295735804568, equal to `LL.truth` on L and L0 to 12 digits; contrast 0.926745089 (`l_longhand.txt`) | holds; the design test has no such route (finding 4) |
| Complete-case limit is exact | my longhand on the law conditioned on C1 = C2 = 1: retention 0.832594, limit 4.150891 against truth 4.052998, equal to `complete_case_limit` (`l_longhand.txt`) | holds |
| Complete-case control can fail | gap 0.0979; at 16,000 x 0.8326 complete rows the gap is 5.8 SE; P(error > 2 SE) is about 0.9999; asserted >= 0.90 (`test_categorical_incremental_design.py:261-274`) | holds |
| Mechanism-term controls fail exactly | `dropped_sd / eif_sd` = 0.6136, `blip_sd / eif_sd` = 0.7848, asserted to 1e-4 (`:249-258`); the 8,400-draw pilot reads 0.6140 and 0.7847 (`pilot_cal_p_summary.csv`) | holds |
| The blip control removes the third level's score | `blip_mechanism` keeps levels a, b only (`discrete_law_categorical_ipsi_point.py:259-278`); the third level carries 1 - 0.7848^2 = 0.38 of the curve's variance | holds |
| L carries a mechanism term the L calibration cell can see | my derivative of the L0 functional with the treatment conditionals frozen at the truth: curve SD 0.9597 (equals `eif_sd`), without the mechanism terms 0.7627, ratio 0.795, share 0.368 (`l_mechanism_share.txt`) | holds; not asserted in the design test (finding 5) |
| Power cell in [0.80, 0.90] | `design_power` on law Pw at n = 4,000: 0.8724, asserted (`:306-312`); pilot 0.8625 at 400 draws | holds |
| Type I cell measures size | P0 contrast is 0 (`test_the_sharp_null_has_one_mean`); pilot rejection 0.0475 | holds |
| Known-mechanism cell has something to measure | its bound is 0.581 against 0.947 with the term; a library that kept the mechanism term under known g would read an SE ratio near 1.63 | holds |
| Stratified cross-fitted K = 3 cell | `point_stratified_t_a_v1`, `strata=["V"]`, five folds, three levels (`categorical_incremental_properties.py:428`); the stratified softmax is the `(n, K, R)` covariate of `fluctuation/mechanism.py:361-405`; pilot SE ratio 0.995 at 8,400 draws | holds; movement not measured at study scale (finding 2) |
| Joint primary pass 0.33 / 0.87 / 0.99 | reproduced from the design test tables: P 0.927, 0.994, 1.000 and L 0.353, 0.877, 0.990 at 2k, 4k, 8k (`primary_models.txt`) | holds |
| R = 3,600 by the arm-pooled rule | reproduced `family_pass_probability`: 2,400 0.735; 2,800 0.863; 3,200 0.931; 3,600 0.966; 4,000 0.983 (`calibration_r.txt`) | holds |
| Seeds unused | `grep -rn "20261843\|2026184301"` over the worktree finds only `canonical_categorical_incremental.py:78-79` and the design test; `test_the_study_draws_from_its_own_seeds` checks the registry | holds |
| Row ids free | `git grep` on origin/main `7473aad8` and on all 74 remote branches finds no `"T35"` or `"G39"` row in `_support_rows.py` | holds |
| Support rows cover the gated cells | T35.in_sample (point in-sample primary), T35.cross_fitted (cross-fitted primary, t_a and t_b calibration, full curve, null, power), T35.known, T35.strata, G39.cross_fitted (L primary and calibration), G39.complete (L0). The reported cells (`in_sample_fit`, `censoring_complete_case`, `mechanism_constant`) and the misspecified-learner `single_robustness` cells license nothing | holds; stale line citations (finding 9) |
| Necessity verdicts match a shared rule | `property_verdicts.score_necessity_rule` (`evidence/property_verdicts.py:2626-2682`) already judges controls "below calibration band"; X19 `longitudinal_incremental_properties.py:788-800` and `incremental_intervention_properties.py:409-420` use it | holds |
| Budget about 11 CPU-h | recomputed from the measured seconds per fit: P primary 0.08 h, P calibration and necessity 0.58 h, null, power and robustness 0.61 h, L primary 0.95 h, L calibration 6.4 h, complete case 1.3 h, one-fold L about 1 h (not timed) | realistic; 11 to 12 CPU-h |

## Findings

### 1. Major: no gated cell depends on the K > 2 softmax fluctuation at first order

What is new for K > 2 is the categorical mechanism term and the softmax fluctuation that solves its
score. The study shows the mechanism term well. The full curve is calibrated, the dropped and
blip controls fall below the band, and the blip control removes the third level's score. The
softmax update is not tested at study scale. With saturated, cross-fitted learners the
fluctuation moves $\hat g$ by O(1/n). The median movement is 0.0019 at 4k and 0.0009 at 8k
(`pilot_p_summary.csv`), and its effect on $\hat\psi$ is far below one SE. A defective update,
such as M5 (one-versus-rest) or M6 (uncentred covariate), leaves the score residual at the same
order and moves no gated statistic. Plan rev 2 finding 1 says the evidence page names "nonzero
median movement" as the softmax evidence. That shows the code runs. It does not show that the
update is correct. C1t and M5/M6 in the fast tier are the real witnesses today.

A first-order cell is cheap. Fit the cross-fitted point TMLE with a consistent mechanism that
has a deliberate first-order error along the mechanism score: the saturated frequencies tilted by
$\exp\{\lambda\, c_{T_a}(w, a)\}$, with $c$ the contrast's `mechanism_coefficients` and
$\lambda = 2/\sqrt n$. The exact plug-in bias is first order: 1.180 SD at every n, linear to
0.001. Only the mechanism fluctuation can remove it. Probe (`probe_softmax.py`, n = 4,000,
400 draws, 28 s on two processes; `probe_softmax_4k.log`):

```text
exact plug-in std bias (first order): 1.1804503733692018
draws 400 targeted std bias -0.029 (MC se 0.050) plug-in std bias 1.278 Q-targeted-only std bias 1.277 SE ratio 0.995 median movement 0.0144 time 28 s
```

The outcome fluctuation leaves the bias in place (1.277, read with
`incremental_estimates(result, targeted_outcome=True)`). The softmax removes it (-0.029), and the
interval stays calibrated (0.995).

Remediation: add a family `mechanism_targeting` on law P at n = 4,000 with R = 2,000 (about
0.1 CPU-h), and a stratified twin.

- Positive cell: the TMLE, gated by bias equivalence.
- Control: the outcome-only-targeted estimate, which must fail bias equivalence. The design
  test asserts its exact first-order limit, 1.18 SD.
- The design test asserts that M5 and M6, applied by monkeypatch, move the positive cell's
  expected bias past the margin on the exact law.
- The evidence page names this family as the study-scale softmax evidence.

The alternative is to keep the study as it is and remove "softmax evidence" from the page's
claims for the study, leaving C1t as the only witness. That is weaker, and it does not answer
what the study adds for K > 2.

### 2. Minor: the "nonzero movement" assertion reads pinned pilot constants

`test_the_softmax_witness_moves_out_of_fold_only` (`test_categorical_incremental_design.py:378-381`)
asserts that numbers typed into `RUNG_PILOT` are positive. A code change that stopped the
fluctuation would not fail it. It also omits the stratified cell, and the pilot's stratified
`movement` column is empty. No study row records movement (`mechanism_movement`,
`categorical_incremental_common.py:127`, has no caller in the study). Remediation: record
`mechanism_movement` per replicate as a reported column in the point calibration rows. Add a live
design-test fit, cross-fitted, unstratified and stratified, at n = 4,000 that asserts movement
> 0 in each stratum. Finding 1 subsumes this if adopted.

### 3. Minor: the L0 8k deficit is declared as finite-sample, which the data contradict

`X43-study-design.md` decision 2 and `categorical_incremental_properties.py:105-108` give the
8k L0 ratio 0.958 as the reason for `LONGITUDINAL_N`, and call it finite-sample excess variance.
The deficit is non-monotone in n, and a fresh-seed probe reads 0.997 at 8k (point 2). Remediation:
state that the 2,400-draw value was a Monte Carlo excursion that a 1,200-draw fresh-seed probe
did not reproduce (ratio 0.997, coverage 0.949). Keep 16,000 as a sizing choice backed by its own
pilot. Add the probe to `design-pilot/`.

### 4. Minor: the L truths have no second route in the design test

The note says truths are "checked by two routes to 1e-12". For law L the design test checks L
against L0 and the natural course against the observed mean. Both use the same `functional` or a
factor of 1. The one-fold test compares the library with the oracle, which is not an independent
route to the truth. My longhand g-formula (`l_longhand.txt`) confirms 4.052998352816 (T_a) and
2.295735804568 (T_b) to 12 digits, and the complete-case limit 4.150891. Remediation: add that
longhand (about 15 lines, written from `_conditional` and `_mean`) to the design test for the
three plans and the complete-case limit.

### 5. Minor: law L's mechanism share is not asserted

The L calibration cells are the only study-scale check that the longitudinal K = 3 mechanism term
is present. Their power to see an omission depends on that term's share. I computed it at
0.368: the curve without the mechanism terms has SD ratio 0.795, below the band
(`l_mechanism_share.txt`; the derivative of the L0 functional with the treatment conditionals
frozen at the truth). CLAUDE.md asks for a nonzero witness when a term can vanish. Remediation:
assert in the design test that the L0 and L ratios are below 0.93, by this frozen-conditional
route.

### 6. Minor: the primary sizing table discards the larger L pilots

`LONGITUDINAL_BIAS` (`test_categorical_incremental_design.py:587-598`) uses the 400-draw rungs
only. The 2,400-draw 8k and 1,600-draw 16k pilots exist and are 6 and 4 times more precise.
Refitted on all of them, the conclusion stands: L reads 0.93 at 4k and 0.995 at 8k (point 1).
The in-sample P rows have an exact bias (point 1), so they need no trend fit. Remediation:
weight the trend fit by draws over all pilots, and use the exact plug-in bias for the in-sample
rows. Publish the rung pilot, or the exact in-sample curve and the fitted L curve, on the
evidence page as finite-sample bias at 1k to 4k. State that the gated size is 8,000.

### 7. Minor: the record's efficiency bound for the L0 scenario is law L's

`EFFICIENCY_SD` in `canonical_categorical_incremental.py:131-134` is keyed by estimand, so
`longitudinal_folds_5` (L0) shares law L's bounds. `claims.py:604-605` publishes each as a
`bound:<estimand>_standard_error` quantity, which a page prints beside the measured mean SE. For
`ate_regimen[T_a vs natural course]` that is 1.0172 against L0's 0.9597, 6% off. Remediation:
publish the L0 bounds under scenario-qualified names, or state on the page which law the bound
belongs to.

### 8. Minor: the design departures are not yet in the plan

Plan 5.2 says the necessity controls carry "no verdict", and 5.3 states the rung rule and
"2,400 for calibration cells". The design changes all three: `PRIMARY_N` 8,000, R 3,600, and the
control verdicts. It also adds `LONGITUDINAL_N` 16,000 and finding 1's family. Remediation:
write a plan revision (rev 2.3) that records each departure and its evidence before the
declaration commit. The declaration must not depart from the binding plan in silence.

### 9. Nit: stale line citations in the support cases

`support_cases.py:2033-2068` cites `canonical_categorical_incremental.py:218` (the fit is at
:220) and `categorical_incremental_properties.py:425, :426, :439, :457`. The fits are at :427
(known), :428 (stratified), :456 (L) and :474 (L0). `test_support_rows.py:151` checks only that
each line is in range. Fix them at registration.

### 10. Nit: the one-fold L cell is budgeted without a timing

`in_sample_fit` runs 3,600 one-fold fits at 16k. No one-fold fit was timed, and the budget's
2.4 h for "in-sample and complete case" assumes about 1 s per fit. Time one fit before the
declaration, and update the budget line.

### 11. Nit: state that single-robustness intervals are not valid

The constant-outcome cells read SE ratios of 0.86 to 0.89 (pilot). Under a misspecified outcome
regression, the remainder is first order in $\hat g - g_0$, so it inflates the variance and
leaves no bias. The cells gate bias only, which is correct. The evidence page should say that
their intervals are anti-conservative, so that a reader does not take the bias pass as an
interval claim.
