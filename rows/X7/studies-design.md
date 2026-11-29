# X7 studies: design note (S1, S2), declarations only

Branch `claude/project-thread-w0dhq8` on cleverly-tmle. No pilot, smoke or replication batch has
run. Every seed below is computed, never drawn from. The only fits were scratch timing and probe
fits on seeds outside every declared stream (seeds 987654321, 555, 556, 99, 1 to 14).

## Files

| study | files |
| --- | --- |
| S1 `two-phase-tmle` (gated, n = 4,000) | `tests/studies/_two_phase_tmle_law.py` (laws, learners, fits, exact readings, Monte Carlo checks); `two_phase_tmle.py` (record, cells, reading, `support_rows()`); `two_phase_tmle_properties.py` (property families, sizing rule `at_target` / `calibration_count`, `booster_bias_gated`); `two_phase_tmle_pilot.py`; `tests/canonical/two_phase_tmle/{README.md,__init__.py,regenerate.py}` |
| S1 reporting record (n = 1,000) | `tests/studies/two_phase_tmle_small.py`, `two_phase_tmle_small_properties.py` (no cells); `tests/canonical/two_phase_tmle_small/` |
| S2 `case-control-known-prevalence` (gated, n1 = 2,000) | `tests/studies/_case_control_known_prevalence_law.py`; `case_control_known_prevalence.py`; `case_control_known_prevalence_properties.py`; `case_control_known_prevalence_pilot.py`; `tests/canonical/case_control_known_prevalence/` |
| S2 reporting record (n1 = 500) | `tests/studies/case_control_known_prevalence_small{,_properties}.py`; `tests/canonical/case_control_known_prevalence_small/` |
| design tests | `tests/unit/test_two_phase_tmle_design.py` (21 pass, 5 skip until the pilot CSV exists); `tests/unit/test_case_control_known_prevalence_design.py` (19 pass, 4 skip) |

Nothing is registered (no registry, descriptions, docs or support-row change), as with the
template declaration (`point-shift-learned-density`, 2ef16c5c).

## S1 constants and how they were computed

All are quadrature: Gauss-Hermite with 80 nodes for `W1` and the normal dose, with the binary
coordinates summed. The plan asked for Monte Carlo truths at 10^7; quadrature is exact and costs
milliseconds. The design test checks every constant against a Monte Carlo at 10^6, within 5 MC
SEs, and against 3 x 10^5 simulated curves for the SDs (within 2%).

| constant | value |
| --- | --- |
| shift `alpha` (phase-two share 0.30) | -2.6289035754 (plan: -2.63) |
| shift truth `E[Q(A+0.5, W)]` | 0.3328438749 |
| case-cohort `gamma` (prevalence 0.15) | -2.8654690049 |
| case-cohort control intercept `alpha`, slope `beta` (mean control rate 0.25) | -1.1518330349, 0.8 (beta fixed by the law) |
| case-cohort ATE | 0.0877072842 |
| MC min of pi at 10^6 (shift) | about 0.04 (the test asserts 0.02 to 0.06) |

### Predicted readings (exact law, per cohort row)

| reading | shift | case-cohort |
| --- | --- | --- |
| efficient SD (observed EIF) | 0.564788 | 0.813882 |
| reweighted SD at declared pi, `(C/pi) D^F` | 0.939372 | 0.829408 |
| efficiency ratio, reweighted over efficient | 1.663 | 1.019 |
| reweighted SD under the parametric pi (projection on the scores removed) | 0.614596 | 0.815002 |
| **parametric-route SE ratio** | **1.528**: gated `inflated_se_control` | **1.018**: inside 1.07, reported diagnostic |
| complete-case limit (phase-two functional) | 0.477986 | 0.179929 |
| **complete-case bias, exact** | **0.145142** | **0.092222** |
| complete-case IF SD per phase-two row | 0.514602 | 1.013705 |
| complete-case standardized bias at n = 4,000 | 9.8 | 3.5 (power about 1 at any R >= 400) |

The parametric ratio is `Var - b' S^-1 b`, with `b = E[(1 - pi) h X]` and
`S = E[pi(1 - pi) X X']`, over the free rows. The complete-case SD uses the arm's limiting
treatment model: the known full-data density on the shift family, and on the case-cohort family
the phase-two logistic limit, which is fitted on the quadrature grid. Its outcome model
(`OffsetLogistic`) is exactly correct for the phase-two law, and the test checks this. A
scratch fit at n = 100,000 gave 0.1855 against the predicted 0.1799, about 1 SE.

## S1 design decisions for the review

