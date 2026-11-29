# X5 plan review 3 (rev 3)

**Verdict: amend then implement.**

Plan read: `rows/X5/plan.md` rev 3 at plans commit `690a2eb6`, through the review-2 remediation
table and `git diff 23eb3f0d 690a2eb6 -- rows/X5/plan.md`. Code read at cleverly-tmle `305c37ce`
(`tests/studies/evidence/inference.py`, `tests/studies/repeated_sizing.py`,
`tests/studies/evidence/registry.py`, `tests/studies/evidence/property_verdicts.py`,
`src/cleverly/fluctuation/iterative.py`, `src/cleverly/fluctuation/_score.py`,
`src/cleverly/methods.py`).

Counts: blocker 0, major 3, minor 4, nit 4.

Every review-2 finding is addressed, and the fixes hold where I checked them. The must-fail rule,
its own-SD unit and the 0.377 threshold match the harness. The q2+p2 cell is gone, and the C4
claim is withdrawn on computed grounds. The cost recount is right. The three new problems are all
in how section 5 reads its pilots. The gated r = 1/3 g_slow rungs fail the consistent bias rule
when they are piloted with the plan's own method. The IPSI loop needs many more passes than the
engine's default `max_iter = 20`, and the plan declares no `max_iter`. The consistent-cell rule is
applied to pilot point estimates without their Monte Carlo error, and the plan's own pilots already
miss it through noise. The "finite-n bias of 0.1 to 0.2 at the truth", which 5.1 uses as a reason,
does not reproduce on fresh draws.

## Scratch scripts

The scripts are in `rows/X5/scripts/review3/`. Each one imports the plan's scripts from
`../plan/`, so run them from their own folder with `/home/user/cleverly-tmle/.venv/bin/python`.
Outputs are kept beside them.

- `r3_family.py`: the pass probability of the consistent families at the plan's own pilot means
  (from `own*.txt`), not at the 0.05 and 0.10 offsets that 5.3 and 5.4 quote. It also pools the
  truth-cell offsets over the plan's two seeds.
- `r3_gslow_pilot.py <n> <t> [R] [seed]`: a wrapper of `ownsd.ipsi_est` at any n and any g error
  t. It prints the mean over own SD for each effect, P(equivalent) at R = 2,000, and the
  distribution of targeting passes. Its output is `r3_gslow_pilot.txt` (R = 1,000, seed 7).
- `r3_g1range.py`: the range of g_t over the continuous W support, and the largest t inside
  5/(√n log n).
- The plan's `ownsd.py`, re-run on fresh or longer seeds: `r3_truth_ipsi_seed1_R1000.txt`
  (`ownsd.py S ipsi "truth" 1000 1`) and `r3_truth_static_seed7_R1000.txt`
  (`ownsd.py S static "truth" 1000 7`).

## Re-checked numbers (no finding)

