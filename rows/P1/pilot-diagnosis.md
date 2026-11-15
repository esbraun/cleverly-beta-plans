# P1 pilot diagnosis: projection-compositions SE-ratio shortfalls

2026-11-14. Diagnoses the four low SE ratios of the 3,200-draw pilot (`cf8219fc`,
`tests/studies/projection_compositions_pilot.csv`) before the declaration, per
`guide/studies.md` ("Red cells", "Sizing"). No cleverly-tmle file was edited. Probes live in
`/tmp/claude-0/-home-user/f9635f3d-2d15-5643-88e8-7d8ff09fe129/scratchpad/pilotdiag/`
(`probe.py`, `eif.py`, `factors.py`, `analyze.py`; raw `A.csv`, `B.csv`, `C.csv`; table
`analysis.txt`).

**Verdict: no defect. No departure is confirmed at the pilot's size.** The four low ratios are
pilot noise sitting on a small real finite-sample shortfall of 1 to 2% in the in-sample fits.
That shortfall closes as n grows, and the shipped composite ATE has exactly the same shortfall on
the same law. Recommendation: declare at the computed R = 20,400 on the local queue, which costs
about 170 CPU-h. Do not change any law, margin, cell or learner.

## Method

- **Fresh stream.** Draws use `stream_seed(STUDY, "diagnosis_sample", label, n, r)` and folds
  use `"diagnosis_fold"`. No other stream uses these labels (property, pilot and smoke each have
  their own). The fit is the declared one: `study.fit_group` on the group with `n` replaced and,
  for `insample_crr_2k`, without the bootstrap. The Wald SE does not depend on the bootstrap.
- **Draws needed.** The pilot gives the SE of a ratio as k/sqrt(R) with k = 0.0122 x sqrt(3200)
  = 0.69. A one-sided test at alpha = 0.01 with power 0.90 that separates a true 0.964 from 1
  needs R = (0.69 x (2.326 + 1.282) / 0.036)^2 = **4,780**. A true 0.972 needs 7,900 and a true
  0.968 needs 6,200.
- **Exact EIF.** `eif.py` integrates each law's efficient influence function by 48^3
  Gauss-Legendre quadrature. It reproduces the design review's mtreat efficient SD at n = 4,000
  (0.021275). For `mtreat_both` the per-observation SDs are 1.5242 (intercept) and 2.5918 (W1),
  and the smallest composite g_c,a is 0.0254.
- **Paired oracle (control variate).** Each draw also computes the oracle estimating-equation
  estimator with the true Q and true composite g_c,a, together with its EIF-based SE. The oracle's
  true SD is the exact EIF SD over sqrt(n), and its error correlates with the fit's at 0.97 to
  0.999. The control-variate ratio is mean(SE) x sqrt(n) / sigma_EIF x sd(oracle) / sd(est). It
  estimates the same SE ratio about 5 to 8 times more precisely than the plain ratio. Below,
  "CV" is this ratio and "plain" is mean(SE) / sd(est - truth) as the pilot computes it.
  Bootstrap SEs use 1,000 resamples.

## Results

Each SE is in parentheses.

| cell | pilot (3,200) | fresh plain | fresh R | fresh coverage | CV ratio | SE / EIF | sd(est) / sd(oracle) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mtreat_both_4k intercept | 0.964 (0.012) | 0.998 (0.010) | 5,836 | 0.952 | **0.982 (0.002)** | 0.988 | 1.006 |
| mtreat_both_4k W1 | 0.965 (0.012) | 0.999 (0.009) | 5,836 | 0.949 | **0.987 (0.002)** | 0.987 | 1.000 |
| shipped composite ATE, same draws | n/a | 0.999 (0.009) | 5,836 | 0.952 | **0.983 (0.002)** | 0.989 | 1.006 |
| insample_crr_2k intercept, Wald | 0.974 (0.013) | 0.987 (0.011) | 4,478 | 0.946 | **0.989 (0.001)** | 0.994 | 1.005 |
| insample_crr_2k W1, Wald | 0.977 (0.011) | 0.993 (0.010) | 4,478 | 0.952 | **0.987 (0.002)** | 0.994 | 1.007 |
| insample_crr_2k W3, Wald | 0.972 (0.012) | 0.991 (0.010) | 4,478 | 0.947 | **0.998 (0.002)** | 1.001 | 1.003 |
| mtreat_crr_4k intercept | 0.972 (0.012) | 0.979 (0.016) | 1,803 | 0.950 | **0.986 (0.003)** | 0.988 | 1.002 |
| mtreat_crr_4k W1 | 0.989 (0.012) | 0.958 (0.016) | 1,803 | 0.940 | **0.983 (0.003)** | 0.988 | 1.006 |
| strata_crr_4k intercept S0 | 0.968 (0.013) | 0.946 (0.023) | 936 | 0.928 | **0.999 (0.002)** | 0.999 | 1.000 |