- **Cells.** The primary has 1,200 draws per family on the 4 gated arms: augmented x 3 routes,
  plus reweighted-declared. `interval_calibration` has 8 positives with shrunken (0.70) and
  noise controls (one efficient SD), the shift parametric inflated-SE control, and diagnostics
  for case-cohort parametric and both boosters. `design_bias` (a `bias_row_families` family)
  holds complete-case x 2. Property draws fit all 7 arms on one cohort.
- **Booster control.** Plan: "booster settings chosen from the pilot". I fixed the booster at the
  augmented booster route's settings and did not tune it, because one booster serves both arms.
  The pilot then decides, through `booster_bias_gated`: gated iff |bias|/SD >= 0.5 and power
  >= 0.90 at the declared R. `BOOSTER_BIAS_GATED` is declared False/False, to be set from the
  pilot, and the test checks it.
- **No efficiency band.** The phase-one regression is degree-2 least squares, not
  `E[D^F | V]`, so the augmented arm need not attain the bound.
- **Support rows.** There is one row per family on the augmented key: `weighting="two_phase"`,
  P7 with the known density on the shift family, and P1 binary. The rows pin no learner, so any
  sampling or phase-one learner on a matching key would read supported, and the limits text
  states what was measured. The review should decide whether to pin the learners. The shift row
  covers only `density_learner_family="known"`.
- **Comparator.** `pending_reference="txshift"` (S3), `comparison="matching implementation"`.
  The reporting record inherits it, and S3 is specified at n = 1,000, which is that record's n.
  The review should decide which record S3 pairs with.

## S2 law, constants, predicted readings

The law: W1 ~ N(0,1), W2 ~ Bern(0.4), M is W1's band at ±0.5, A ~ logit(-0.3 + 0.5 W1 + 0.5 W2),
and Y ~ logit(gamma + 0.8 A + 0.7 W1 + 0.6 W2). All arms adjust for (W1, W2, M1, M2). That keeps
the outcome model correct under the population and under every arm's sampling law, which is
what makes the bias limits exact. Quadrature is Gauss-Legendre with 200 nodes per band of M, on
±12 SD. The MC checks use 2 x 10^6 population rows.

| constant | value |
| --- | --- |
| `gamma` (q0 = 0.10) | -3.1524196373 |
| truths ey1, ey0, ate, rr | 0.1289010720, 0.0647855380, 0.0641155340, 1.9896581247 |
| **q0(1 \| m), m = 0, 1, 2** | **0.0374352307, 0.0833145688, 0.1832730030** |

**i.i.d.-row SE ratio** `sqrt((V + E)/V)`, with excess `E = q0^2 m1^2/n1 + (1-q0)^2 m0^2/n0`.
It matches the plan's "about 1.5; ATE 1.04, log RR 1.00".

| | ey1 | ey0 | ate | log rr |
| --- | --- | --- | --- | --- |
| J = 1 | 1.534 | 1.186 | 1.035 | 1.001 |
| J = 3 | 1.622 | 1.188 | 1.039 | 1.001 |

ey1 and ey0 are gated `inflated_se_control` cells. ATE and RR are reported diagnostics.

**Bias controls (exact limits).** The unweighted arm on design I is biased by 0.44, 0.33, 0.11
and -0.33 (log rr) at J = 1, and by 0.18, 0.11, 0.066 and -0.136 at J = 3. That is 2.5 to 146
primary SDs, so all 8 cells are gated.

**Finding: design II with design-I weights is only weakly biased on this law.** The biases are
+0.00067, -0.00124, +0.00191, and +0.0245 on the log scale. These are 0.17, 0.41, 0.38 and 0.43
of the arm's SD at n1 = 2,000, because the outcome model adjusts for M, the matching variable. A
scratch fit at n1 = 100,000 confirmed each limit within 5%, and the primary there was unbiased.
The plan expected a clear bias. As declared, ey0, ate and rr are gated controls: power about 1
at R = 3,600, needing standardized bias > 0.31. ey1 is a reported diagnostic (rule
`design_ii_bias_gated`, rechecked against the pilot SD). Dropping M from the covariates only
raises the bias slightly and makes the limit inexact. The review may prefer a stronger
mismatch, for example matching on a variable outside the outcome model.

**Set SDs** feed the noise control at n = n1. For J = 1, ey1/ey0/ate/log rr are 0.1357, 0.1376,
0.2613 and 3.053. For J = 3 they are 0.1010, 0.1118, 0.2033 and 2.413. For design II they are
0.1353, 0.1182, 0.2135 and 2.454. The MC agrees within 1%. There are 12 gated cells, plus
derived controls, 8 iid cells and 11 or 12 bias cells. Support rows are design I
(`case_control`, iid) and design II (`case_control`, clustered), P1/P2.

