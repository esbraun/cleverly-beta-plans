# X7 pilot reading (S1 `two-phase-tmle`, S2 `case-control-known-prevalence`)

**Pilot.** It ran at cleverly-tmle 385d0baf on four cloud runners, using plans branches
`claude/x7-pilots-A` to `-D` (fac8424d, d0378629, 822b7611 and d788902b). It covers 2,000 draws
per S1 family and per S2 design, on the declared pilot streams.

**Merge.** The raw directories were merged in scratch:

- every family and design holds replicates 0 to 1,999, each exactly once;
- no line was cut short;
- one arm failed: case-cohort draw 743, `augmented_booster`, `CapabilityError`, the tilt not
  solved in 25 steps at 1.79 times tolerance. The failure is kept. At c56b23e6 the library raises
  `DataError` for this failure (see "Blocker", now resolved).

**Commit.** The CSVs are in cleverly-tmle **675ca165** (`tests/studies/two_phase_tmle_pilot.csv`
and `tests/studies/case_control_known_prevalence_pilot.csv`). That commit also sets
`BOOSTER_BIAS_GATED["shift"] = True`, which the declared rule names (below).

**Design tests at 675ca165.** Both design tests pass with nothing skipped: 63 passed. Every
pilot check now runs, and none failed. The wider targeted run passed 1,851, with 1 skip (the
unrun txshift runner).

## Case-cohort re-pilot at the 200-step cap (supersedes the case-cohort rows below)

**Run.** The re-pilot ran at cleverly-tmle 0bbdd182, on plans branch `claude/x7-cc-repilot`
(ce57ad71): 2,000 draws on the declared stream, 0 failed arms, 4.7 min on 4 cores. It used NumPy
2.5.4; the original pilot used 2.5.5.

**Summary.** It was built from a fresh raw directory holding only the runner A to D shift files
and the re-pilot's case-cohort file (N3). The new CSV is committed at **cf4e6f22**. The shift
rows are byte-for-byte the same as before. Only the case-cohort augmented rows moved in their readings; the other four case-cohort rows changed in `mean_seconds` (fit timing) only.

| cell | SE ratio (25 → 200) | plug-in at 3,600 | coverage | standardized bias | failures | at the cap (200) | largest tilt score / tolerance |
| --- | --- | --- | --- | --- | --- | --- | --- |
| augmented_declared_case_cohort | 0.99787 (+3e-6) | 0.997 | 0.9500 | 0.0077 | 0 | 0.0000 | 1.4e-5 |
| augmented_parametric_case_cohort | 0.99795 (+7e-6) | 0.997 | 0.9510 | 0.0078 | 0 | 0.0005 | 0.0025 |
| augmented_booster_case_cohort | 0.99940 (+3.9e-4) | 0.997 | 0.9465 | 0.0127 | **0** (was 1) | 0.0055 | 0.00024 |

**The re-read against the declared rules.** Nothing changes a rule or a threshold.

- **The spread constant c.** The booster's implied c falls from 1.0777 to 1.0574. The largest
  implied c over the eight gated cells is now 1.0574, below C_FIT, so c = **C_FIT = 1.0692**
  (it was 1.0777).
- **Plug-ins at 3,600.** The shift cells move only because c moved:
  - augmented shift cells: 0.970, 0.971 and 0.983;
  - `reweighted_declared_shift`: 0.888;
  - case-cohort augmented cells: 0.997;
  - `reweighted_declared_case_cohort`: 0.930.

  The product is 0.757, reported only. The family pass at r = 1 is 0.977.
- **Confirmations.** There are none on either leg. The largest |z| is still 1.52
  (`reweighted_declared_shift`), against 3.42.
- **Bias legs.** None is flagged. The largest |b| is 0.0127, against 0.128.
- **Booster rule.** Shift reads 0.959, so it is gated. Case-cohort reads 0.228, so it is
  reported. Both are unchanged: the reweighted arms have no tilt.
- **Failure rates.** Every arm has 0 failures, against the 1% bound.
- **Step-cap share at 200.** It is 0 on shift, and 0, 0.0005 and 0.0055 on the case-cohort
  augmented arms. These are draws that used every step, and all of them solved. Per N3, they
  are not compared with the 0.31 to 0.37 measured at 25.