The draws are fewer than planned for mtreat_crr and strata_crr because the 90-minute process cap
cut those runs short. The CV precision makes up for the shortfall. On the strata draws the oracle
itself reads a plain ratio of 0.948 on the S0 intercept, which shows that the low plain value is
Monte Carlo noise in the empirical SD and not the fit.

**Reading.** None of the four departures is confirmed at the pilot's size. On mtreat_both the
fresh plain ratio is 0.998 at R = 5,836, which is more than the 4,780 needed. The precise CV
estimate is 0.982 to 0.987: that is the real value, and the pilot's 0.964 lies 1.5 pilot SEs
below it. With 42 gated rows, the lowest pilot ratio should sit about 2 SEs below its true value.
The strata_crr S0 intercept is refuted outright, with CV 0.999 and SE/EIF 0.999. A small real
shortfall of 1 to 2% is confirmed on the in-sample composite fits (mtreat_both, mtreat_crr) and on
the insample_crr intercept and W1. Every fresh coverage lies between 0.940 and 0.952, except the
strata S0 row at 0.928 on 936 draws, where the oracle shows the same noise.

## mtreat_both_4k: defect search

1. **Influence curve against the exact EIF.** At n = 4,000 the mean reported SE is 0.988 of the
   exact EIF SD, and the fit's SD is 1.006 times the oracle's (0.988 / 0.987 and 1.006 / 1.000 by
   coefficient). At n = 200,000 (one fit, `factors.py`) SE x sqrt(n) is 1.510 / 2.567 against an
   EIF of 1.524 / 2.592, a ratio of 0.991 / 0.990. That residual is the limit of the slightly
   misspecified factor GLMs (composite g within 1% of the truth), and the actual variance shares
   it. If the curve had omitted an observation-factor term, the SE would sit near 0.9 of the EIF
   (design review), and it does not.
2. **Factors.** At n = 200,000 the fitted factors match the law's factors. The treatment
   observation factor pi_A(W) has 0.45% mean relative error. g(1 | Delta_A = 1, W) has 0.76%.
   pi(a, W) has 0.11 to 0.12% against `cp.observation` (the outcome factor fitted on the
   Delta_A = 1 rows equals P(Delta | A, W) here). The composite has 0.9% mean relative error,
   with a mean ratio to the truth of 1.001 and 1.006. No factor is fitted on the wrong rows.
3. **Bounds.** At n = 4,000 the treatment-factor floor under `g_bounds="auto"` is
   5 / (sqrt(n) ln n) = 0.0095, against a factor that ranges over about [0.3, 0.7]. The
   observation factors are floored at `missingness_bound` (0.01) against values of at least about
   0.1. The composite floor is the product (`composite.py:202-229`). Nothing clips near the
   0.026 minimum: the fitted minimum is 0.0278, against a true 0.0265.
4. **n-scaling (CV ratio, intercept / W1).**

   | n | R | CV ratio | gap from 1 |
   | --- | --- | --- | --- |
   | 1,000 | 3,000 | 0.949 / 0.955 | 0.051 / 0.045 |
   | 4,000 | 5,836 | 0.982 / 0.987 | 0.018 / 0.013 |
   | 16,000 | 2,061 | 0.9925 / 0.9947 | 0.0075 / 0.0053 |

   Each fourfold increase in n shrinks the gap by a factor of 2.4 to 3.5. That is a rate between
   n^-1/2 and n^-1, about n^-0.7, and the gap keeps closing towards zero. The SE/EIF part goes
   0.962 -> 0.988 -> 0.995. The excess dispersion part goes 1.014 -> 1.006 -> 1.002. Both are
   the usual second-order terms of an in-sample fit with heavy inverse weights: the residuals of
   a 22-term spline per arm, fitted on about 930 arm-1 rows, are shrunk most where g_c,a is
   smallest, which is also where the weights are largest.
5. **Shipped comparator.** The plain composite ATE (`identify(ATE())`, same learners, in sample,
   same draws) gives CV 0.951 / 0.983 / 0.993 at n = 1,000 / 4,000 / 16,000. The projection
   intercept gives 0.949 / 0.982 / 0.9925. The two match to within 0.002. The shortfall belongs
   to the shared composite construction, not to P1.

**Verdict: a finite-sample shortfall, not a defect.**

## insample_crr_2k Wald rows

- **EIF.** SE / EIF is 0.994 / 0.994 / 1.001 at n = 2,000 and 0.998 / 0.998 / 1.000 at
  n = 8,000. The log-ratio curve (`influence.py:3383-3387`) matches the exact EIF.
- **n-scaling (CV).** 0.989 / 0.987 / 0.998 at n = 2,000 (R = 4,478) and 0.998 / 0.997 / 0.999 at
  n = 8,000 (R = 2,165). The gaps go 0.011 -> 0.002 and 0.013 -> 0.003, which is about 4 to 6 times
  smaller and matches O(1/n).
