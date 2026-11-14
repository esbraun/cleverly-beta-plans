# Fix-16 study declaration: `known-mechanism-sample-weights`

PRIORITY: fix study. Declaration commit cleverly-tmle `26b53828` on `claude/project-thread-jl10mo`
(first declared at `3e18049a`; redeclared after `design-review.md`, every finding adopted, see
"Design review"). SW pilot rows for the original fits ran at `a081220` and reproduce bit for bit
at `3e18049a`; the LW block and the SW tilt-wrong fits ran at `26b53828`'s code. Declared
2026-11-14 from `plan.md` rev 2.1 section 7 as amended by section 12 items 1, 2 and 13. Python only, no comparator, `publication_policy="gated"`. Every number below is
computed in code and recomputed by the design test
`tests/unit/test_known_sample_weights_design.py` (51 tests, about 25 s) from the law module and
the committed pilot summary `tests/studies/known_sample_weights_pilot.csv`.

| file (cleverly-tmle) | role |
| --- | --- |
| `tests/studies/canonical_known_sample_weights.py` | record (not in `registered()` until the run lands), primary phase |
| `tests/studies/known_sample_weights_properties.py` | cells, rules, derived controls, smoke gate (`smoke` CLI) |
| `tests/studies/known_sample_weights_law.py` | laws SW and LW, learners, fits, truths, exact-law control limits, curve SDs |
| `tests/studies/known_sample_weights_pilot.py` (+ `_pilot.csv`) | 8,000-draw pilot per block, summary, sizing functions |
| `tests/canonical/known_sample_weights/regenerate.py` | declared run form; docstring carries the red-cell reading, sizes, budget |
| `tests/unit/test_method_evidence.py` (`UNCOMMITTED_MODULES`), `tests/canonical/property_differential.py` (`SYNTHETIC_MODULES`), `tests/canonical/clause-bindings.csv` (9 rows) | declaration entries |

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

Scope (review m3): w does not read A2, so LW witnesses a node-one tilt only. An error in how the
node-two factor composes would show here only through the SE ratio; the fast tier's W10 unit
tests cover node two. Adding an A2 term to w would also tilt L1 | L0, A1 (the weight's
conditional mean given L1 depends on L1 through A2), which loses the closed-form truth, so the
scope is stated rather than widened. The LW fits cross-fit in five folds with declared
`q_bounds=(-25, 25)` and `g_bounds=(1e-4, 1.0)` (review M3, n4; see below).

| quantity | value | check |
| --- | --- | --- |
| contrast under P_w (longhand g-formula, E_w[L0] = 0.53996) | 1.769979 | weighted MC with nested L1 draws, 2 x 10^6 rows |
| contrast of the rows as drawn | 1.5 | guard: tilt moves it by > 0.05 |
| Kish ESS / n | 0.627 (pilot 0.628) | >= 0.5 |
| exact SD of the weighted curve, times root n | 4.1765 | 4 x 10^6-draw fixed-seed MC; sizes the noise arm |
| P(\|Y\| > 25) | < 5.2e-39 (χ²₃ tail via \|Y\| <= 1.3\|L0\| + 1.5 + 0.6\|η\| + \|ε\|) | bound < 1e-30; max \|Y\| over 10^6 draws < 15 |
| smallest cumulative node product per follower | declared about 0.007, tilted about 0.0009 over 3.2 x 10^7 rows | > 3 x 1e-4 on 4 x 10^6 rows: `g_bounds` never bind |

## Cells