- **Sampled rows at the bound.** On the case-cohort augmented arms, sampled rows sit at the
  bound in 0.2%, 0.25% and 1.75% of draws.
- **Declared R.** `at_target(1.0692, 8)` is **3,600**, unchanged, and S2 is unchanged at 3,600.
- **Design tests at cf4e6f22.** Both pass: 42 and 28, 70 in all, with 0 skipped.

The case-cohort rows in the tables below are from the 25-step cap. They are kept as the record
of 385d0baf. The c, plug-in and family-pass lines in the S1 section below are superseded by this
section.

## Calibration cells: plug-in (reported), confirmation (read)

Each row gives:

- the SE ratio on 2,000 draws, its bootstrap SD, and z = (r − 1)/SD;
- the plug-in pass probability at the declared count, at 2,000 draws and at the first 400;
- the coverage, with its Clopper-Pearson interval at level 1 − 0.01/legs.

The Bonferroni z is 3.42 for S1 (16 legs) and 3.53 for S2 (24 legs).

### S1 (8 cells; c = max(C_FIT 1.0692, pilot 1.0777) = 1.0777)

| cell | r (2,000) | SD | z | plug-in (2,000) | r (400) | plug-in (400) | coverage | CP interval |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| augmented_declared_shift | 1.0139 | 0.0158 | +0.88 | 0.967 | 1.0292 | 0.739 | 0.9485 | [0.930, 0.964] |
| augmented_parametric_shift | 1.0137 | 0.0157 | +0.87 | 0.968 | 1.0291 | 0.741 | 0.9470 | [0.928, 0.963] |
| augmented_booster_shift | 1.0107 | 0.0161 | +0.67 | 0.982 | 1.0246 | 0.840 | 0.9445 | [0.925, 0.960] |
| reweighted_declared_shift | 0.9778 | 0.0146 | −1.52 | 0.883 | 1.0129 | 0.972 | 0.9455 | [0.926, 0.961] |
| augmented_declared_case_cohort | 0.9979 | 0.0164 | −0.13 | 0.996 | 1.0432 | 0.321 | 0.9500 | [0.931, 0.965] |
| augmented_parametric_case_cohort | 0.9979 | 0.0164 | −0.13 | 0.996 | 1.0435 | 0.311 | 0.9510 | [0.932, 0.966] |
| augmented_booster_case_cohort | 0.9990 | 0.0170 | −0.06 | 0.997 | 1.0397 | 0.423 | 0.9465 | [0.927, 0.962] |
| reweighted_declared_case_cohort | 0.9810 | 0.0165 | −1.15 | 0.925 | 1.0184 | 0.931 | 0.9460 | [0.927, 0.962] |

- **Confirmed departures:** none on either leg. The largest |z| is 1.52, against 3.42.
- **Plug-ins.** Both are reported only. The family product of the 2,000-draw plug-ins is 0.74,
  and the weakest cell is reweighted_declared_shift at 0.88. Note that the 400-draw plug-ins
  would have flagged six of the eight cells, all of which the 2,000 draws read as calibrated.
  That is the S-2 trigger the extension replaced.
- **Family pass at r = 1, R = 3,600 and c = 1.0777:** 0.974.

### S2 (12 cells; c = max(1.0692, pilot 1.0717) = 1.0717)

