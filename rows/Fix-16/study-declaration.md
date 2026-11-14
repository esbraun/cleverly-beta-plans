# Fix-16 study declaration: `known-mechanism-sample-weights`

PRIORITY: fix study. Declaration commit cleverly-tmle `3e18049a` on `claude/project-thread-jl10mo`
(pilot run at `a081220`; `b4ddef4` changed diagnostics only, and pilot draws reproduce bit for bit
at `3e18049a`). Declared 2026-11-14 from `plan.md` rev 2.1 section 7 as amended by section 12
items 1, 2 and 13. Python only, no comparator, `publication_policy="gated"`. Every number below is
computed in code and recomputed by the design test
`tests/unit/test_known_sample_weights_design.py` (42 tests, about 20 s) from the law module and
the committed pilot summary `tests/studies/known_sample_weights_pilot.csv`.

| file (cleverly-tmle) | role |
| --- | --- |
| `tests/studies/canonical_known_sample_weights.py` | record (not in `registered()` until the run lands), primary phase |
| `tests/studies/known_sample_weights_properties.py` | cells, rules, derived controls, smoke gate (`smoke` CLI) |
| `tests/studies/known_sample_weights_law.py` | laws SW and LW, learners, fits, truths, exact-law control limit, curve SDs |
| `tests/studies/known_sample_weights_pilot.py` (+ `_pilot.csv`) | 8,000-draw pilot per block, summary, sizing functions |
| `tests/canonical/known_sample_weights/regenerate.py` | declared run form; docstring carries the red-cell reading, sizes, budget |
| `tests/unit/test_method_evidence.py` (`UNCOMMITTED_MODULES`), `tests/canonical/property_differential.py` (`SYNTHETIC_MODULES`), `tests/canonical/clause-bindings.csv` (6 rows) | declaration entries |

## Laws

**SW** (point; the weight reads (A, W) only, so the tilted ATE keeps its causal reading).
W1 ~ N(0, 1), W2 ~ Bern(0.5); g0(1 | W) = 0.3 + 0.4 W2, declared by column;
Y ~ Bern(expit(-1 + A + W1 + 1.5 A W1 - W1^2/2 + 0.5 W2)); w = exp(0.4 A + 0.5 A W1 + 0.15 W1).
Then m = w and r(1 | W) = expit(0.4 + 0.5 W1).

| quantity | value | check in the design test |
| --- | --- | --- |
| Psi(P_w), ATE | 0.330353 | Q_w form = Q_0 form to 1e-14; 10^7-draw MC within 5 MC SE |
| unweighted ATE | 0.234120 | guard: truth - unweighted > 0.05 |
| Y-reading variant w (1 + Y) | Q_w form 0.2863, Q_0 form 0.3649 | guard: the two forms differ by > 0.05 (review m6) |
| Kish ESS / n | 0.654 (pilot 0.654 to 0.656) | quadrature and pilot |
| exact SD of the curve (w / w-bar) D*(Q0, g_w), times root n | 1.072893 | sizes the noise arm |
| g_w range | inside (0.01, 0.99) on all mass to 1e-6 | `g_bounds` never bind |

**LW** (longitudinal, plan 12 item 2). L0 ~ N(0, 1); A1 ~ Bern(expit(0.4 L0)), declared;
L1 ~ N(0.5 L0 + 0.5 A1, 1); A2 ~ Bern(expit(-0.2 + 0.6 L1)), declared;
Y = 0.5 L0 + 0.4 A1 + 0.5 A1 L0 + 0.6 L1 + 0.5 A2 + 0.3 A1 A2 + N(0, 1);
w = exp(0.4 A1 + 0.5 A1 L0 + 0.15 L0). The first node is tilted (r1 = expit(0.4 + 0.5 L0)), the
second is not (r2 = 1/2), and P_w(L0) ∝ φ(L0) E[w | L0]. Every node regression is linear within
the followers and every tilt classifier is a correct main-terms logistic. Regimens always/never,
contrast `ate_regimen[always vs never]`.

| quantity | value | check |
| --- | --- | --- |
| contrast under P_w (longhand g-formula, E_w[L0] = 0.53996) | 1.769979 | weighted MC with nested L1 draws, 2 x 10^6 rows |
| contrast of the rows as drawn | 1.5 | guard: tilt moves it by > 0.05 |
| Kish ESS / n | 0.627 (pilot 0.628) | >= 0.5 |
| exact SD of the weighted curve, times root n | 4.1765 | 4 x 10^6-draw fixed-seed MC; sizes the noise arm |

## Cells

All replications draw from `stream_seed(STUDY, "property_sample", <label>, r)`, one stream per
label; the gated cell, the control and the reporting cell of one point size share each draw.
Record seeds 20261641 / 20261642, pilot seed 2026111431, curve-SD seed 2026111416: none used by
a registered study (tested).