- **Shipped comparator.** The conditional-projection study's `crr_*` cells (`crr` law = the
  observational law, log ratio, cross-fitted, R = 4,800, `tests/canonical/conditional_projection/
  properties.csv`) show the same pattern. At n = 1,000 the intercept reads 0.967 with 99% CI
  [0.940, 0.995], which excludes 1, and W1 reads 0.985. At n = 4,000 they read 0.998, 1.014 and
  0.991. The bootstrap rows of the pilot (0.982 to 0.995) have no in-sample residual shrinkage
  and sit higher, which fits the same reading.
- **Verdict: a finite-sample shortfall of about 1% at n = 2,000, not a defect.**

## mtreat_crr_4k intercept, strata_crr_4k S0 intercept

- **mtreat_crr intercept.** CV 0.986 (0.003) and SE/EIF 0.988. This is the in-sample composite
  shortfall again, on the log ratio, and the same size as mtreat_both. It was not scaled
  separately: it shares the mechanism and the factor fits of the mtreat_both diagnosis.
- **strata_crr S0 intercept.** Refuted. CV 0.999, SE/EIF 0.999, and sd(est) / sd(oracle) 1.000.

## Recommendation

**(b) Finite-sample shortfall. Declare at the computed R = 20,400.** No file needs fixing and no
cell needs a rerun beyond the declared run.

- **Budget** (measured seconds per replicate, design review 1). The per-R groups cost
  8.9 + 12.3 + 0.86 + 0.48 + 0.46 + 0.65 + 0.73 + 1.83 + 1.90 = 28.11 s. At R = 20,400 that is
  159.3 CPU-h. The fixed groups (boot_stacked 1,000 x 35.8; mtreat_dr 1,000 x 0.42; rep3_null
  2,400 x 0.70; rep3_power 1,000 x 1.5; primary 1,000 x 0.86) add 11.2 CPU-h. The total is
  **about 170 CPU-h, or 10.7 h wall on 16 cores**, against 58 CPU-h at R = 6,000 and the plan's
  original 395 CPU-h ceiling. The bootstrap groups take 75% of it. The local queue item reads
  R = 20,400, budget 170 CPU-h, and `BUDGETED_R` is raised to 20,400 in the declaration commit as
  the module's rule requires (`projection_compositions.py:22-24`).
- **Why not re-size from these draws.** Pooling the fresh plain ratios with the pilot and
  recomputing gives R about 8,800 (about 80 CPU-h). This is an informal recompute, computed with
  the pilot count of 3,200, and the draws came from a scratch probe, not from the committed pilot
  path. Re-sizing on draws chosen after a diagnosis would need a declared pilot extension through
  `projection_compositions_pilot` on a new stream, plus a re-review. It would save about 90 CPU-h,
  which is not worth a second design step. Declaring at the computed R follows the rule as
  declared.
- **Designed pass at R = 20,400.** Per cell (`repeated_sizing.calibration_pass`), the pass
  probability is at least 0.999997 at a true ratio of 0.964 and 1.000 at the diagnosed 0.982 to
  0.989. Wald coverage at a ratio of 0.982 is 0.946, and the Clopper-Pearson half-width at
  R = 20,400 is about 0.004, well inside [0.92, 0.98].
- **Red-cell reading to declare before the run** (it goes in the declaration with this file
  linked). The run can resolve 1 to 2% shortfalls: the 99% half-width of an SE ratio is about
  0.012 at R = 20,400. The declaration should state the following.
  1. Expected readings. mtreat_both_4k (0.982, 0.987), mtreat_crr_4k (about 0.985) and the
     insample_crr_2k Wald intercept and W1 (about 0.988) are expected to pass with 99% intervals
     that exclude 1 from below. Such a row is a pass. The evidence page states its n-scaling, the
     table above with the shipped composite ATE beside it, as a finite-sample shortfall of the
     in-sample composite and of the in-sample log ratio. It needs no owner row, because it
     passed.
  2. A red on any of these rows cannot be a finite-sample red under `guide/studies.md`, because
     its interval would exclude 1. It is a defect suspect. The declaration records the expected
     CV ratios as the reference: a declared reading below about 0.965 contradicts this
     diagnosis at more than 99% and reopens the defect search, starting with the composite
     curve's residual term. No rerun is allowed without a targeted diagnosis that points at
     code.
  3. Every other gated row keeps the guide's standard reading unchanged.
- **Not recommended:** any change to laws, margins, cells, learners or cross-fitting, or dropping
  the in-sample composite cells.

## Possible follow-up (not P1's, not blocking)

The in-sample composite construction has a 5% SE shortfall at n = 1,000 on this law (CV 0.949 to
0.955, shared by the shipped composite ATE). That belongs to the shipped composite TMLE's
evidence. If anyone wants it, it could become a reporting row or a roadmap note, for example
"in-sample composite SE ratio at n = 1,000". It does not block the P1 declaration.
