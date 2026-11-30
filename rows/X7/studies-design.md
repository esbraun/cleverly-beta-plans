# X7 studies: design note (S1, S2), declarations only

Branch `claude/project-thread-w0dhq8` on cleverly-tmle:

- declared at d52af06d (S1) and d466e2af (S2);
- remediated for design review 1 at f67cab91, plus e6a927a9 (a manifest fix the first S1 smoke
  found).

No pilot or replication batch has run. Every seed below is computed, never drawn from. The fits
so far are:

- scratch timing and probe fits, on seeds outside every declared stream (987654321, 555, 556,
  99, and 1 to 14);
- the 2-replicate smokes of the four runners, on the record streams, at 2 draws.

**Design review 1 changed the declaration.** "Remediation (design review 1)" at the end lists
each change. The sections above it are updated in place.

## Files

| study | files |
| --- | --- |
| S1 `two-phase-tmle` (gated, n = 4,000) | `tests/studies/_two_phase_tmle_law.py` (laws, learners, fits, exact readings, Monte Carlo checks); `two_phase_tmle.py` (record, cells, reading, `support_rows()`); `two_phase_tmle_properties.py` (property families, sizing rule `at_target` / `calibration_count`, `booster_bias_gated`); `two_phase_tmle_pilot.py`; `tests/canonical/two_phase_tmle/{README.md,__init__.py,regenerate.py}` |
| S1 reporting record (n = 1,000) | `tests/studies/two_phase_tmle_small.py`, `two_phase_tmle_small_properties.py` (no cells); `tests/canonical/two_phase_tmle_small/` |
| S2 `case-control-known-prevalence` (gated, n1 = 2,000) | `tests/studies/_case_control_known_prevalence_law.py`; `case_control_known_prevalence.py`; `case_control_known_prevalence_properties.py`; `case_control_known_prevalence_pilot.py`; `tests/canonical/case_control_known_prevalence/` |
| S2 reporting record (n1 = 500) | `tests/studies/case_control_known_prevalence_small{,_properties}.py`; `tests/canonical/case_control_known_prevalence_small/` |
| S3 placeholder | `tests/canonical/txshift/{Dockerfile,run_txshift.R}`: the declared sources of S1's pending `txshift` Reference |
| shared | `tests/studies/mtp_study_tools.py`: `at_target`, `calibration_count`, `confirmed_departures`, `bias_departures`, `EXTENDED_PILOT_DRAWS` |
| design tests | `tests/unit/test_two_phase_tmle_design.py` (27 pass, 7 skip until the pilot CSV exists); `tests/unit/test_case_control_known_prevalence_design.py` (22 pass, 6 skip) |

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
- **No efficiency band (N1).** On these laws the degree-2 phase-one regression comes within 0.04%
  (shift) and 0.07% (case-cohort) of the efficient SD. The reading therefore states a predicted
  efficiency of 1.000 for each augmented arm's SD over `EFFICIENT_SD`, reported beside the
  reweighted-over-augmented ratio. A band would gate the regression's fit to `E[D^F | V]`, which
  the rows do not claim.
- **Support rows (S-3).** There are six rows, one per family and sampling route
  (`T-two-phase-tmle.<family>.<route>`), each on its family's augmented key. Each pins
  `learners={"sampling": None | LogisticRegression | HistGradientBoostingClassifier,
  "phase_one": Pipeline}` and lists its route's cell alone. Its limits name the booster's
  settings and the degree-2 pipeline. The test fits every augmented arm on both families and
  checks two things:
  - each arm matches its own row alone, while the reweighted and complete-case arms match none;
  - a fit with another sampling class (RandomForestClassifier) or another phase-one class
    (LinearRegression) matches no row.