| family / cell | role | fit | n | R | rule |
| --- | --- | --- | --- | --- | --- |
| `interval_calibration/sw_n{1000,4000,16000}__correctly_specified` | positive (gated) | `"sample"`, correct logistic Q on (A, W1, A W1, W1^2, W2), main-terms logistic tilt on (W1, W2), 5-fold cross-fit, `g_bounds` (0.01, 0.99) | 1,000 / 4,000 / 16,000 | 4,000 | SE-ratio 99% interval in [0.93, 1.07] and coverage interval in [0.92, 0.98] |
| `interval_calibration/lw_n4000__correctly_specified` | positive (gated) | LTMLE `"sample"`, WLS node regressions, main-terms logistic tilt per node, in sample (`n_folds=1`) | 4,000 | 4,000 | same |
| `interval_calibration/<label>__{shrunken_se_control,noise_control}` | derived controls (gated) | SE x 0.70; one exact curve SD of noise | as parent | 4,000 | SE-ratio interval wholly below 0.93 |
| `sample_bias/<4 labels>` | positive (gated) | the same fits | | 4,000 | 99% interval of the standardized bias inside ±0.25 |
| `target_reading_control/sw_n{1000,4000,16000}` | control (gated) | `"target"` (divides by g0), main-terms Q (A, W1, W2) | 1,000 / 4,000 / 16,000 | 4,000 | 99% bias interval wholly beyond ±0.25 SD |
| `sample_misspecified/sw_n{...}` | reported | `"sample"`, main-terms Q | | 4,000 | none |
| primary `SW` (ate, ey1, ey0) | gated (performance tests) | `sample_correct` | 4,000 | 2,000 | bias in 0.25 SD, coverage lower bound >= 0.90, SE ratio in [0.8, 1.2] |