| cell | r (2,000) | SD | z | plug-in (2,000) | r (400) | plug-in (400) | coverage | CP interval |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| design_i_j1 ey1 | 0.9920 | 0.0152 | −0.53 | 0.990 | 1.0040 | 0.995 | 0.9495 | [0.930, 0.965] |
| design_i_j1 ey0 | 0.9938 | 0.0154 | −0.40 | 0.993 | 1.0566 | 0.065 | 0.9500 | [0.931, 0.966] |
| design_i_j1 ate | 0.9929 | 0.0150 | −0.47 | 0.992 | 1.0308 | 0.700 | 0.9480 | [0.928, 0.964] |
| design_i_j1 rr | 0.9958 | 0.0150 | −0.28 | 0.995 | 1.0452 | 0.270 | 0.9495 | [0.930, 0.965] |
| design_i_j3 ey1 | 0.9894 | 0.0153 | −0.70 | 0.983 | 0.9787 | 0.899 | 0.9485 | [0.929, 0.964] |
| design_i_j3 ey0 | 0.9790 | 0.0151 | −1.39 | 0.904 | 0.9774 | 0.880 | 0.9435 | [0.923, 0.960] |
| design_i_j3 ate | 0.9815 | 0.0154 | −1.20 | 0.934 | 0.9705 | 0.736 | 0.9470 | [0.927, 0.963] |
| design_i_j3 rr | 0.9799 | 0.0152 | −1.33 | 0.915 | 0.9692 | 0.700 | 0.9450 | [0.925, 0.961] |
| design_ii_j2 ey1 | 1.0043 | 0.0169 | +0.25 | 0.995 | 0.9840 | 0.955 | 0.9560 | [0.938, 0.971] |
| design_ii_j2 ey0 | 1.0174 | 0.0152 | +1.15 | 0.944 | 1.0424 | 0.349 | 0.9580 | [0.940, 0.972] |
| design_ii_j2 ate | 1.0323 | 0.0166 | +1.95 | **0.659** | 1.0237 | 0.862 | 0.9555 | [0.937, 0.970] |
| design_ii_j2 rr | 1.0400 | 0.0164 | +2.43 | **0.421** | 1.0555 | 0.077 | 0.9565 | [0.938, 0.971] |

- **Confirmed departures:** none on either leg. The largest is design-II rr, at z = 2.43 against
  3.53.
- **Plug-ins.** They are reported only, and the family product is 0.19. **Reported risk:** the
  design-II ate and rr ratios lean conservative (1.032 and 1.040). Their plug-ins at 3,600 are
  0.66 and 0.42, the only cells below 0.90 by much.
  - Under the declared rule they run at 3,600 unconfirmed.
  - If the true ratios are near the pilot's, one of them reading red (above 1.07) has a real
    chance, about 0.4 to 0.6.
  - The declared reading routes such a red with no defect to `publication_policy="reporting"`
    under `X7-case-control-finite-sample`.
- **Family pass at r = 1, R = 3,600 and c = 1.0717:** 0.965.

## Bias legs (primary, 1,200 draws; flag above 0.128)

| study | largest pilot \|b\| among the gated cells | flagged | confirmed |
| --- | --- | --- | --- |
| S1 | 0.0128 (augmented_booster_case_cohort) | none | none |
| S2 | 0.0935 (design_i_j1 ey1) | none | none |

## Controls

**Booster bias control (`booster_bias_gated`: gated iff |b|/SD ≥ 0.5 and power ≥ 0.90 at 3,600).**

| family | pilot \|b\|/SD | power at 3,600 | decision |
| --- | --- | --- | --- |
| shift | 0.959 | 1.00 | **gated** `design_bias` control. 675ca165 sets `BOOSTER_BIAS_GATED["shift"] = True`. |
| case-cohort | 0.228 | 0.00005 | reported, unchanged |

The shift booster's reweighted arm also has an SE ratio of 1.62 and covers 0.985 (reported).

**Design-II bias floor (measured |b| ≥ 0.45; exact bias over the pilot SD must be gated).**

| target | measured \|b\| | exact bias / pilot SD | gated | pilot SD / approximate SD |
| --- | --- | --- | --- | --- |
| ey1 | 1.579 | 1.538 | yes | 0.964 |
| ey0 | 1.512 | 1.513 | yes | 0.974 |
| ate | 1.635 | 1.615 | yes | 0.966 |
| log rr | 1.579 | 1.553 | yes | 0.968 |

All four pass, by more than three times the floor. The law's approximate SD runs about 3% high,
on the conservative side, as review 2's Monte Carlo found.

**Other controls (no declared pilot check).**