- **Harness (S-4, review 2 N3).** The per-fit columns are `pi_min`, `bound_share`,
  `sampled_at_bound`, `tilt_steps` and `tilt_score` (the tilt's largest score over its
  tolerance, at most 1 on a fit that returns). All but `pi_min` are NaN on the reweighted and
  complete-case arms. `sampled_at_bound` counts the sampled free rows at the lower bound, read
  from the fit's weights C/pi*. Unsampled rows at the bound are inert (review 2), so this is
  the count a red case-cohort cell would be diagnosed on. The pilot table adds
  `sampled_bound_hit_share` and `sampled_at_bound_max`. A nonzero witness pins the count: case
  cohort, n = 1,000, seed 9210, has about 85 free rows at the bound and one sampled.
- **Comparator (B-1, decision 5).** The gated record keeps `pending_reference="txshift"`, with
  a `pending_reason` that names S3 as its own pairing study at n = 1,000 with GLM nuisances. The
  gated `regenerate.py` declares
  `Reference(image="cleverly-txshift:0.3.8", runner="txshift/run_txshift.R",
  extra_files=("study_harness.R",), ...)`, as `mtp-pricing-censored` does. The runner follows
  the harness contract (`study_arguments` / `study_stream` / `study_collect`, the 14 columns)
  and is a placeholder that S3 adapts. The runner-parity check skips it as a declared, unrun
  source. The n = 1,000 record names no comparator (`pending_reference=None`). `PAIRED_ELSEWHERE`
  gains `two-phase-tmle` only when S3 registers.

## S2 law, constants, predicted readings

The law (changed by design review 1, decision 1):

- `W1 ~ N(0,1)`, `W2 ~ Bern(0.4)`, and `M` is W1's band at ±0.5;
- `A ~ logit(-0.3 + 0.5 W1 + 0.5 W2)`;
- **`Y ~ logit(gamma + 1.2 A + 1.2 W1 + 0.6 W2)`**, where it was `0.8 A + 0.7 W1` before.

All arms adjust for (W1, W2, M1, M2). That keeps the outcome model correct under the population
and under every arm's sampling law, which is what makes the bias limits exact. Quadrature is
Gauss-Legendre with 200 nodes per band of M, on ±12 SD. The MC checks use 2 x 10^6 population
rows.

| constant | value (old law) |
| --- | --- |
| `gamma` (q0 = 0.10) | **-3.7774692177** (-3.1524196373) |
| truths ey1, ey0, ate, rr | **0.1350138744, 0.0518183493, 0.0831955251, 2.6055224871** (0.1289010720, 0.0647855380, 0.0641155340, 1.9896581247) |
| q0(1 \| m), m = 0, 1, 2 | **0.0165408964, 0.0629902844, 0.2293917397** (0.0374352307, 0.0833145688, 0.1832730030) |
| design-II control weight q̄(m) = q0 (1 - q(m)) / q(m) | 5.946, 1.488, 0.336 (2.571, 1.100, 0.446) |

**Set SDs** feed the noise control, at n = n1:

| | ey1 | ey0 | ate | log rr |
| --- | --- | --- | --- | --- |
| design I, J = 1 | 0.135096 | 0.138036 | 0.258791 | 3.512528 |
| design I, J = 3 | 0.093477 | 0.108838 | 0.191407 | 2.680575 |
| design II, J = 2 | 0.187230 | 0.122064 | 0.209664 | 2.571961 |

**i.i.d.-row SE ratio on design I**, `sqrt((V + E)/V)`:

| | ey1 | ey0 | ate | log rr |
| --- | --- | --- | --- | --- |
| J = 1 | **1.5590** | **1.1351** | 1.0556 | 1.0022 |
| J = 3 | **1.7297** | **1.1442** | 1.0673 | 1.0025 |

ey1 and ey0 are gated `inflated_se_control` cells, and ate and rr are reported. The ate ratio now
sits at the band's edge (1.056 and 1.067). The reading says so, and a reported ate ratio outside
the band is no finding.

