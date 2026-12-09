# X132 Part C: declaration of `inverse-weight-calibration-families`

Rev 1, 2026-12-09. Declared at tmle `claude/project-thread-ht43c5` `36c4ae3265`:
`tests/studies/inverse_weight_calibration_families.py` (the module docstring holds the group
table), `inverse_weight_calibration_families_properties.py`, `_inverse_weight_families_laws.py`,
`tests/canonical/inverse_weight_calibration_families/regenerate.py`,
`tests/unit/test_inverse_weight_calibration_families_declared_design.py` (21 pass) and
`..._families_design.py` (15 pass). Pilot inputs: P0-C (`tests/studies/inverse_weight_calibration_families_p0c.json`)
and the probes on `PROBE_STREAM` (`probe-C/`, section 5). `DECLARATION_PENDING` is cleared; the
runners wait for this review. Brief to follow (`brief-declared-C.md`).

## 1. What changed since plan C 5.1 and P0-C

1. **The mediation compatibility member is retested as h calibration (Eric, card 2026-12-09).**
   P0-C chose the gap `h/g - 1` on a chi-square sandwich. On learned fits it over-alarmed (19 of
   400 correct GLM fits). The gap's own influence function is zero: `sum c (h - g) = sum c (1A -
   g) - sum c (1A - h)`, so it reads only the fits' errors. The member now tests `sum w (1{A = a*}
   - h(a*)) / g(a*)` on groups of `g(a*)`, a ratio member on Part B's redraw, exact on the oracle
   scores. With the treatment member it covers the same claim (h averaged over the mediators is g).
   Probe: F-S 5 of 800 any; D-S-c 78 of 80.
2. **A bug in every member's groups, fixed in the library (tmle b3926b01).** Groups ranked the
   cross-fitted scores across folds. With discrete covariates, each fold's score for a covariate
   cell is the other folds' cell estimate, which moves against the fold's own labels, so pooled
   decile edges split a cell by fold against its labels. Correct logistic fits were flagged about
   30% of the time at 0.05 in simulation, and 19% on the CL F cell. Groups are now cut within each
   fold on the score's within-fold mid-rank (`fold_key`), and both cumulative recorders cut each
   fold's own `log Omega` edges. Witness `test_cross_fitted_scores_are_binned_within_their_folds`
   (pooled edges split a cell; within-fold edges never do). Every learned and detection probe below
   ran after the fix. Parts A and B are affected too (section 6).
3. **Detection groups plant overconfident fits.** A learner that omits a covariate stays calibrated
   on its own score, so most omitted-covariate controls were blind. Detection groups now scale the
   logit (`Sharpened`, x2) or the Cox predictor (`CoxScaled`: x2 survival, x6 CL censoring). D-S-c
   keeps an omission (`h` without `W1`, which moves `g`) because the compatibility member reads it
   directly, at n = 4,000. D-CL-a keeps the treatment model without `L`. D-CL-c moved from x4 to x6:
   x4 read 173 of 200 against the 0.80 floor and sized D-CL-c at 8,800 keys (48 CPU-h); x6 reads 80
   of 80.
4. **Size groups fit on each law's own terms.** F-AT and F-AT-pooled fit `TermsLogistic`
   (treatment, missingness); F-CL fits the treatment on the law's visit terms (`VisitTerms`) with
   main-terms Cox censoring. The default and spline learners are readings (R-CL, R-AT, R-AT-c).
   After the fold fix they read 5/200, 7/200 and 16/200.
5. **F-CL carries the size ceiling 0.075, not the rule ceiling 0.05 (question 1).** Its correct-fit
   rate is 24 of 600 (0.040) over 16 members on visit-wise learned fits. A 0.05 ceiling needs the
   99% upper bound below 0.05, which the pilot's posterior cannot reach (pass probability 0.44 at
   2,000 keys, 0.79 at 32,000). The other F cells keep 0.05 (their rates are 0.005 to 0.023).
   The design test pins the exemption by name (`SIZE_CEILING_FITS`).
6. **The tie seam reads a coarse law.** M-CS-tie on law `ties` (cells of 0.01) could not show the
   seam. Law `coarse` (cells of 0.29, censoring hazard 0.30) at n = 12,000 reads 63 of 64 (T-CS).
7. **No CL oracle group** (the engine takes no declared mechanisms; P0-C's `cl-ref` decided its
   references on learned fits).

## 2. Cells and gates

Gates are one-sided 99% Clopper-Pearson bounds (`beta_quantile`). An unreadable fit counts on the
unfavourable side of a gate; a reading counts only readable hits. Families: `inverse_weight` and
`balance`, separate (Eric, 2026-12-04).

| cells | rule | bound |
| --- | --- | --- |
| S-S, S-SI, S-CS: `__any` and each member (oracle) | ceiling | 0.075 |
| F-S, F-SI, F-CS, F-AT, F-AT-pooled, F-AT-c, F-EP `__any` (law-terms fits) | ceiling | 0.05 |
| F-CL`__any` | ceiling | 0.075 (1.5) |
| D-S-h, D-S-r, D-S-g, D-S-c, D-CS, D-CL-a, D-CL-c, D-AT-g, D-AT-m (the planted member) | floor | 0.80 |
| M-S (swapped-arm seam on F-S), M-CS-tie (tie seam on T-CS) | floor | 0.80 |
| B-CS (oracle), B-F-CS (learned): confounding-band size | ceiling | 0.075 |
| B-D-CS (confounding detection) | floor | 0.80 |
| readings: D-S-h/D-S-r/D-CS `__any`, D-S-c`__treatment`, T-CS`__any`, F-CL`__cumulative`, R-CL`__any`, R-AT`__any`/`__missingness`, R-AT-c`__any` | none | |

Exact cells (a member exact on the oracle score) are sized over the Jeffreys posterior
conditioned on a rate at most 0.05 (Part B 1.5). The cumulative members and every family-wise
cell use the unconditioned posterior.

## 3. Sizing (Part A's rule)

The product over every gated cell of its averaged pass probability must reach 0.95; counts are
multiples of 400, gated groups at least 1,000. The greedy allocation (`probe-C/sizing.py`,
inputs `probe-C/pilot.json` and `seconds.json` from `probe-C/pilot_counts.py`) reaches
**0.9593**; the design test recomputes it from `PILOT`.

| group | count | log-term | pilot behind it |
| --- | --- | --- | --- |
| O-S | 2,800 | -0.0013 | probe, 2,000 (any 27; members 90 to 111) |
| O-SI | 2,800 | -0.0018 | probe, 2,000 (any 63; members 81 to 115) |
| O-CS | 7,200 | -0.0099 | probe, 3,000 (cumulative 166, 156; propensity 160, 156); `__any` from P0-C cs-ties, 334/10,000 |
| T-CS | 1,000 | 0 | probe, 63/64 (seam) |
| F-S, F-SI, F-CS | 1,000 each | 0 | probes 5/800, 7/800, 4/800 any; M-S 800/800 |
| D-S-h, D-S-r, D-S-g | 1,000 each | -0.0001 | probes, 40/40 each |
| D-S-c | 1,000 | 0 | probe, 78/80 |
| D-CS, B-D-CS | 1,000 each | -0.0001 | probes, 40/40 |
| B-CS / B-F-CS | 2,400 / 1,000 | 0 / -0.0001 | probes 11/400, 1/200 |
| F-CL | 2,000 | -0.0211 | probe, 24/600 |
| D-CL-a / D-CL-c | 1,000 each | 0 | probes 79/80, 80/80 (x6) |
| F-AT / F-AT-pooled / F-AT-c | 3,200 / 2,400 / 2,400 | -0.0046 / -0.0007 / -0.0010 | probes 18/800, 14/800, 25/1,200 |
| D-AT-g, D-AT-m | 1,000 each | -0.0001 | probes, 40/40 |
| F-EP | 1,200 | -0.0001 | probe, 11/1,000 |
| R-CL, R-AT, R-AT-c | 400 each | reading | |

Primary phase: 1,000 static mediation fits of law S (`ide`, quadrature truth), a sanity row.

## 4. Budget

42,600 property fits and 1,000 primary fits. Per-fit medians from the probes (4 jobs on 4 cores)
give 45.6 CPU-h for the gated groups, about 3 for the readings and about 1 for the primary
phase: **about 50 CPU-h**. F-CL (11), O-CS (4.6), D-CL-a, D-CL-c and T-CS (about 5 each) dominate.
Cloud, four runners, `--shard i/4` (each shard holds a contiguous block of every group), then
`--merge`. A 2-shard smoke at 4 replicates runs end to end (section 7).

## 5. Probes (stream `PROBE_STREAM`, never read by the declared run)

All in `probe-C/`. `probe8/` holds every learned and detection group re-probed after the fold
fix (tmle b3926b01 and later), plus O-S and O-SI (their mediation members cut within folds too).
`probe/` holds O-CS (3,000) and B-CS (400), whose oracle survival readings use the stand-in
recorder with no folds, so the fix does not touch them. `probe-t/` holds T-CS. Earlier probes
(before the compatibility change or the fold fix) are superseded and not read.

## 6. Parts A and B: full regeneration on the final code

The fold fix moves every learned-fit member of `inverse-weight-calibration` (Part A: L0_logit,
L1_logit, LH_logit, L0_flex) and `inverse-weight-calibration-longitudinal` (Part B: the F-, D-
and B-F- groups). Both laws draw continuous covariates, where the fix changes little (simulation:
1.5% either way), but the recorded rows move. **Proposal:** regenerate both studies in full on
the families PR's final code, in the same runner batch, rather than build a targeted splice for
the learned groups: the oracle groups replay bit for bit, the whole run is about 9 + 120 CPU-h,
and a single producer per study is the cleanest record. The `learner-assessment-families` slope
cells (stage C, law S, done) read only the family size, which the fix does not change, so they
stand; law CS is regenerated in full after the families PR as agreed.

## 7. Smoke

A 2-shard smoke at 4 replicates a group (`--replicates 4 --shard i/2`) at 36c4ae3265: both shards complete (every group's keys fitted, 79 and 84 s wall on 4 cores). The `--merge` then stops at the primary phase's performance gate, which 4 replicates cannot pass (coverage interval and SE ratio undefined); the declared 1,000 primary fits are sized for it. The property verdicts are checked by the design tests (`gate_verdicts`, `counts`) rather than this smoke.

## 8. Questions for the study design review

1. F-CL at the size ceiling 0.075 (1.5): is the claim "a correct learned CL fit false-alarms at
   most 7.5%" the right one, or should the cell stay at 0.05 with a different design (larger n,
   fewer members)?
2. Whether each detection control can show its failure: the overconfident fits plant a
   calibration error by construction; D-S-c and D-CL-a plant omissions.
3. O-CS's cumulative members read 0.052 to 0.055 against an exact limit they do not have (the
   skip redraw is exact per run, the family is not); the sizing reads them unconditioned.
4. Section 6: full reruns of Parts A and B instead of a targeted splice.
5. Whether the readings (R-CL, R-AT, R-AT-c) and their counts answer what the docs will say
   about default learners.