| control | exact | pilot | power at 3,600 at the pilot ratio and c |
| --- | --- | --- | --- |
| S1 parametric shift, inflated SE | 1.528 | 1.515 | 1.00 |
| S1 complete case, shift and case-cohort (bias) | 9.8, 3.5 SD | 9.12, 3.43 SD | 1.00 |
| S2 iid_rows ey1, J = 1 and J = 3 | 1.559, 1.730 | 1.543, 1.710 | 1.00 |
| S2 iid_rows ey0, J = 1 | 1.135 | 1.128 | 0.933 (0.975 at the exact ratio) |
| S2 iid_rows ey0, J = 3 | 1.144 | **1.120** | **0.83** (0.995 at the exact ratio) |
| S2 unweighted, 8 cells | 4.7 to 77 SD | | 1.00 |

- **Reported risk.** The J = 3 ey0 iid control is a fixed multiple of its positive's ratio. That
  positive read 0.979, so the control reads 1.120, and its power at that reading is 0.83.
- The gate is declared on the exact ratio, and nothing moves. But if the positive's true ratio
  is near its pilot value, the chance that this control does not fail is about 17%, not 0.5%.
- That raises S2's designed chance of a red or non-failing cell from about 6% to about 25%, with
  the twelve positives calibrated and the two design-I `ey0` controls at their measured ratios:
  1 − 0.965 × 0.933 × 0.834 = 0.249, against 1 − 0.965 × 0.976 × 0.995 = 0.063. The whole rise
  comes from these two controls. If the positives also sat at their pilot plug-ins (family
  product 0.19), the design-II ate and rr cells would add far more. "The S2 control-power risk"
  below sets out what the declared rules say.

## Failures, bound hits and the tilt cap

| arm (S1) | failures / 2,000 | \|draws with any free row at the bound\| | mean / max share of free rows at the bound | draws with a **sampled** row at the bound | most sampled rows at the bound | draws at the cap (`step_cap_share`; cap 25 at 385d0baf) | largest tilt score / tolerance |
| --- | --- | --- | --- | --- | --- | --- | --- |
| augmented_declared_shift | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 0.000 |
| augmented_parametric_shift | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 0.000 |
| augmented_booster_shift | 0 | 0.021 | 0.00006 / 0.0093 | 0 | 0 | 0 | 0.000001 |
| augmented_declared_case_cohort | 0 | 0.430 | 0.0024 / 0.035 | 0.0020 (4 draws) | 1 | 0.307 | 0.50 |
| augmented_parametric_case_cohort | 0 | 0.422 | 0.0024 / 0.034 | 0.0025 (5 draws) | 1 | 0.317 | 0.23 |
| augmented_booster_case_cohort | **1** (0.0005) | 0.500 | 0.0079 / 0.055 | 0.017 (34 of 1,999) | 1 | 0.373 | 0.87 |

- **Failure rates.** Every arm of both studies is below the 1% bound, and every other S1 and S2
  arm has 0 failures. The worst is the case-cohort booster, at 1 in 2,000.
- **Bound hits.** On the case-cohort family the hits are mostly inert unsampled rows, as review 2
  found. A sampled control reaches the bound in 0.2% to 1.7% of draws, never more than one row
  per draw. The shift family is clean.
- **The step cap (design review 3, M1).** The cap bound, not the sample.
  - A third of the case-cohort draws (0.31 to 0.37) reached the old 25-step cap, mostly solved but
    not settled.
  - The one non-solve, draw 743, solves at 50 steps.
  - Rows clipped at the lower bound slow the tilt; they do not put a floor under its scores.
  - At cleverly-tmle 0bbdd182 the cap is 200. Draw 743 then solves at 5e-5 of its tolerance, and
    on the first 40 case-cohort draws the augmented estimates move by at most 7e-4 of an SE.
  - **The shift family is unaffected.** It never reached the cap, and draws 0 to 3 refit
    bit-identically.
  - The case-cohort family is re-piloted at 0bbdd182 (`runner-brief-cc-repilot.md`). Its rows in
    this reading are from the 25-step cap until that re-pilot is read.
  - **The cap column changes meaning (review 4, N3).** `step_cap_share` counts the draws at
    `MAX_TILT_STEPS`, whatever it is when the pilot runs. Above it reads against 25. After the
    re-pilot it reads against 200: the draws that use every step, solved or not. The old and the
    new case-cohort shares are not the same quantity, so they are not compared.
  - **Summarizing the re-pilot (N3).** `read_raw` lets a file that sorts later overwrite a key.
    So summarize from a fresh raw directory holding only two things: the runner A to D shift
    files, and the re-pilot's case-cohort file. No old case-cohort file goes in.
  - **The SEs move too (review 4, N4).** The cap moves the standard errors of the capped
    case-cohort fits, not only their estimates. On draw 743 the declared arm's SE moves by
    +0.11% and the parametric arm's by +0.09%. The re-read of c, which comes from
    `augmented_booster_case_cohort`, covers this.