**Design-II i.i.d.-row witness (`own_weights_iid`, new).** Design II is fitted at its own weights:
q0 on a case and q̄(m)/J on a control, in a column `w_own` proportional to the library's design-II
weights. The weights are held as fixed probability weights, so the point estimate is the
primary's, and the variance reads the rows as independent. Its exact ratio is
`sqrt(E_{m|1}[q0^2 E[D^2|1,m] + q̄^2 E[D^2|0,m]/J] / V_set)`:

| | ey1 | ey0 | ate | log rr |
| --- | --- | --- | --- | --- |
| new law | 1.1264 (reported) | 1.0597 | 1.0368 | 1.0046 |
| old law (the review's check) | 1.3827 | 1.1632 | 1.0383 | 1.0014 |

The old-law row reproduces the review's 1.383 and 1.163, which confirms the formula.

**The witness is reported on every target (design review 2's decision, made before any pilot).**
Its estimate is the primary's, so its SE is a fixed 1.126 times the primary's on ey1, and that
multiple is its reported quantity. Gated at 3,600 it would have had power 0.919, only 0.0017
above the 0.90 line, falling with the spread constant and with the primary's place in its band.
The gated design-II ey1 positive already detects the same defect with the same power.

**Power of the gated inflated-SE controls at R = 3,600 and C_FIT.** The interval must clear 1.07:

- design I ey0 at J = 1 (1.135): 0.976, a fixed multiple of its positive's ratio, so 0.89 at a
  primary of 0.99;
- design I ey0 at J = 3 (1.144): 0.995;
- every other gated inflated-SE control: about 1.

The design test requires at least 0.90 for each.

**S2's chance of a red or a non-failing control (N7).** With every cell calibrated, the chance
of at least one false red or one control that does not fail is about **6%**:
1 − 0.966 × 0.976 × 0.995, the twelve positives' family pass times the two ey0 controls' power.
Review 1's 4% counted the controls as about 1. With the witness gated it would have been about
14%. The declared reading in `case_control_known_prevalence.py` states the 6%, and the design
test checks it. S1's is about 3%, unchanged.

**Bias controls (exact limits).**

- **Unweighted on design I.** At J = 1 the biases are 0.444175, 0.307972, 0.136203 and -0.481527
  (log rr). At J = 3 they are 0.179412, 0.098789, 0.080623 and -0.221560. All 8 cells are gated,
  at 18 SD or more.
- **Design II with design-I weights.** The biases are +0.003463, -0.003436, +0.006899 and
  +0.093931 (log rr). The arm's SD per set comes from the law (`design_i_weights_sd`, N5). It is
  approximate, because it carries the weighted law's own P_f(A | W) and leaves out the term a
  misspecified g adds. The SDs are 0.104384, 0.104257, 0.197871 and 2.794055, so the standardized
  biases are **1.48, -1.47, 1.56 and 1.50** (0.83, -1.26, 1.47 and 1.63 over the primary's set SD,
  which is the review's table).
  - All four targets are gated (`DESIGN_II_BIAS_GATED` all True).
  - The pilot check reads the exact bias over the pilot's SD, as before. It also requires a
    measured |b| of at least 0.45 on the 2,000-draw pilot (`DESIGN_II_MEASURED_FLOOR`: 0.31
    plus 0.14, over six MC SEs of 1/sqrt(2000)). Review 2's Monte Carlo measured 1.42 to 1.56.
  - The deliberate-mutation witness: the old law's ey1 (0.27 of the arm's SD) is refused by the
    rule at any declared count.
- I could not run a scratch fit check of the approximate SD: a probe batch was refused in this
  session. The pilot's measured SD replaces it in the gating check anyway.

**Cost of the stronger law.** q̄ runs from 5.9 down to 0.34, against 2.6 down to 0.45 before.
Band 0 holds about 102 sets at n1 = 2,000 (26 at 500). The pilot reads the primary's calibration
under this spread.

**Cells:**

- **`interval_calibration`:** 12 gated cells × 3, plus 8 design-I iid cells (4 gated), plus 4
  witness cells (all reported), for 48 in all.
- **`design_bias`:** 8 unweighted cells plus 4 design-II cells, for 12 in all.
- **Support rows:** design I (`case_control`, iid) and design II (`case_control`, clustered),
  P1/P2. The witness arm matches neither, because it uses `weights=`, not `case_control=`.

## Sizing and the pilot's exit (both studies; S-2)

With a 400-draw pilot, `pilot_sigma` = 0.038, which is more than half the 0.07 half-band. Neither
predictive rule can size 8 or 12 cells, and the test asserts this. So each cell is sized at
target, using `mtp_study_tools.at_target` and `calibration_count` (moved there from S1, N4):

- the count is the smallest multiple of 400 with `cell_pass(1, R, c)^cells >= 0.95` and each
  cell at least 0.90;
- `c = max(C_FIT, pilot c)`;
- the ceiling is 6,000;
- at C_FIT this gives **R = 3,600** for both 8 and 12 cells.

The exit follows X99 plan Section 5, steps 1 to 3 and 5:

1. **Plug-in, reported.** `calibration_count` returns each cell's plug-in pass probability at
   its 400-draw ratio and does not read it. The `extend` list is gone.
2. **Unconditional extension.** Each pilot runs to `EXTENDED_PILOT_DRAWS = 2,000` draws per
   family or design, on the same stream (draws 400 to 1,999). There is no second extension. The
   CSV carries `se_ratio_first`, the 400-draw ratio, which is reported.
3. **Confirmation, per cell, Bonferroni over every leg.** Each cell has an SE-ratio leg and a
   coverage leg, each at level 1 - 0.01/legs:
   - S1 has 16 legs, so z = 3.42; S2 has 24 legs, so z = 3.53;
   - an SE-ratio leg is confirmed when `se_ratio ± z * bootstrap SD` excludes 1;
   - a coverage leg is confirmed when the Clopper-Pearson interval at the same level excludes
     0.95;
   - a calibrated family therefore confirms falsely with probability at most 0.01;
   - `test_no_pilot_cell_is_a_confirmed_departure` fails on a confirmed departure;
   - unconfirmed cells run at the declared R.
4. **Bias legs.** A primary cell whose pilot |b| exceeds 0.128 (`bias_leg_bound(1200)`, where
   equivalence power is 0.95) is flagged and read on the 2,000 draws:
   - it is confirmed when `|b| - z_B / sqrt(2000)` still exceeds 0.128, with z_B one-sided at
     1 - 0.01/cells;
   - a confirmed cell is diagnosed before the declaration;
   - a flagged but unconfirmed cell runs as declared, and a red bias leg is then routed as a
     red with no defect is.
5. **Exits.** The exits are a code fix (rerun the pilots on a fresh stream) or a design change
   under a fresh declaration. A confirmation is never answered by raising R.

I adopted step 4 of X99 (the dispersion stops) only through `c = max(C_FIT, pilot c)`: the count
takes a heavier pilot spread up to the ceiling. The test checks two deliberate mutations:

- a 2.94-SD departure (1.05 at SD 0.017) clears 2.576 but not the Bonferroni 3.42, so it is not
  confirmed;
- coverage of 0.94 holds 0.95 at 2,000 draws, while 0.925 does not.

**Failures (S-4).** Both pilots catch a failed arm in `one()`. They record `failed`, the error
class and the message, and the draw's other arms go on. The tables carry `failures`,
`failure_rate` and `failure_errors` per arm. A design test requires every arm's rate to be below
`FAILURE_BOUND` = 0.01. S1's table also carries:

- `bound_hit_share` (draws with any free row at the bound);
- `bound_share_mean` and `bound_share_max`;
- `step_cap_share` (draws whose tilt ran to `MAX_TILT_STEPS`);
- `tilt_score_max`.

In the runners and the property loops, the RM39 convention stands: a recordable failure costs
the draw one replicate of its scenario under `failure_bound`. The law's `fit` re-raises a
failure unchanged, with `add_note` naming the arm. Wrapping it in a new exception would make a
library error unrecordable, because `recordable` reads the innermost frame, and would stop the
run.

## Pilot commands (written, not run)

```
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1        # all five are required (N3)
# S1: 2,000 draws per family, unconditionally (the default --last is 1,999)
python -m tests.studies.two_phase_tmle_pilot --raw <scratch>/s1-pilot --family shift --jobs <cores> [--first r0 --last r1]
python -m tests.studies.two_phase_tmle_pilot --raw <scratch>/s1-pilot --family case_cohort --jobs <cores>
python -m tests.studies.two_phase_tmle_pilot --raw <scratch>/s1-pilot --summarize   # writes tests/studies/two_phase_tmle_pilot.csv
# S2: 2,000 samples per design
for d in design_i_j1 design_i_j3 design_ii_j2; do
  python -m tests.studies.case_control_known_prevalence_pilot --raw <scratch>/s2-pilot --design $d --jobs <cores>
done
python -m tests.studies.case_control_known_prevalence_pilot --raw <scratch>/s2-pilot --summarize
```

Then run the design tests. They name `CALIBRATION_REPLICATES` and `BOOSTER_BIAS_GATED`, check
`DESIGN_II_BIAS_GATED` and the measured floor, and fail on any of these:

- a confirmed departure;
- a confirmed bias-leg shortfall;
- an arm whose failure rate reaches the bound.

## Smokes (2 replicates, at f67cab91 and e6a927a9)

The smokes used `python -m tests.canonical.<dir>.regenerate --replicates 2 --output <scratch>`,
with all five thread variables at 1. At `--replicates 2` the driver skips the property study.

| runner | result |
| --- | --- |
| `two_phase_tmle` (gated) | It starts now (B-1). The primaries fit (2 draws × 2 families × 4 arms, about 30 s wall) and the driver writes the artefacts and the harness. It then refuses at the independent performance gates, as any gated record does at 2 replicates. The pending comparator is reported: "no reference process runs". The first smoke at f67cab91 stopped at the manifest, because the configuration named `n`; e6a927a9 fixes that. |
| `two_phase_tmle_small` | Passes (exit 0, 13 s). It wrote 7 artefacts and a manifest, with no comparator block and an empty `reference_sha256`. |
| `case_control_known_prevalence` (gated) | The fits run end to end, then the run refuses at the performance gates at 2 replicates, as above. |
| `case_control_known_prevalence_small` | Passes (exit 0). It wrote 6 artefacts and a manifest. |

The harness readings in the smoke:

- **Gated S1 (n = 4,000):** no bound hits. Tilt steps run 5 to 23, and `tilt_score` is at most
  3e-7.
- **Small record (n = 1,000), case-cohort family:**
  - the tilt leaves 3% to 11% of free rows at the lower bound;
  - `pi_min` equals the bound, 5/(sqrt(n) log n) = 0.0229;
  - every augmented arm runs to the 25-step cap;
  - `tilt_score` reaches 0.50 of its tolerance on the booster.

These are exactly the readings S-4 asked the harness to record.

## Estimated CPU cost (single-thread process time, measured on this container)

**S1:**
- **Per fit at n = 4,000.** Augmented shift is about 6 s; the 320-bin known density dominates.
  Every other shift arm is about 1.3 s, and case-cohort arms are 0.01 to 0.17 s.
- **Per shift draw.** One draw fitting all 7 arms is about 23.5 s. One fitting the 4 primary
  arms is about 19.5 s. The 4 shift calibration cells share the same draws.
- **Pilot, now 2,000 draws (S-2):** about 13 h on shift, of which the extension past 400 is
  about 10.4 h; case-cohort is under 0.5 h.
- **Primary:** about 6.5 h on shift; case-cohort is about 0.1 h.
- **Calibration at R = 3,600:** about 23.5 h on shift and about 0.4 h on case-cohort. At the
  6,000 ceiling, about 39 h.
- **Reporting record, n = 1,000:** about 2.7 h on shift (8 s per draw).
- **Total:** about 46 CPU-h at R = 3,600, or about 62 at the ceiling. The pilot extension adds
  about 10.4 h; the plan estimated 20 to 40. Per shift calibration cell, about 5.9 h of the 23.5. Per case-cohort cell, about 0.1 h.
- **Cost lever:** `DENSITY_BINS` (320). I did not change it.

**S2:**
- **Per sample:** about 0.1 to 0.4 s with all arms, including the rejection draw.
- **Phases:** pilot at 2,000 about 0.6 h (an extra arm, the witness), primary about 0.2 h,
  calibration at 3,600 about 1.1 h, and the reporting record about 0.1 h.
- **Total:** about 2 to 2.5 CPU-h, against the plan's 5.

## Placement ("Where a study runs")

Neither study has an R phase. S3 (`txshift`) is R, so it runs locally and blocks nothing.

- **S1:** about 46 CPU-h of work. The declared run (`declared_run`) has no `--shard`, so it is
  one runner. With 4 cores the declared run is about 9 to 10 h of wall time plus about 1 h of setup, which
  is under the 24-hour limit. The pilot (about 13 h) can be split by `--first/--last`. **Cloud expected**,
  unless the local queue is idle and its measured rate beats this. That needs the local Study
  queue's latest rate, which I don't have.
- **S2:** about 2 CPU-h. It runs anywhere in under an hour on 4 cores. Local if the queue can
  start it within an hour without Eric, otherwise cloud on the same runner after S1's pilot.

The smoke rates (step 3) replace these process-time estimates before briefing.

## Remediation (design review 1)

| finding | change | where |
| --- | --- | --- |
| B-1 | The txshift `Reference` is declared in S1's gated regenerate, with a placeholder Dockerfile and a harness-compliant `run_txshift.R`. The small record names no comparator. `pending_reason` names S3 as its own pairing study. S1's smoke now starts. | f67cab91; e6a927a9 for the manifest's `n` |
| S-1 | The law changes to (1.2, 1.2, 0.6), and every S2 constant is recomputed. All four design-II targets are gated, at 1.47 to 1.56 of the arm's SD. A measured pilot floor of 0.45 is added. The design-II witness is added, with ey1 gated at 1.126 (power 0.92). | f67cab91 |
| S-2 | The X99 exit: an unconditional 2,000-draw pilot with the plug-in reported, Bonferroni confirmation over the SE and coverage legs, and a confirmation rule for the bias leg. | f67cab91 |
| S-3 | Six pinned support rows, with a test of all routes and a mismatching-learner negative case. | f67cab91 |
| S-4 | The tilt harness columns, per-arm failure capture in both pilots, a failure-rate test against `FAILURE_BOUND`, and an arm note on a fit failure under the RM39 convention. | f67cab91 |
| N1 to N6 | N1 predicted efficiency 1.000; N2 approximate label; N3 five thread variables; N4 shared sizing tools; N5 arm SD from the law; N6 deviations in `plan.md` Section 5 (uncommitted). | f67cab91; plans repo |

## Design review 2 (verdict: run pilots)

The changes are in one new commit on top of e6a927a9; the SHA is in the handback.

- **Decision:** `OWN_WEIGHTS_GATED` is all False, so every witness cell is `__reported`. The
  test asserts this.
- **N1:** the measured floor is justified on the 2,000 draws it is read on.
- **N2:** the txshift runner's header says that S3 sets every nuisance argument, since txshift
  has no GLM density route.
- **N3:** the `sampled_at_bound` harness column and its pilot columns, with a nonzero witness.
- **N4:** the n = 1,000 record declares, before its run, that refusals are expected and
  reported with their rate.
- **N6:** five thread variables in every stage-2 README command.
- **N7:** the 6% figure, in the reading and above.
- **N5** (fold the plan deviations into plan.md Rev 6.3) is left to the coordinator, as
  instructed.