The ladder is n = 1,000, 4,000, 16,000 on law SW. Each control row also publishes `exact_bias`
(-0.033047) and `paired_difference_over_sd` (control minus reporting cell on the same draws, over
the control's SD): the explanation of the control (review m5), no gate.

## Controls and their failure reading

- `target_reading_control`: the old reading's exact-law bias by the population targeting step on
  P_w (`control_limit`) is -0.033047 at every n, which is -1.00, -1.98 and -3.99 pilot SDs at n =
  1,000, 4,000 and 16,000 (pilot biases -0.03289, -0.03296, -0.03312). Power at R = 4,000 with the
  pilot SD's 99% upper limit: 1.0 to six places at every n (plan asked >= 0.9 at 4,000 and 16,000).
  Failure reading: the control's 99% bias interval lies wholly outside ±0.25 SD. A control that
  fails to fail is a design bug or defect suspect (the fit did not divide by the declaration or did
  not use the declared learner), diagnosed with the exact limit.
- Derived calibration controls: pass probability > 0.9999 each at R = 4,000.
- The reporting cell (`sample_misspecified`) is unbiased on SW (standardized bias 0.004, 0.014,
  -0.008): with the tilt classifier correct, the `"sample"` fit is consistent whatever the outcome
  regression, so the paired difference equals the whole control bias (-1.01, -2.00, -3.98 SD). Its
  SE ratio is 1.024, 1.013, 1.012.

## Pilot (8,000 draws per block, `PILOT_SEED`)

| cell | SE ratio | coverage | bias / SD | kurtosis | SE CV | SE-ratio spread | s per fit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SW n = 1,000 gated | 1.0120 | 0.9489 | 0.001 | 3.06 | 0.051 | 0.722 | 0.018 |
| SW n = 4,000 gated | 0.9947 | 0.9470 | 0.003 | 3.01 | 0.024 | 0.710 | 0.030 |
| SW n = 16,000 gated | 0.9947 | 0.9490 | -0.010 | 3.10 | 0.012 | 0.725 | 0.074 |
| LW n = 4,000 gated | 1.0018 | 0.9471 | -0.012 | 3.02 | 0.096 | 0.711 | 0.047 |
| SW controls n = 1,000 / 4,000 / 16,000 | 0.920 / 0.910 / 0.910 | 0.791 / 0.417 / 0.014 | -1.00 / -1.98 / -3.99 | | | | |

The SE-ratio spread is the per-draw SD of the first-order influence on the log SE ratio; it carries
the kurtosis, the SE spread and their covariance (0.707 for normal estimates with an exact SE).
A side check of the primary's arm means at n = 4,000 (2,000 draws): ey1 bias -0.028 SD, SE ratio
0.980, coverage 0.946; ey0 -0.008 SD, 1.003, 0.950.

## R and pass probabilities

Rule (guide "Sizing", plan 12 item 1): the smallest common multiple of 400 at which the product
over the 19 gated cells of each cell's pass probability is at least 0.95, each cell read at its
measured SE ratio, coverage, bias and SE-ratio spread and averaged over the pilot's own noise
(predictive). The SE half uses the measured spread in place of the normal 1/sqrt(2); the coverage
half is the exact binomial sum over the counts whose Clopper-Pearson interval lies in the band.

| R | plug-in family | predictive family | binding cell, SW n = 1,000 calibration (plug-in / predictive) |
| --- | --- | --- | --- |
| 2,800 | 0.910 | 0.829 | 0.947 / 0.914 |
| 3,200 | 0.958 | 0.898 | 0.972 / 0.944 |
| 3,600 | 0.980 | 0.939 | 0.986 / 0.963 |
| **4,000** | **0.991** | **0.962** | **0.993 / 0.975** |

Declared: R = 4,000 for every property cell; primary 2,000 (bias x coverage-floor pass > 0.99).
Every calibration cell passes with probability >= 0.993 plug-in and >= 0.975 predictive at
R = 4,000. Bias positives and
controls pass with probability 1.0 to four places.

## Red-cell reading (declared before any run)

Designed chance of at least one red gated row: 0.038 (predictive), 0.009 (plug-in).

- A red calibration positive at any size, on either law, is a finite-sample red only when the 99%
  interval of its SE ratio contains 1, its coverage interval contains 0.95 and the diagnosis finds
  no defect; it then goes to `reporting` with an owner row in the roadmap's Red-cell owners table.
  Any other red calibration positive is a defect suspect: it blocks the merge and goes to
  remediation; a re-run happens only under a fresh declaration. A shortfall at n = 1,000 follows
  the same rule; it is never answered by a larger size or more replications.
- A derived control that does not leave the band: a study red; the claim it guards is withheld
  until repaired under a fresh declaration.
- A red `sample_bias` positive: defect suspect, blocks the merge.
- A `target_reading_control` that fails to fail: design bug or defect suspect, diagnosed against
  the exact limit, fixed under a fresh declaration.
- A red primary row reads as a calibration positive.
- `sample_misspecified` rows and the control's extra columns turn nothing red.
- No count, law, learner, margin or seed moves after a verdict; no re-run buys a pass. The design
  test's `test_no_gated_cell_reads_an_inadmissible_red` applies this mechanically once the tables
  are committed.

## Smoke gate (read by code)

`python -m tests.studies.known_sample_weights_properties smoke --draws 2` fits two draws of every
stream and exits non-zero on any finding: a cell without its rows, a non-finite estimate or SE, a
`"sample"` fit whose `treatment_mechanism` is not `"estimated"`, a `"target"` fit not `"known"`,
or an LTMLE fit that records a known factor. It passed at declaration, and the design test runs it
at one draw. The primary-phase smoke (`regenerate.py --replicates 4`) ran to the expected
performance-gate failure at 4 replicates.

## Budget

Pilot mean seconds per fit: 0.015 to 0.074 (point), 0.047 (LTMLE). Declared run: 0.43 CPU-h of
fits (design test pins it), about 1 CPU-h with the harness; about 20 to 30 min wall at 4 jobs.
Plan 12 item 13 allowed under 5 CPU-h for the point cells.

## Where the plan proved wrong or was refined

1. **R.** Review M5's "about 2,800 per cell for four cells" assumed perfect calibration and four
   cells. With 19 gated cells, measured spreads and the pilot noise priced in, the rule gives
   4,000 (2,800 reads 0.83 predictive).
2. **LW in sample.** A cross-fitted LTMLE of a continuous outcome refuses without a declared
   `q_bounds`, and a normal outcome has no known support, so the LW cell fits in sample
   (`n_folds=1`) with parametric learners. The point cells keep the five-fold cross-fit.
3. **Tilt classifier design.** Plan 7 named a main-terms logistic on W1; the cells fit it on the
   full adjustment set (W1, W2), which the route passes (12 item 10) and which is also correct
   (the W2 coefficient is 0).
4. **Reporting cell.** Plan 7 expected the misspecified `"sample"` cell to show its bias
   "shrinking against the control's"; on SW it is unbiased at every n, because the tilt
   classifier is correct (the point is consistent if either nuisance is). It still shows the
   control's bias is the reading, not the outcome learner.
5. **Control also gated at n = 1,000** (-1.0 SD, power 1.0), and derived calibration controls
   were added (method-benchmarking: calibration needs a deliberately invalid arm).
6. **Budget.** Rev 2's 15 to 30 CPU-h and rev 2.1's under 5 CPU-h are both far above the measured
   0.43 CPU-h of fits.