### Blocker for the declared run: the one failure's class stops the run (resolved)

**Diagnosis revised (design review 3, M1).** The non-solve was the 25-step cap, not the sample
(see "The step cap" above). The `DataError` class stays, for a tilt that still does not solve.
The message no longer blames lower-bound rows. The cap is now 200, at 0bbdd182.

**Resolved at cleverly-tmle c56b23e6** ("Raise DataError when the sampling tilt does not solve").
The coordinator ruled this a misclassification: the non-solve is a numerical failure on this
sample, as a Newton fit that does not converge is (`learners/parametric.py`, which raises
`DataError`). The tilt now raises `DataError` with the same message, and `DataError` is in
`RECORDED`. So a non-solve costs its replicate under `failure_bound` and the run goes on.

- **Tests.** A T-A2 test checks that the error is a recordable `DataError`. A design test refits
  pilot draw 743 through the declared primary loop: it records one `fitting_failure` and keeps
  the other draw, and a mutation back to `CapabilityError` stops the loop.
- **Why no study number moves.** The pilot's `one()` already caught every exception per arm and
  counted this failure against its arm. The pilot CSVs, the 1-in-1,999 rate, the declared R and
  every threshold, seed, law and reading are unchanged.
- **Small record.** At 2f2ef490 its docstring calls these failures recorded `DataError`s rather
  than refusals. Nothing else in it changed.

The original analysis follows.

The tilt's non-solve raises `CapabilityError`. `cleverly.validation._failures.FATAL` lists
`CapabilityError`, so `recordable()` returns False. In the declared run's replication loop such
an error **stops the run**; it is not recorded against `failure_bound`. I confirmed this:
`recordable(CapabilityError(...))` is False.

- **Gated record.** At the pilot rate of 1 in 2,000 per case-cohort booster fit, the record makes
  4,800 such fits (1,200 primary and 3,600 property). The expected count is 2.4, so the chance of
  at least one, and of the run stopping, is about 0.91.
- **n = 1,000 record.** It is worse: review 2 probed 1 refusal in 10 booster draws there.

The pilot recorded the failure only because its `one()` catches every exception per arm. The
declared failure accounting assumed such a fit would cost one replicate. That holds only if the
error is recordable. Nothing was changed. This needs a decision before the declared runs:

1. **Make the tilt's non-solve recordable.** It is a numerical failure, not a capability
   refusal, so the library could raise a recorded class, for example a `DataError`-type or
   convergence error. That is a library change with its own review, and it moves no study
   number.
2. **Leave the library as it is.** Accept that a stop is a red to diagnose, and re-run from the
   checkpoints. That would answer a failure by re-running, which the reading forbids.

I recommend option 1. **The declared-run brief is drafted on HOLD until it lands.** (Option 1
landed at c56b23e6, and the brief's hold is lifted.)

## The S2 control-power risk (for the reviewer; nothing changed)

**What was measured.** The design-I `iid_rows` `ey0` controls are gated `inflated_se_control`
cells. Each one reads its positive's SE ratio times a fixed multiple, `IID_SE_RATIO` (1.135 at
J = 1, 1.144 at J = 3). They are declared gated because that exact multiple leaves the band
(`IID_GATED`: ratio above 1.10).

