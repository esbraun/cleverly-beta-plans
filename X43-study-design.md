# X43 study design: `categorical-incremental`

Status: both families are designed, piloted and sized, and the pre-queue design review
(`reviews/x43/X43-study-design-review.md`, fix then queue) is remediated
(`reviews/x43/X43-study-design-remediation.md`). The code is on the worktree branch `x43-study`,
which is not pushed. That branch merges origin/main at 7473aad8 (#354) and the X43 branch at
d2054bd7. The study is not registered: registration waits for the artifacts (the X14/X19
precedent). The support rows (T35.*, G39.*) and their cases stay `PENDING_*` until then.

## Laws (exact, finite sums; `tests/discrete_law_categorical_ipsi_{point,longitudinal}.py`)

| law | shape | key numbers |
| --- | --- | --- |
| P | W in 4 values (0.30, 0.25, 0.25, 0.20), A in {a, b, c}, Y = mu(A, W) + N(0, 1); g in [0.10, 0.70] | ate T_a = -0.812380, EIF SD 0.9468; ate T_b = 0.721705, SD 1.0053; mechanism share 0.6235 (T_a), 0.6477 (T_b) |
| P0 | mu replaced by its row mean (sharp null) | every tilt mean equal; contrast 0 |
| Pw | mu = row mean + 0.033 (mu - row mean) | ate T_a = -0.026809; exact power 0.8724 at n = 4,000 |
| L | W binary; A1 (3 levels); C1; binary L2; A2 (3 levels); C2; Y continuous | ate_regimen T_a = 0.926745, EIF SD 1.0172; omega in [0.85, 0.97]; propensities 0.070 to 0.774; retention 0.833 |
| L0 | L without dropout | same truths (asserted to 1e-12); SD 0.9597 |

Law L's contrast carries a mechanism term. With the treatment conditionals frozen at the truth, the
curve's SD ratio is 0.808 on L (share 0.347) and 0.795 on L0 (share 0.368). The design test
asserts both ratios lie below 0.83. Each longitudinal scenario publishes its own bounds under
`<scenario>/<estimand>`: L0's contrast bound is 0.9597, and L's is 1.0172.

Tilts: T_a = {b: 2, c: 0.5}, T_b = {b: 0.5, c: 2}, natural course = {a: 1}. Truths are checked by
two routes to 1e-12. For law L the second route is a longhand g-formula, written in loops from the
law's conditionals; it also gives the complete-case limit. The closed-form EIF equals the complex-step Gateaux derivative to 1e-10.
Law L's propensities fall outside the plan's [0.08, 0.70] range, which the plan states for law
P. The design test declares L's own range, [0.07, 0.78].

`fit_longitudinal` is checked against the stage-2 `IPSI` API. With one fold and saturated
learners, its `ey_regimen` values equal the g-formula of the empirical law to 1e-9 on L and on L0.
With the two plans' factors swapped, the value moves by more than 0.1. This confirms the regimen
mapping, the level keys {a: 0.0, b: 1.0, c: 2.0} and the columns. A 5-fold fit of L at n = 20,000
lands within 4 SE of the truth, with an SE inside 10% of the bound.

## Controls and verdicts

| control | exact value | verdict asserted | pass probability at R = 3,600 |
| --- | --- | --- | --- |
| `mechanism_term_dropped` | SD ratio 0.6136, coverage limit 0.77; pilot 0.6140 | the 99% SE-ratio interval lies wholly below 0.93 (the curve without the mechanism term under-reports) | 1.000 |
| `binary_blip` (M2) | SD ratio 0.7848, coverage limit 0.88; pilot 0.7847 | the same: the interval lies wholly below 0.93 | 1.000 |
| `full_eif` (positive, same draws) | SE ratio 0.998 | the interval lies inside (0.90, 1.10) | 1.000 |
| `mechanism_targeting`: TMLE, unstratified and stratum V = 1 (positive) | the mechanism is tilted along the T_a mechanism score by lambda = 2/sqrt(n). On the exact law the TMLE reaches the truth (within 1e-3 SD) | bias equivalence, and the SE-ratio interval inside (0.90, 1.10) | family 0.995 at R = 2,000 |
| `mechanism_targeting`: outcome-only targeted (control) | exact limit 1.1805 SD above the truth at n = 4,000, linear in lambda; pilot 1.269 SD | the bias interval lies wholly beyond the margin, above the truth | (same family) |
| `censoring_complete_case` (L) | limit 4.15089 vs truth 4.05300; 5.8 SE at n = 16,000 | none (reported) | per fit P(error > 2 SE) >= 0.90, asserted in design |
| `mechanism_constant` (no DR) | fixed point -0.87713 vs -0.81238 (gap -0.06475) | none (reported, limit published) | a 200k fit agrees within 4 SE |

The `mechanism_targeting` family is the study-scale evidence for the K > 2 softmax mechanism
fluctuation. A saturated cross-fitted mechanism moves by O(1/n) only, so the other cells cannot
see a defective update. The tilted mechanism's error is first order, and only the mechanism
fluctuation removes it. The design test shows this on the exact law (weighted rows). There, M6
(an uncentred mechanism covariate) moves the TMLE by 0.37 SD, past the 0.25 margin. M5 (a
one-versus-rest update) leaves the estimate within 2e-4 SD; the fast-tier C1t simplex witness
catches M5. The pilot (4,000 draws, n = 4,000) reads bias -0.052 SD and SE ratio 1.002
(unstratified), -0.019 SD and 0.995 (stratified), and median movement 0.0144.

On open issue 4, the plan says the two necessity controls carry no verdict. Here they carry one in
`mechanism_term_necessity`. Each verdict asserts only the failure the control exists to show: its
SE ratio is wholly below the calibration band (0.93). The family passes only when both controls
show that failure and the full curve stays calibrated. The pass probabilities above use the
normal approximation of `_below_band_probability` at the pilot ratio and noise. The design review
can drop the verdicts back to "reported" without changing any other cell.

## Pilots (`reviews/x43/design-pilot/`)

| pilot | draws | wall time |
| --- | --- | --- |
| `pilot_p.py`: P rungs 1k to 16k, plus P0 and Pw at 4k | 400 per rung | 1,091 s |
| `pilot_cal_p.py`: the point calibration and necessity cells at 4k | 8,000 (+400) | 1,787 s |
| `pilot_l.py`: L and L0 rungs 2k, 4k, 8k, 16k | 400 per rung | 2,436 s |
| `pilot_l.py`: L and L0 at 8k | 2,000 (+400) | 3,462 s |
| `pilot_l.py`: L0 at 16k, then L at 16k | 1,200 (+400) each | 1,636 s + 2,231 s |
| `pilot_mt.py`: `mechanism_targeting` at 4k | 4,000 | 707 s |

| finding | value |
| --- | --- |
| worst abs std bias, P primary rows (1k, 2k, 4k, 8k, 16k) | 0.164, 0.136, 0.103, 0.118, 0.054 |
| worst abs std bias, L primary contrasts (2k, 4k, 8k, 16k) | 0.154, 0.121, 0.073, 0.130 |
| plan rung rule (bias <= 0.25) | P 1,000; L 2,000 |
| joint primary bias-gate pass, root-n trend fit (P x L) | 2k 0.33; 4k 0.87; **8k 0.99** |
| sensitivity: no decay, rungs pooled | P 0.98; L 0.92 at every n |
| L at 8k (k = 2,400): std bias of the contrasts | L 0.077 / -0.067; L0 0.074 / -0.055 (decaying like 1/sqrt(n)) |
| cross-fitted median mechanism movement / in sample | 0.0074 (1k) to 0.0004 (16k) / exactly 0 |
| point calibration cells at 4k (k = 8,400): SE ratio, coverage | t_a 0.998, 0.951; t_b 1.003, 0.951; known 1.003, 0.951; stratified 0.995, 0.949 |
| L calibration cells at 8k (k = 2,400) | L 0.997, 0.952; **L0 0.958, 0.941** |
| L calibration cells at 16k (k = 1,600) | L 1.009, 0.956; L0 1.016, 0.957 |
| type I (P0, 4k) / power (Pw, 4k) | 0.0475 / 0.8625 (exact 0.8724) |
| outcome-constant std bias / SE ratio | 8k 0.006, 16k -0.069 / 0.86 to 0.89 (not gated) |

Decisions that follow from the pilots:

1. **PRIMARY_N = 8,000** (the plan's rung rule gives 2,000; accepted in plan rev 2.3). At 2,000 the
   twenty primary rows pass the 1,000-replicate bias gate with a joint predictive probability of
   about 0.3. The design test takes the smallest rung with joint probability >= 0.95. Each row's
   bias follows a c/sqrt(n) trend. The fit weights each pilot by its draws over every pilot: P's
   400-draw rungs, and L's rungs plus the 2,400-draw 8k and 1,600-draw 16k pilots. The evidence
   page publishes the rung pilots as finite-sample bias at 1k to 4k and states the gated size.
2. **LONGITUDINAL_N = 16,000** is a sizing choice backed by its own 1,600-draw pilot (L 1.009, L0
   1.016). The 2,400-draw 8k pilot's L0 ratio of 0.958 was a Monte Carlo excursion of about 3 SE.
   The review's fresh-seed probe (1,200 draws at 8k) did not reproduce it: ratio 0.997, coverage
   0.949. No defect is indicated.
3. **R = 3,600 for calibration and necessity.** This is the arm-pooled rule over two arms: point
   (four cells, one law) and longitudinal (two cells, laws L and L0). The family-wise pass
   probability is 0.966 at 3,600 and 0.931 at 3,200.
4. The 400-draw pilots cannot carry the arm-pooled rule. The chi-square tau bound has only 4 degrees
   of freedom, so larger calibration pilots were needed.

The pilot found one bug, now fixed: `functional` divided by a zero-mass W on the stratum law,
which gave a NaN truth.

## Cells and sizes

| cell | n | R | pass probability |
| --- | --- | --- | --- |
| P and L primary (P in sample and 5-fold; L and L0 5-fold) | 8,000 | 1,000 | bias gate joint 0.99 (trend model) |
| `interval_calibration`, 4 point cells | 4,000 | 3,600 | family-wise 0.966 with the L cells |
| `interval_calibration`, 2 L cells | 16,000 | 3,600 | (same family) |
| `mechanism_targeting` (2 positive, 1 control) | 4,000 | 2,000 | 0.995 (the smallest multiple of 400 at 0.95 is 1,600; 2,000 is the review's floor) |
| `mechanism_term_necessity` (full, dropped, blip) | 4,000 | 3,600 | 1.000 each |
| `type_i_error` (P0) and `power` (Pw) | 4,000 | 2,000 | >= 0.95 each (pilot rates moved 1 MC SE) |
| `single_robustness` (outcome constant) | 8,000 and 16,000 | 2,000 | joint >= 0.95 |
| `mechanism_constant` diagnostic | 8,000 | 2,000 | reported |
| `in_sample_fit` (L, one fold, same draws as L calibration) | 16,000 | 3,600 | reported |
| `censoring_complete_case` (L) | 16,000 | 2,000 | reported |

## Budget (CPU-hours, timed on the shared 2-process machine)

Measured seconds per fit:

| fit | n = 4k | n = 8k | n = 16k |
| --- | --- | --- | --- |
| point, 5-fold | 0.14 | 0.21 | 0.33 |
| point, in sample | 0.04 | 0.07 | — |
| point, known mechanism | 0.05 | — | — |
| point, stratified | 0.25 | — | — |
| L, 5-fold | — | 1.97 | 3.69 |
| L0, 5-fold | — | 1.45 | 2.71 |

| part | estimate |
| --- | --- |
| P primary (8k) | 0.1 h |
| P calibration and necessity (R 3,600) | 0.6 h |
| P null and power, single robustness, diagnostic | 0.6 h |
| L primary (8k, R 1,000) | 1.0 h |
| L calibration (16k, R 3,600) | 6.4 h |
| L in-sample (one fold, 0.8 s timed at 16k) | 0.8 h |
| L complete case (2.3 s timed at 16k, R 2,000) | 1.3 h |
| `mechanism_targeting` (0.35 s per replicate) | 0.2 h |
| **total** | **about 11 CPU-h** (plan prior 20 to 60) |

## Red-cell reading (declared before any run)

The rule is AGENT-BRIEF "Reading a red calibration row". A red calibration cell is finite-sample
only when three things hold: the 99% interval of its SE ratio contains 1, its coverage is
consistent with 0.95, and the diagnosis finds no defect. Such a cell goes to `reporting` with an
owner. Any other red cell is a defect suspect: diagnose it, fix the defect, and re-run under a
fresh declaration. A red primary truth row blocks the merge. A red `mechanism_targeting` positive cell is a
defect suspect in the softmax update. A control that does not fail is a defect suspect in the
instrument.

## Seeds

`SEED = 20261843` and `RESAMPLING_SEED = 2026184301`. After the merges, a grep finds them only in
the X43 files, and the design test asserts that no registered study uses either. The pilots read
`SeedSequence([4343, ...])`, which no declared stream reads.

## Row ids

T35 and G39 are free on origin/main 7473aad8. G37 was taken by #354, and G38 is reserved for X32b.

## Statements for the evidence page

- The `single_robustness` cells gate bias only. Their intervals are anti-conservative (pilot SE
  ratio 0.86 to 0.89), because a misspecified outcome regression leaves a first-order variance
  term. A bias pass is not an interval claim.
- `mechanism_targeting` is the study-scale softmax evidence. "Nonzero median movement" is not;
  it shows only that the update runs. The design test checks movement live in each stratum.
- The rung pilots are reported as finite-sample bias below the gated size, 8,000.

## Open issues

1. The `descriptions.py` entries are deferred to registration.