## Sizing (both studies)

With a 400-draw pilot, `pilot_sigma` = 0.038, which is more than half the 0.07 half-band.
Neither `replicates_from_pilot` nor `per_arm_replicates` can size 8 or 12 cells at any R; the
test asserts this. So the `guide/studies.md` contingency applies: each cell is sized at target.
The count is the smallest multiple of 400 with `cell_pass(1, R, c)^cells >= 0.95` and each
cell >= 0.90, at `c = max(C_FIT, pilot c)`, capped at a ceiling of 6,000 fixed now. At C_FIT
this gives **R = 3,600** for both 8 and 12 cells (3,200 gives 0.94 for 8). A cell whose plug-in
pass probability at its pilot ratio is below 0.90 is listed under `extend`. The test then fails
until that cell's family pilot is extended, which runs draws from 400 on with
`--first 400 --last 799`. Primaries are 1,200 per family or design.

## Pilot commands (written, not run)

```
# S1, 400 draws per family
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
python -m tests.studies.two_phase_tmle_pilot --raw <scratch>/s1-pilot --family shift --jobs <cores> [--first r0 --last r1]
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
python -m tests.studies.two_phase_tmle_pilot --raw <scratch>/s1-pilot --family case_cohort --jobs <cores>
python -m tests.studies.two_phase_tmle_pilot --raw <scratch>/s1-pilot --summarize   # writes tests/studies/two_phase_tmle_pilot.csv

# S2, 400 samples per design
for d in design_i_j1 design_i_j3 design_ii_j2; do
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python -m tests.studies.case_control_known_prevalence_pilot --raw <scratch>/s2-pilot --design $d --jobs <cores>
done
python -m tests.studies.case_control_known_prevalence_pilot --raw <scratch>/s2-pilot --summarize
```

Then run the design tests. They name `CALIBRATION_REPLICATES`, any `extend` cells,
`BOOSTER_BIAS_GATED` and `DESIGN_II_BIAS_GATED`. After that, smoke on a scratch output with
`python -m tests.canonical.<dir>.regenerate --replicates 2 --output <scratch>`, which is step 3
of the study path and has not been done. The declared runs follow.

## Estimated CPU cost (single-thread process time, measured on this container)

**S1:**
- **Per fit at n = 4,000.** Augmented shift is about 6 s; the 320-bin known density dominates.
  Every other shift arm is about 1.3 s, and case-cohort arms are 0.01 to 0.17 s.
- **Per shift draw.** One draw fitting all 7 arms is about 23.5 s. One fitting the 4 primary
  arms is about 19.5 s. The 4 shift calibration cells share the same draws.
- **Pilot:** about 2.6 h on shift; case-cohort is under 0.1 h.
- **Primary:** about 6.5 h on shift; case-cohort is about 0.1 h.
- **Calibration at R = 3,600:** about 23.5 h on shift and about 0.4 h on case-cohort. At the
  6,000 ceiling, about 39 h.
- **Reporting record, n = 1,000:** about 2.7 h on shift (8 s per draw).
- **Total:** about 36 CPU-h at R = 3,600, or about 52 at the ceiling. The plan estimated 20 to
  40. Per shift calibration cell, about 5.9 h of the 23.5. Per case-cohort cell, about 0.1 h.
- **Cost lever:** `DENSITY_BINS` (320). I did not change it.

**S2:**
- **Per sample:** about 0.1 to 0.4 s with all arms, including the rejection draw.
- **Phases:** pilot about 0.1 h, primary about 0.2 h, calibration at 3,600 about 0.9 h, and the
  reporting record about 0.1 h.
- **Total:** about 1.5 to 2 CPU-h, against the plan's 5.

## Placement ("Where a study runs")

Neither study has an R phase. S3 (`txshift`) is R, so it runs locally and blocks nothing.

- **S1:** about 36 CPU-h of work. The declared run (`declared_run`) has no `--shard`, so it is
  one runner. With 4 cores that is about 9 to 10 h of wall time plus about 1 h of setup, which
  is under the 24-hour limit. The pilot can be split by `--first/--last`. **Cloud expected**,
  unless the local queue is idle and its measured rate beats this. That needs the local Study
  queue's latest rate, which I don't have.
- **S2:** about 2 CPU-h. It runs anywhere in under an hour on 4 cores. Local if the queue can
  start it within an hour without Eric, otherwise cloud on the same runner after S1's pilot.

The smoke rates (step 3) replace these process-time estimates before briefing.