| item | command | output | verdict |
| --- | --- | --- | --- |
| harness anchors in 0 and 5 | read | `standardized_bias_verdict` at `inference.py:168`, `np.std(errors, ddof=1)` at 188, `equivalent`/`discriminated` at 154/159, `bias_equivalent_probability` 171, `bias_discriminated_probability` 198, `_newton_logistic` `fluctuation/iterative.py:1395`; `Margins()` default margin 0.25, level 0.99 (`registry.py:35-39`) | right |
| the bias rules and thresholds of 5.1 | `sizing3.py 105 162` | R=2000: `threshold P>=0.999: 0.377, P>=0.90: 0.336, largest b with P(equiv)>=0.999: 0.123`; R=1000: 0.429 / 0.372 / 0.071; P(equiv) R=2000 `b=0.05:1.00000 b=0.1:0.99998 b=0.15:0.97104` | reproduced. The interval is the Student interval of the mean error, with the margin scaled by the sample SD, so the normal formula is right to within a factor of √(1 + d²/2) on the SD of d̂. That is negligible at these d |
| family probabilities as quoted | same | `105 rows ... b=0.10 0.9981`, `162 rows ... b=0.10 0.9971` | reproduced as arithmetic; but see finding 3 for the offset at which they are quoted |
| P values in the 5.3 / 5.4 tables | Φ(√2000(\|b\| − 0.25) − 2.5758) by hand | e.g. static h2+b3 pilot 0.386 → 0.9999; IPSI S g2+b3 0.36 → 0.990, pilot 0.33 → 0.84; S0 g1+b4 0.365 / 0.367 → 0.994 / 0.996 | consistent with the tables to rounding |
| kinds against the pilots | `own3_*.txt` | every must-fail cell has prediction and pilot ≥ 0.377 on its named effect; readings below | consistent with 5.1 as written |
| static cost | arithmetic | 32 S + 18 S0 = 50 cells × 2,000 = 100,000; 16,000 + 5,250 + 2,000 + 2,000 + 4,000 → 129,250 × 1.5 s = 53.9 h | right |
| IPSI cost | arithmetic | S 4 + 8 + 17 = 29 cells, S0 2 + 4 + 10 = 16, 45 × 2,000 = 90,000; g_slow 5 rungs = 10,000 fits = 20,500 equivalents; total 134,500 × 2.5 s = 93.4 h | right |
| consistent family sizes | count | static 22 + 13 = 35 cells, 105 rows; IPSI 17 + 10 = 27 cells, 162 rows | right |
| "not robust in theory" pairs | 2.4 / 2.5 tables against the must-fail lists | static: only q+p lacks a must-fail cell; IPSI: g, g+h, g+r, g+q, g+b, q+p lack one, and g+p, q+b, h+b, r+b have one | matches 4.1, 5.3, 5.4 and OQ 13 |
| C4 withdrawal numbers | `gslow4.txt` | r=1/5 `n=512000 ... +0.348`, `n=2048000 ... +0.435`; r=1/3 max `+0.087`; `largest t inside the bound ... n=500: 0.85`; t = 1 at n = 2000 `0.084 SD` (`gslow3.txt`) | reproduced; the withdrawal is sound |
| ladder t values | arithmetic | 0.85 · 4^{−1/3} = 0.535, 16^{−1/3} → 0.337; 4^{−1/5} → 0.644, 16^{−1/5} → 0.488 | right |
| no-g-tilt control | `own_S_nogtilt.txt`, `nog3.txt` | pilot te[0.5] `+0.831`, limit `+0.714`; S0 `+0.863` / `+0.744` | reproduced |
| g1 range and variance factor | `r3_g1range.py` | t=1: E_W[g/g1 + (1 − g)/(1 − g1)] `2.251` | right (2.25); see nit 2 for the range |
| q2+p2 dropped, solver assertion | 2.3 step 3, 4.1, 5.3 | design test asserts every tilt score below 1e-10; q+p carried by pin plus q3+p1 reading | right |
| X66 part letters, dose routing | `docs/development/example-notebooks.md:331` | dose response names X66 part (l) | (m) is free and the routing is right |
| calibration rules | `property_verdicts.py:1230-1290` | the positive arm gates SE ratio and coverage only, with no bias rule | so the truth-cell offset (finding 3) does not touch the calibration family |

## Review-2 findings

| finding | status | evidence |
| --- | --- | --- |
| 1 (blocker) must-fail rule and SD unit | resolved | `bias_discriminated` and own SD throughout. Threshold 0.377 at R = 2,000 reproduced. The cells below it are readings. How the rule reads a noisy pilot is new finding 3 and minor 4 |
| 2 (blocker) q2+p2 diverged solve | resolved | backtracking solver, the score assertion, q2+p2 dropped, q+p an exact-law pin plus a reading |
| 3 (major) M10 witness | resolved, with a wording gap | the split and the pinned-coefficient form are right for ṽ. Minor 5 covers û at the perturbed M and the "ũ-based ū_j fit" |
| 4 (major) g_slow cannot measure C4 | resolved | the claim is withdrawn, the reason is computed and reproduced, and "constant" is qualified. The rungs that remain gated are new finding 1 |
| 5 (minor) IPSI q-error non-convergence | resolved | sentence deleted; full backtracking solves per pass; q2 is a consistent cell. The pass counts it now reports are new finding 2 |
| 6 (minor) g1 outside the truncation bound | resolved | κ = 1, and the population TMLE truncates. Nit 2 concerns the grid against the support |
| 7 (minor) with-tilt arm a pass | resolved | it is a reading in 5.4 |
| 8 (minor) cost and family probabilities | resolved | recount reproduced; the probabilities are stated, but at offsets the pilots do not support (finding 3) |
| 9 (minor) routing and ū wording | resolved | IMPLEMENTATION_GAP X5 and X66 part (m); "ū_j on û_j" |
| nits 1-3 | resolved | block-level figures, shared-draws sentence, power R |
| OQ 12, new OQ | resolved | the four conditions and OQ 13 are stated |