| control | exact ratio | positive's pilot ratio (2,000) | control's pilot ratio | power at 3,600 at the exact ratio | at the measured ratio |
| --- | --- | --- | --- | --- | --- |
| design I, J = 1, `ey0` | 1.135 | 0.9938 | 1.128 | 0.976 | 0.933 |
| design I, J = 3, `ey0` | 1.144 | 0.9790 | 1.120 | 0.995 | **0.83** |

The J = 3 positive's 0.979 is not a confirmed departure: z = −1.39 against 3.53. Its 2,000-draw
plug-in is 0.904. If the positive's true ratio is near that value, the control fails to fail
with probability about 0.17. Then S2's chance of at least one false red or one non-failing
control is about 25%, against the declared 6% (above).

**What the declared rules say.**

1. **There is no pilot-stage power rule for these controls.** The declaration checks their power
   once, before the pilot: at the exact ratio and the shared spread constant
   (`test_the_controls_have_power`), against the 0.90 floor (`DESIGN_II_POWER_FLOOR`). Both
   controls pass that check (0.976 and 0.995). Three other controls do have rules re-read on the
   pilot:
   - the S1 booster bias control (`booster_bias_gated`);
   - the design-II bias floor (`DESIGN_II_MEASURED_FLOOR`, 0.45);
   - the unweighted controls at the pilot spread.

   No rule says that a gated inflated-SE control whose measured power falls below 0.90 becomes
   reported, or that it is re-sized. The guide's "Power cells" rule asks for exact-law power at
   the declared floor before the declaration commit, and that holds.
2. **The pilot's exit governs the positives only.** An unconfirmed positive runs at the declared
   count. So the J = 3 `ey0` positive runs at 3,600, and its control stays gated on the exact
   multiple.
3. **The declared reading of the run.** "A control that does not fail is a design defect." It
   is diagnosed, and no band, law or count changes. No red cell is re-run on new seeds. The
   declaration already names this dependence: at J = 1 the docstring gives "power 0.98, a fixed
   multiple of its positive's ratio, so 0.89 at a primary of 0.99".
4. **Changing the gate now is a design change, not an application of a rule.** Making the
   control reported-only, or adding a pilot-stage power check, would need a design review before
   the declared run (`guide/studies.md`, "Design review"). Design review 2 set a precedent: it
   made the design-II `own_weights_iid` `ey1` witness reported-only at power 0.92 with thin
   slack. That decision was taken before the pilot, on exact-law power.

**Decided (design review 3): option (a).** The controls stay gated as declared, and the risk is
accepted at its stated size. Nothing changes. A non-failing control reads as declared: a design
defect, diagnosed.

**Options for the reviewer, as put.**

- (a) **Keep as declared.** Accept the roughly 17% chance that the J = 3 control does not fail.
- (b) **Make both design-I `ey0` `iid_rows` controls reported-only.** The `ey1` controls stay
  gated at power 1.00.
- (c) **Declare a pilot-stage power rule** for gated inflated-SE controls at the measured ratio,
  with the floor at 0.90, and apply it.

Nothing was changed.

## Declared R

| study | gated cells | c used | at_target | declared R (ceiling 6,000) | `CALIBRATION_REPLICATES` | primary |
| --- | --- | --- | --- | --- | --- | --- |
| S1 `two-phase-tmle` | 8 | 1.0777 | 3,600 | **3,600** | 3,600 (unchanged) | 1,200 per family |
| S2 `case-control-known-prevalence` | 12 | 1.0717 | 3,600 | **3,600** | 3,600 (unchanged) | 1,200 per design |

Both design tests' `test_the_calibration_count_meets_the_pilot_rule` pass.

## Measured cost (pilot means, per draw, CPU seconds)

| | all 7 S1 arms / all S2 arms | S1 primary arms (4) / S2 primary arm |
| --- | --- | --- |
| S1 shift | 29.0 | 24.0 |
| S1 case-cohort | 0.54 | 0.40 |
| S2 design I, J = 1 / J = 3 / design II | 0.10 / 0.14 / 0.12 | 0.04 / 0.06 / 0.05 |

The pilot's throughput was 500 shift draws in 57 to 70 minutes on 4 cores, about 430 to 525
draws an hour. That matches the 494 an hour from the probe.