All replications draw from `stream_seed(STUDY, "property_sample", <label>, r)`, one stream per
label, and every cell of a label reads the same draw. That is the paired design of
`docs/development/method-benchmarking.md` lines 409-411 ("fixed shared seeds so methods see
identical draws and paired controls merge by replication index"), which each control's paired
difference needs (review m4; the conflicting "distinct seeds" line in `guide/studies.md` is
raised with its owner in progress). Record seeds 20261641 / 20261642, pilot seed 2026111431,
curve-SD seed 2026111416: none used by a registered study (tested).

Every one of the 26 property cells is gated.

| family / cell | role | fit | n | R | rule |
| --- | --- | --- | --- | --- | --- |
| `interval_calibration/sw_n{1000,4000,16000}__correctly_specified` | positive | `sample_correct`: `"sample"`, correct logistic Q on (A, W1, A W1, W1^2, W2), main-terms logistic tilt on (W1, W2), 5-fold cross-fit, `g_bounds` (0.01, 0.99) | 1,000 / 4,000 / 16,000 | 4,000 | SE-ratio 99% interval in [0.93, 1.07] and coverage interval in [0.92, 0.98] |
| `interval_calibration/lw_n4000__correctly_specified` | positive | `ltmle_sample`: LTMLE `"sample"`, WLS node regressions, main-terms logistic tilt per node, 5-fold cross-fit, `q_bounds` (-25, 25) | 4,000 | 4,000 | same |
| `interval_calibration/<label>__{shrunken_se_control,noise_control}` | derived controls | SE x 0.70; one exact curve SD of noise | as parent | 4,000 | SE-ratio interval wholly below 0.93 |
| `sample_bias/<4 labels>` | positive | the same fits | | 4,000 | 99% interval of the standardized bias inside ±0.25 |
| `target_reading_control/sw_n{1000,4000,16000}` | control | `target_main`: `"target"` (divides by g0), main-terms Q (A, W1, W2) | 1,000 / 4,000 / 16,000 | 4,000 | 99% bias interval wholly beyond ±0.25 SD |
| `target_reading_control/lw_n4000` | control | `ltmle_target_flat`: `"target"`, `DeclaredOnly` treatment learner, intercept-only node-one (pseudo) regression | 4,000 | 4,000 | same |
| `sample_misspecified/sw_n{...}` | positive (bias; calibration published, ungated) | `sample_main`: `"sample"`, main-terms Q | | 4,000 | bias inside ±0.25 SD |
| `sample_misspecified/lw_n4000` | positive (same) | `ltmle_sample_flat`: `"sample"`, intercept-only node-one regression | 4,000 | 4,000 | same |
| `tilt_misspecified/sw_n4000` | positive (same) | `tilt_wrong`: `"sample"`, correct Q, tilt classifier on W2 only (drops W1) | 4,000 | 4,000 | bias inside ±0.25 SD |
| `both_misspecified/sw_n4000` | control (same) | `both_wrong`: `"sample"`, main-terms Q, W2-only tilt | 4,000 | 4,000 | bias wholly beyond ±0.25 SD |
| primary `SW` (ate, ey1, ey0) | gated (performance tests) | `sample_correct` | 4,000 | 2,000 | bias in 0.25 SD, coverage lower bound >= 0.90, SE ratio in [0.8, 1.2] |

`sample_misspecified` is the study's **direct witness of the tilt** (review M1): with the
outcome regression wrong, only a correct tilted mechanism removes the bias, so a reverted tilt
or a partial defect (for example v = w instead of w / g0) shows there as bias. The paired
difference on its control is its explanation. Gating its bias is well posed here: the tilt
classifier is parametric and correct, so the remainder (g_w - ĝ_w)(Q - Q̂) is linear in
ĝ_w - g_w, mean zero to first order, and adds variance but no bias (plan review B1's √n r_n
concern is for a data-adaptive weight learner). Its SE ratio runs above 1 (D* omits the term
for estimating ĝ), so calibration stays ungated. `tilt_misspecified` witnesses the other half of
`docs/user-guide/data-design.md`'s "either the outcome model or the treatment learner" claim
(review m1), and `both_misspecified` shows its wrong tilt sits on a term that matters.

Each control row publishes `exact_bias` and `paired_difference_over_sd` (control minus its
partner on the same draws, over the control's SD; partner = the `sample_misspecified` cell of the
label): the explanation of the control (review m5), no gate. Every bias row also publishes its
SE ratio and coverage, ungated.

## Controls and their failure reading

| control | exact-law bias | how | pilot bias | SD units at n | power at R = 4,000 |
| --- | --- | --- | --- | --- | --- |
| `target_reading_control/sw_n*` | -0.033047 | population targeting step on P_w dividing by g0 (`control_limit`) | -0.03289 / -0.03296 / -0.03312 | -1.00 / -1.98 / -3.99 | 1.0 to six places |
| `target_reading_control/lw_n4000` | +0.455021 | closed form (`lw_control_limit`): the intercept-only node-one fit plus an intercept fluctuation is a Hajek mean of Q2 with weight w / g1, whose limit is E[w(L0, a) Q1(L0, a, a)] / E[w(L0, a)], i.e. Q1 at L0 ~ N(c_a, 1), c_1 = 0.65, c_0 = 0.15; 2 x 10^6-draw MC Hajek check (the "sample" weight w / g1w gives the truth) | +0.45486 | +6.76 | 1.0 |
| `both_misspecified/sw_n4000` | -0.034797 | targeting step with the population W2-only tilt (constant r~ = P_v(A = 1) = 0.6457, `both_wrong_limit`) | -0.03462 | -2.05 | 1.0 |

Failure reading: a control's 99% bias interval lies wholly outside ±0.25 SD. A control that
fails to fail is a design bug or defect suspect (the fit did not divide by what it should or did
not use the declared learner), diagnosed with the exact limit. Derived calibration controls:
pass probability > 0.9999 each at R = 4,000. Each partner removes the whole control bias on the
same draws (paired difference -1.01, -2.00, -3.98 SD on SW; +6.81 SD on LW; -2.07 SD for both
wrong).

## Pilot (8,000 draws per block, `PILOT_SEED`)

| cell | SE ratio | coverage | bias / SD | SE-ratio spread | s per fit |
| --- | --- | --- | --- | --- | --- |
| SW n = 1,000 `sample_correct` | 1.0120 | 0.9489 | 0.001 | 0.722 | 0.018 |
| SW n = 4,000 `sample_correct` | 0.9947 | 0.9470 | 0.003 | 0.710 | 0.030 |
| SW n = 16,000 `sample_correct` | 0.9947 | 0.9490 | -0.010 | 0.725 | 0.074 |
| LW n = 4,000 `ltmle_sample` (5 folds) | 0.9981 | 0.9496 | -0.010 | 0.748 | 0.071 |
| SW `sample_main` n = 1,000 / 4,000 / 16,000 | 1.024 / 1.013 / 1.012 | 0.954 / 0.953 / 0.951 | 0.004 / 0.014 / -0.008 | | |
| LW `ltmle_sample_flat` | 1.202 | 0.985 | -0.051 | 1.150 | 0.070 |
| SW n = 4,000 `tilt_wrong` | 0.929 | 0.930 | -0.009 | 0.709 | 0.028 |
| SW n = 4,000 `both_wrong` | 0.929 | 0.404 | -2.05 | | 0.026 |
| SW `target_main` n = 1,000 / 4,000 / 16,000 | 0.920 / 0.910 / 0.910 | 0.791 / 0.417 / 0.014 | -1.00 / -1.98 / -3.99 | | |
| LW `ltmle_target_flat` | 1.026 | 0.000 | +6.76 | | 0.053 |

The LW timings ran with four jobs on four cores, so they run a little high. Kurtosis 3.00 to
3.10 and SE CV 0.012 to 0.096 for the calibration cells (in the committed CSV).
`tilt_wrong`'s SE ratio of 0.93 illustrates that the shipped interval needs both nuisances
right; it is not gated.
The SE-ratio spread is the per-draw SD of the first-order influence on the log SE ratio; it carries
the kurtosis, the SE spread and their covariance (0.707 for normal estimates with an exact SE).
A side check of the primary's arm means at n = 4,000 (2,000 draws): ey1 bias -0.028 SD, SE ratio
0.980, coverage 0.946; ey0 -0.008 SD, 1.003, 0.950.

## R and pass probabilities

Rule (guide "Sizing", plan 12 item 1): the smallest common multiple of 400 at which the product
over the 26 gated cells of each cell's pass probability is at least 0.95, each cell read at its
measured SE ratio, coverage, bias and SE-ratio spread and averaged over the pilot's own noise
(predictive). The SE half is now on the log scale (review m2): log ρ̂ ~ N(log ρ, s²/R) with s the
measured spread, and the interval is ρ̂ exp(±z s/√R), so its width scales with the estimated
ratio; the predictive average draws log ρ about the pilot's. The coverage half is the exact
binomial sum over the counts whose Clopper-Pearson interval lies in the band.

| R | plug-in family | predictive family |
| --- | --- | --- |
| 2,800 | 0.897 | 0.813 |
| 3,200 | 0.949 | 0.887 |
| 3,600 | 0.975 | 0.930 |
| **4,000** | **0.988** | **0.956** |

Declared: R = 4,000 for every property cell; primary 2,000 (bias x coverage-floor pass > 0.99).
Calibration cells at R = 4,000 (plug-in / predictive): SW n = 1,000 0.989 / 0.970 (binds),
n = 4,000 0.9996 / 0.9965, n = 16,000 0.9994 / 0.9953, LW 0.9992 / 0.9938. Every bias positive
and control passes with probability 1.0 to four places (the LW outcome-wrong positive at -0.051
SD included).

## Red-cell reading (declared before any run)

Designed chance of at least one red gated row: 0.044 (predictive), 0.012 (plug-in).

- A red calibration positive at any size, on either law, is a finite-sample red only when the 99%
  interval of its SE ratio contains 1, its coverage interval contains 0.95 and the diagnosis finds
  no defect; it then goes to `reporting` with an owner row in the roadmap's Red-cell owners table.
  Any other red calibration positive is a defect suspect: it blocks the merge and goes to
  remediation; a re-run happens only under a fresh declaration. A shortfall at n = 1,000 follows
  the same rule; it is never answered by a larger size or more replications.
- A derived control that does not leave the band: a study red; the claim it guards is withheld
  until repaired under a fresh declaration.
- A red `sample_bias` positive: defect suspect, blocks the merge.
- A red `sample_misspecified` positive: defect suspect in the tilt route, blocks the merge.
- A red `tilt_misspecified` positive: defect suspect in the `"sample"` route's double
  robustness (its use of the outcome regression), blocks the merge.
- A control (`target_reading_control`, `both_misspecified`) that fails to fail: design bug or
  defect suspect, diagnosed against the exact limit, fixed under a fresh declaration.
- A red primary row reads as a calibration positive.
- The controls' extra columns and the bias cells' SE ratio and coverage turn nothing red.
- No count, law, learner, margin or seed moves after a verdict; no re-run buys a pass. The design
  test's `test_no_gated_cell_reads_an_inadmissible_red` applies this mechanically once the tables
  are committed.

## Smoke gate (read by code)

`python -m tests.studies.known_sample_weights_properties smoke --draws 2` fits two draws of every
stream and exits non-zero on any finding: a cell without its rows, a non-finite estimate or SE, a
point `"sample"` fit whose `treatment_mechanism` is not `"estimated"`, a point `"target"` fit not
`"known"`, an LTMLE `"sample"` fit that records a known factor, or an LTMLE `"target"` fit that
does not record both (A1, A2). It passed at declaration, and the design test runs it
at one draw. The primary-phase smoke (`regenerate.py --replicates 4`) ran to the expected
performance-gate failure at 4 replicates.

## Budget

Pilot mean seconds per fit: 0.015 to 0.074 (point), 0.053 to 0.071 (LTMLE). Declared run: 0.65
CPU-h of fits (design test pins it; the smoke's single-process timings give 0.59), about 1.3 CPU-h
with the harness; about 30 to 45 min wall at 4 jobs.
Plan 12 item 13 allowed under 5 CPU-h for the point cells.

## Where the plan proved wrong or was refined

1. **R.** Review M5's "about 2,800 per cell for four cells" assumed perfect calibration and four
   cells. With 19 gated cells, measured spreads and the pilot noise priced in, the rule gives
   4,000 (2,800 reads 0.83 predictive).
2. **LW cross-fit (revised after review M3).** A cross-fitted LTMLE of a continuous outcome
   refuses without a declared `q_bounds`. The first declaration fitted LW in sample for that
   reason; the redeclaration cross-fits in five folds with `q_bounds=(-25, 25)`, which no draw
   reaches (P(|Y| > 25) < 1e-30), so the estimand is unchanged and the fold-restricted tilt fits
   (plan 12.11) are covered by a study. The `"target"` LTMLE then refused a declared cumulative
   product below the old lower `g_bounds` 0.01 on rare draws, so the LW `g_bounds` moved to
   (1e-4, 1.0), which never binds for either reading.
3. **Tilt classifier design.** Plan 7 named a main-terms logistic on W1; the cells fit it on the
   full adjustment set (W1, W2), which the route passes (12 item 10) and which is also correct
   (the W2 coefficient is 0).
4. **Misspecified-outcome cell gated.** Plan 7 expected the misspecified `"sample"` cell to show
   its bias "shrinking against the control's"; on SW it is unbiased at every n, because the tilt
   classifier is correct. Review M1 made it a gated bias positive (the direct witness of the
   tilt), with an LW counterpart (M2).
5. **Control also gated at n = 1,000** (-1.0 SD, power 1.0), and derived calibration controls
   were added (method-benchmarking: calibration needs a deliberately invalid arm).
6. **Budget.** Rev 2's 15 to 30 CPU-h and rev 2.1's under 5 CPU-h are both far above the measured
   0.65 CPU-h of fits.

## Design review (`design-review.md`), adopted in `26b53828`

| finding | change |
| --- | --- |
| M1 | `sample_misspecified/sw_n*` gated bias positives; calibration published ungated; clause binding `bias equivalent`; red reading: defect suspect in the tilt route |
| M2 | `target_reading_control/lw_n4000` (intercept-only node-one regression, exact limit +0.455021) and gated `sample_misspecified/lw_n4000` |
| M3 | LW five-fold cross-fit, `q_bounds` (-25, 25) with the tail guard; LW pilot rerun (8,000 draws); R recomputed |
| m1 | `tilt_misspecified/sw_n4000` positive and `both_misspecified/sw_n4000` control (exact limit -0.034797) |
| m2 | log-scale SE half in `se_half_pass` and its predictive average |
| m3 | node-one scope stated (Laws, LW) |
| m4 | shared draws recorded as the paired design (Cells) |
| m5 to m7, n1 to n3 | runner brief: `timeout ... tail -f` keepalive, `EXIT=` status line, checkpoint path and lost-checkpoint relaunch, logs under `~/ksw-logs/`, own-session trailers, gated-row report filter, relaunch wording |
| n4 | LW `g_bounds` changed anyway to (1e-4, 1.0), for the refusal above |