## New findings

### 1. major: the gated r = 1/3 g_slow rungs fail the consistent bias rule under the plan's own pilot method

Locators: 5.4 `g_slow` ladder ("The r = 1/3 rows gate on the coverage floor of 0.90 and on the
bias rule of a consistent cell"), 5.4 paragraph "The g pilots read a larger finite-n bias", 8 PR 2
step 3.

Evidence:

- The ladder table predicts every gated rung from the population limit in *efficient* SD (−0.040,
  +0.060, +0.081). The gate reads own SD, at |b| ≤ 0.123 for P(equivalent) ≥ 0.999. The plan
  saw the g1 pilot exceed its limit (te[2] +0.25 against +0.08). It still left the rungs gated,
  and deferred them to "the design test's engine pilot".
- The plan's own pilot estimator (`ownsd.ipsi_est`) on each rung, R = 1,000, seed 7
  (`r3_gslow_pilot.txt`):

  ```
  n=500  t=0.85  | ... te[2.0] +0.066 (P_eq@2000 1.000)                      truth n=500:  te[2.0] -0.067
  n=2000 t=0.535 | te[0.5] -0.177 (P_eq@2000 0.755) | ... te[2.0] +0.226 (P_eq@2000 0.067)   truth n=2000: te[2.0] +0.035
  n=8000 t=0.337 | te[0.5] -0.119 (P_eq@2000 0.999) | ... te[2.0] +0.157 (P_eq@2000 0.942)
  n=2000 t=1.0   | te[0.5] -0.285 (P_eq@2000 0.000) | ... te[2.0] +0.340 (P_eq@2000 0.000)
  ```

  The n = 2000 rung passes its bias gate with probability about 0.05 (0.755 × 0.067). The n = 8000
  rung passes with about 0.94. The g1 cell at t = 1 reads +0.34 on fresh draws, against a limit
  of +0.08 and the plan's pilot of +0.25.
- The gap between pilot and limit is large and not monotone in n (+0.07, +0.23, +0.16 at the
  three rungs). So "a second-order finite-n term of the tilted g" is a guess that nothing
  checks. The same gap could come from the pilot itself: in-sample 22-column pseudo-regressions
  interact with a 5-column g tilt, and the population grid does not model that. It could also
  come from a term the population computation misses. Either way, the limits of every g cell in
  5.4 (g1, g1+h1, g1+r1, g1+q1, g1+b1, g2+b3, the g+b check) are not reliable predictions of
  what the study will read.
- 5.1's consistent rule says that a cell that misses is "diagnosed before declaration ... and is
  not relabelled a reading". So, as written, the ladder blocks the declaration, and the plan
  gives no outcome for the case its own method predicts.

Remediation:

- Diagnose the gap before the declaration design is fixed. Run the g1 pilot at a fixed t over
  n ∈ {500, 2000, 8000} and say whether it shrinks like n^{−1/2} in own SD. Run it with the
  pseudo-regressions at their true values, to see whether the in-sample pseudo-regressions cause
  it.
- Then either make every g_slow rung a reading and keep only the coverage floor as the r = 1/3
  gate, or state a gate that the piloted rungs pass with P ≥ 0.999, with its numbers.
- State every IPSI g-cell prediction from the pilot as well as the limit, and say which one
  classifies the cell.

### 2. major: the IPSI loop needs far more passes than the engine's default `max_iter = 20`, and the plan declares none

Locators: 2.3 IPSI ("repeat until every score column passes ... or `max_iter` is reached"; "An
unconverged loop refuses the fit"), 3.2 (accepted `Targeting` settings), 5.4 (no `max_iter` for
any family), 3.8 (refusal at `max_iter`).

Evidence:

- `Targeting.max_iter` defaults to 20 (`src/cleverly/methods.py`, the `Targeting` docstring,
  "max_iter : int, default=20").
- The plan's own numbers: the population loop takes up to 218 passes for the g cells (2.3, A.2).
  The pilots record maximum passes of 64 (truth), 116 to 133 (g1, g1+b1), 220 to 377 (g1+q1,
  q1+p1, h1+b2), and 499 (unconverged) for the g+b check (`own3_S_ipsi.txt`,
  `own_S_ipsi_gbx.txt`).
- Distribution, from `r3_gslow_pilot.txt` (the pilot's rule is an absolute score below 1e-10,
  close to the relative rule because the covariates are O(1)):

  ```
  truth  n=2000: passes median 9  p90 14 max 167 share>20 0.031
  truth  n=500:  passes median 16 p90 33 max 213 share>20 0.303
  t=0.535 n=2000: median 15 p90 36 max 499 share>20 0.311 unconverged(500) 2
  t=1.0  n=2000: median 18 p90 44 max 415 share>20 0.452
  ```

  At the default, about 3% of correctly specified fits at n = 2000, and 30% to 60% of g-cell and
  n = 500 fits, would be refused as unconverged. The CDE study's `failure_bound` is 0.01
  (`canonical_cde_tmle.py`). The calibration, rate and ladder families would fail on refusals,
  not on the estimator.

Remediation:

- Declare the mediation IPSI `max_iter` (the engine default for this family, and the value the
  studies use), sized from the pass distribution of the engine pilot. Give the share of fits
  that stay unconverged at that value, below each study's failure bound.
- Add the pass distribution to the design test's pilot outputs.
- Say whether the default `Targeting()` of a user's IPSI mediation fit raises `max_iter`, or
  whether the refusal text tells the user to raise it.

### 3. major: the consistent-cell rule reads pilot point estimates without their Monte Carlo error, and its stated reason does not reproduce

Locators: 5 intro ("reclassifies any cell whose recomputed numbers cross a boundary"), 5.1 (R =
2,000 "for two measured reasons", the consistent rule "|pilot| ≤ 0.123", "every static
consistent cell is within 0.13 and every IPSI one within 0.16"), 5.3 and 5.4 family
probabilities.

Evidence:

- The rule needs each consistent cell's pilot mean at |b| ≤ 0.123. The plan's pilots run at
  R = 300 to 400, with a Monte Carlo SE of 0.05 to 0.058 in own SD. A cell with no bias at all
  then misses the rule on one effect with probability about 0.03, and a family of 35 or 27 cells
  × 3 or 6 effects is certain to trip it. The plan's own pilots already miss it: static h2 iie
  −0.128, IPSI b1 ie[2] −0.156 and q2 −0.145 (`own_S_static_c.txt`, `own_S_ipsi_all.txt`). The
  design test's engine pilot has no stated R, so the rule cannot be evaluated as written.
- Only 3 of the 27 IPSI consistent cells were piloted (S q2 and b1, S0 b4). The 5.4 entry
  "within 0.16" for all 17 S cells is an extrapolation.
- 5.1's first reason for R = 2,000 is "a finite-n bias of 0.1 to 0.2 own SD at the truth
  itself". It does not hold on fresh or longer draws:

  ```
  ownsd S ipsi truth seed 1 R=300  (plan):  ie[2.0] -0.183  de[2.0] +0.119
  ownsd S ipsi truth seed 1 R=1000:         ie[2.0] -0.112  de[2.0] +0.075
  ownsd S ipsi truth seed 2 R=600  (plan):  ie[2.0] -0.100  de[2.0] +0.111
  r3 truth n=2000 seed 7 R=1000:            ie[2.0] +0.002  de[2.0] +0.016 (all |b| <= 0.042)
  ownsd S static truth seed 7 R=1000:       ide +0.047 iie +0.005 ite +0.065   (plan: iie -0.108, -0.069)
  ```

  Pooled over the three seeds (2,600 draws), the IPSI ie[2] offset is about −0.065 ± 0.020 and
  the static iie offset about −0.04. The −0.18 and −0.11 that the plan reads are mostly noise on
  shared draws, which every consistent cell then "inherits" through common random numbers.
- With the plan's pilot means taken at face value (`r3_family.py`), the IPSI consistent family
  passes at R = 2,000 with probability 0.002. At the pooled offsets it passes with about 0.95.
  The quoted "0.997 at 0.10" is right arithmetic at an offset that no pilot isolates. The
  static family at its pilot means passes with 0.997.

Remediation:

- Give the engine pilot's R (at least 1,000 per cell, or a stated MC SE). Apply the consistent
  rule to an interval, not to a point: for example, flag a cell only when the 99% interval of
  its pilot bias excludes ±0.123, or when its pilot minus the truth cell's pilot on the same draws
  does. Declare that rule.
- Replace the first reason for R = 2,000 with the pooled offset (about 0.06), or drop it. The
  second reason (h2+b3) stands, and R = 2,000 is still the right choice.
- State each family's pass probability at the engine pilot's measured offsets, and size R from
  them if they exceed about 0.12.
- Reconcile "reclassifies any cell" (5 intro) with "is not relabelled a reading" (5.1): name
  which boundaries move a cell, and in which direction.

### 4. minor: the must-fail test reads the pilot mean as exact

Locators: 5.1 ("P(discriminated) ≥ 0.999 ... at both the prediction and the pilot mean").

Evidence: with an MC SE of 0.05, "P ≥ 0.999 at the pilot mean" is not P ≥ 0.999. Static h2+b3
(pilot 0.386) would discriminate with only 0.84 if its true value were 0.33, which is about one
SE away. Its nuisances are GLM learners, so the engine's own SD also gains learner estimation
variance, which the fixed-limit pilot leaves out (A.2). Only h2+b3 is marginal. It is not the only
carrier of h+b (h1+b2 is at 4.5), so no pair loses its control.

Remediation: use a lower confidence bound of the engine pilot (or the smaller of the prediction
and that bound) in the must-fail test, at the engine pilot's R.

### 5. minor: the M10 witness names an object at the perturbed M, and a fit that does not exist

Locators: 4.1 `test_mediation_crossfit.py`, 2.3 IPSI paragraph 1.

Evidence:

- The witness perturbs M on V_j and asserts that the "predictions" of û_j are bitwise
  unchanged. In IPSI, û_j(M, a, W) reads M. The fitted function is unchanged, but its values on
  V_j at the perturbed M_i change, so a correct engine fails the assertion as worded. Δv_j, Δs_j,
  q2_j and the initial ū_j are functions of (A, W) or W, and the assertion holds for them.
- The second assertion names "the ũ-based ū_j fits". 2.3 now says "ū_j on û_j; the tilt then
  uses ũ". The only ũ-based step is the pooled ū tilt, which reads every validation row by
  construction, and its coefficient is among those pinned. No fold-j fit on ũ exists to compare.
  The ū half of M10 is witnessed by the first assertion (the initial ū_j).

Remediation: compare the fold-j fitted functions on fixed inputs (the T_j rows, or the V_j rows
with M unperturbed), not at the perturbed V_j data. Drop "the ũ-based ū_j fits" from the second
assertion, or name the object.

### Nits

1. 5.1 defines the reading band as (0.12, 0.377), while the remediation says (0.123, 0.377).
   Readings have no gate, and several sit below 0.12 (IPSI g1+q1 +0.07, q1+p1 0.00), so the
   band's lower end has no effect. Drop the band or say that it is descriptive.
2. The g ranges come from quadrature nodes, not the support. On the continuous W support
   (`r3_g1range.py`): t = 1 gives g in [0.0832, 0.9734] (the plan says [0.087, 0.972]); the
   largest t inside the bound is 0.84 at n = 500 (the plan says 0.85, where g_t reaches 0.0356
   against 0.0360) and 1.30 at n = 2000 (the plan says 1.35). The undeclared g+b check at t = 1.35
   leaves the bound at the corners. None of this changes a kind.
3. 2.5 and 5.4 justify the ladder's t by "inside the truncation bound", but 2.3 Bounds says the
   IPSI estimator does not truncate g. Call it a positivity limit borrowed from the static bound.
   The C4 argument rests on saturation in any case, and that saturation was computed along the
   single direction 2W1W2. Say so.
4. 2.3 says that `_newton_logistic` compares log-likelihoods "with a relative slack in the same
   way" as the plan's solver. The engine's slack is 1e-11 relative (`_LINE_SEARCH_SLACK`,
   `iterative.py:187`), against 1e-15 in `pop.tilt`, and the engine has no score-lowering
   acceptance. Say "a looser relative slack". The 4.1 test of the g1+b1 cell is the right check.

## Open questions

None new. OQ 12 and 13 stand as answered in rev 3.

## Remediation (rev 4)

Rev 4 of `rows/X5/plan.md` (2026-11-29). New scripts and outputs are in `rows/X5/scripts/plan/`:
`gap_pilot.py` (truth and a g cell on the same draws at any n and t, with the pass distribution;
`gap_fit_*.txt`, `gap_oracle_*.txt`, `gap_n500.txt`, `gap_maxpass.txt`, `gap5_maxpass.txt`),
`ownsd.py` options `OWN_PSEUDO=oracle` (pseudo-regressions at their true values), `OWN_MAXPASS`
and `OWN_GK`, `consist4.py` (interval rule and pilot-bound rule), `family4.py` (family pass
probability against R; `family4_ipsi.txt`), `reptime.py`, `stall_q2.py` and `stall_q2b.py` (the
stalled q2 draws), `diag_g1b1_engine.py` and `g1b1_engine_solver.py` (the engine solver on the
g1+b1 b tilt), and `pop.py`'s `POP_TILT=engine` mode, which routes every tilt through the
engine's `_newton_logistic`. The R = 1,000 seed-21 pilots are `own4_*.txt` and `own5_*.txt`. The
review's scripts in `scripts/review3/` were re-run where their numbers are used (`r3_g1range.py`);
the review's seed-7 ladder and truth numbers are quoted as the review gives them.

| finding | decision | where | note |
| --- | --- | --- | --- |
| 1 (major) g_slow rungs fail their gate; the pilot-limit gap is unexplained | adopted | 2.5, 5 intro, 5.4 g-cell paragraph, tables and ladder, 5.6, A.3 | Diagnosed as the review asked. With the pseudo-regressions at their true values the g1 cell (t = 1) reads te[2] +0.06 at n = 2000 and +0.14 at n = 8000, the limit growing like √n; with the pilot's fitted cubic pseudo-regressions it reads +0.30/+0.32 (two seeds) and +0.44. At the r = 1/3 rung n = 8000, t = 0.337, oracle +0.076 against the limit +0.080, fitted +0.14. So the gap is the g+p product (the g tilt's columns are built from fitted ū and q2), which no limit gives. IPSI g-cell limits are now reference only; the pilot (and in the design test the engine pilot with the study's learners) classifies them. Every rung's bias is a reading; the r = 1/3 rungs gate only on the coverage floor (predicted 0.944 at bias 0.23 with a correct SE, P > 0.9999 at R = 2,000), a rung whose engine pilot misses the floor becomes a reading before declaration, and a declared rung that fails withdraws the contract's slow-g sentence and blocks nothing else. t0 is 0.84 (the continuous-support value), with the ladder and A.3 recomputed at 0.84 (`gslow4_t084.txt`). |
| 2 (major) IPSI loop needs more than `max_iter = 20`; none declared | adopted | 2.3, 3.2, 3.8, 4.1, 5.4 cost, 8 | Measured at a cap of 2,000 (R = 1,000 per cell): truth n = 2000 median 9, max 73; truth n = 500 median 16, max 318; g at t = 1, n = 2000 median 17, p99 136, max 1,251; g at t = 0.84, n = 500 median 22, p99 196, max 971; 2.5% to 59% of fits need more than 20 passes. The loop resolves a default `max_iter` to 2,000 (the survival DRTMLE precedent, `methods.py:2283`); an explicit value is honored; tol stays at the relative rule's 1e-10 and the inner `_newton_logistic` cap at 50. Refused-fit bound 0.01 per family; the declaration needs at most 0.005 per cell in the engine pilot. Measured: 0 of 4,000 unconverged in the gap runs, at most 2 and 1 of 1,000 (S0 p1, h1+p1) at 2,000 passes. The 3.8 refusal names the passes run and `Targeting(max_iter=...)`; a 4.1 witness checks that the cap is read. |
| 3 (major) consistent rule ignores pilot MC error; reason for R = 2,000 does not reproduce | adopted | 5 intro, 5.1, 5.3, 5.4 family and cost, 8 | All 27 IPSI consistent cells piloted at R = 1,000 on seed 21 with the truth cell on the same draws (`own4_S_ipsi_cons.txt`, `own4_S0_ipsi.txt`, q2 in `own5_S_ipsi_q2.txt`). The consistent rule now flags a cell only when the 99% interval of its pilot mean, or of its pilot minus the truth cell, lies wholly outside ±0.123; none of the pilots flags. A flag has stated outcomes: diagnosis, then R raised to (5.67/(0.25 − b_u))² when b_u < 0.25, or a reading with a contract note when b_u ≥ 0.25. The truth-offset reason is replaced: truth cells read at most 0.04 on seed 21 and about 0.06 pooled, as the review found. The family R is now sized from the pilot means at a family pass of 0.95: static stays at 2,000 (0.997, the review's number); IPSI moves to 4,400, because S h1+r1 reads ie[2] −0.185 ± 0.032 (q1+h1 −0.125, h1+p1 −0.118) and the family passes with only 0.63 at 2,000. The h2+b3 reason for the 2,000 floor stands. IPSI cost becomes 199,300 equivalents, 138 CPU-hours, budget 180. |
| 4 (minor) must-fail test reads the pilot mean as exact | adopted | 5.1, 5.3, 5.4 | The test uses the one-sided 95% lower bound of the pilot. The marginal static cells were re-piloted at R = 1,000: S h2+b3 iie +0.44, bound 0.39, P 0.9999, so it stays must fail; S0 h2+b3 bound 0.36 stays a reading. A must-fail cell whose engine bound falls below 0.377 becomes a reading, the only direction it moves. |
| 5 (minor) M10 witness at the perturbed M; a fit that does not exist | adopted | 2.3 IPSI paragraph 1, 4.1 `test_mediation_crossfit.py` | Comparisons evaluate fold j's fitted functions on fixed inputs (T_j rows and V_j rows at unperturbed values). "The ũ-based ū_j fits" is dropped; the ū tilt is pooled and the initial ū_j is in the first assertion. |
| nit 1 reading band | adopted | 5.1 | Band dropped: "Readings have no gate, so they have no lower bound." |
| nit 2 g ranges from nodes | adopted | 5.3, 5.4 ladder, 2.5, A.3 | Continuous-support values: g1 ∈ [0.083, 0.973]; t0 0.84 at n = 500 (g_t ∈ [0.111, 0.964]); the g+b check moved from t = 1.35 to 1.30 and re-piloted (te[2] +0.34, bound 0.29, a reading). |
| nit 3 truncation-bound wording; saturation along one direction | adopted | 2.5, 5.1, 5.4, OQ 12 | "A positivity limit borrowed from the static bound"; the saturation is stated as computed along 2 W1 W2 only. |
| nit 4 "the same way" line-search claim | adopted, then superseded by a measurement | 2.3, 4.1 | "Looser relative slack" was written first. Testing it found more: the plan's score-lowering acceptance diverges on two seed-21 q2 draws (coefficients near 1e11, a q-score stuck at 9.5e-3 for 500 passes), and without it the script's own line search stalls on g1+b1. The engine's `_newton_logistic` solves both captured tilts (6e-17, 4e-14), and the g1+b1 population loop converges in 20 passes through it. 2.3 now says the engine solver is used as it is, with no score-based acceptance; the pilots of the affected cells were rerun with it, and 4.1 tests both tilts. |
| additional (found while remediating) | adopted | 2.3, 5.4 | The q2 stall above made the S IPSI q2 pilot run for hours; the earlier R = 300 q2 pilot did not meet it. Pass counts of the gap runs are identical under the engine solver (`gap5_maxpass.txt`). |
