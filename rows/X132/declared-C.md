# X132 Part C: declaration of `inverse-weight-calibration-families`

Rev 2, 2026-12-09 (rev 1 reviewed in `study-review-declared-C.md`, run after fixes; remediated in section 9). Declared at tmle `claude/project-thread-ht43c5` (rev 2 commit in section 9):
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
   directly, at n = 4,000 (F-S measures size at n = 2,000). D-CL-a fits the law's own visit terms with `L` left out (`VisitTerms(drop_l=True)`), so the omission is its only change: 79 of 80. An omission does not always go unseen; R-S-g (mediation `g` without `W1`, a reading at 400) gives the number for one that does: 0 of 80. D-CL-c moved from x4 to x6:
   x4 read 173 of 200 against the 0.80 floor and sized D-CL-c at 8,800 keys (48 CPU-h); x6 reads 80
   of 80.
4. **Size groups fit on each law's own terms.** F-AT and F-AT-pooled fit `TermsLogistic` for the
   missingness and keep the spline treatment learner, which serves law a5's monotone curve in
   `W1` (F-AT-c, law a4, fits `TermsLogistic` treatment); F-CL fits the treatment on the law's visit terms (`VisitTerms`) with
   main-terms Cox censoring. The default and spline learners are readings (R-CL, R-AT, R-AT-c).
   After the fold fix they read 5/200, 7/200 and 16/200.
5. **F-CL carries the size ceiling 0.075, not the rule ceiling 0.05.** The CL fit's family holds
   about 16 near-independent members (visit members on disjoint rows), so even exact members give
   a Bonferroni any-rate of `1 - (1 - 0.05/16)^16 = 0.049`: a 0.05 ceiling leaves no margin for a
   learned fit's estimation error. F-CL is also the family's only size cell (no CL oracle group),
   so it carries the size ceiling the oracle cells carry. (Its correct-fit rate is 24 of 600.) The other F cells keep 0.05 (their rates are 0.005 to 0.023).
   The design test pins the exemption by name (`SIZE_CEILING_FITS`).
6. **The tie seam reads a coarse law.** M-CS-tie on law `ties` (cells of 0.01) could not show the
   seam. Law `coarse` (cells of 0.29, base censoring rate 0.30, about 0.1 a cell) at n = 12,000 reads 63 of 64 (T-CS).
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
| readings: R-S-g (omitted-covariate `g`), D-S-h/D-S-r/D-CS `__any`, D-S-c`__treatment`, T-CS`__any`, F-CL`__cumulative`, R-CL`__any`, R-AT`__any`/`__missingness`, R-AT-c`__any` | none | |

Exact cells (a member exact on the oracle score) are sized over the Jeffreys posterior
conditioned on a rate at most 0.05 (Part B 1.5). The cumulative members and every family-wise
cell use the unconditioned posterior.

## 3. Sizing (Part A's rule)

The product over every gated cell of its averaged pass probability must reach 0.95; counts are
multiples of 400 above the 1,000 minimum (1,000 itself is allowed), gated groups at least 1,000. The greedy allocation (`probe-C/sizing.py`,
inputs `probe-C/pilot.json` and `seconds.json` from `probe-C/pilot_counts.py`) reaches
**0.9593**; the design test recomputes it from `PILOT`.

| group | count | log-term | pilot behind it |
| --- | --- | --- | --- |
| O-S | 2,800 | -0.0013 | probe, 2,000 (any 27; members 90 to 111) |
| O-SI | 2,800 | -0.0018 | probe, 2,000 (any 63; members 81 to 115) |
| O-CS | 7,200 | -0.0099 | probe, 3,000 (any 116; cumulative 166, 156; propensity 160, 156). P0-C's 334/10,000 lies inside the probe's interval (design test) |
| T-CS | 1,000 | 0 | probe, 63/64 (seam) |
| F-S, F-SI, F-CS | 1,000 each | 0 | probes 5/800, 7/800, 4/800 any; M-S 800/800 |
| D-S-h, D-S-r, D-S-g | 1,000 each | -0.0001 | probes, 40/40 each |
| D-S-c | 1,000 | 0 | probe, 78/80 |
| D-CS, B-D-CS | 1,000 each | -0.0001 | probes, 40/40 |
| B-CS / B-F-CS | 2,400 / 1,000 | 0 / -0.0001 | probes 11/400, 1/200 |
| F-CL | 2,000 | -0.0211 | probe, 24/600 |
| D-CL-a / D-CL-c | 1,000 each | 0 | probes 79/80 (law terms without `L`), 80/80 (x6; x4 read 173/200) |
| F-AT / F-AT-pooled / F-AT-c | 3,200 / 2,400 / 2,400 | -0.0046 / -0.0007 / -0.0010 | probes 18/800, 14/800, 25/1,200 |
| D-AT-g, D-AT-m | 1,000 each | -0.0001 | probes, 40/40 |
| F-EP | 1,200 | -0.0001 | probe, 11/1,000 |
| R-CL, R-AT, R-AT-c, R-S-g | 400 each | reading | probes 5/200, 7/200, 16/200, 0/80 |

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
recorder with no folds, so the fix does not touch them. `probe-t/` holds T-CS. `probe9/` holds D-CL-a on the law's terms without `L` and the R-S-g reading (after the review). Earlier probes
(before the compatibility change or the fold fix) are superseded and not read.

## 6. Parts A and B: full regeneration on the final code

The fold fix moves every member read in an estimated role on a cross-fitted fit: in
`inverse-weight-calibration` (Part A) the learned groups L0_logit, L1_logit, LH_logit and L0_flex;
in `inverse-weight-calibration-longitudinal` (Part B) the F-, D- and B-F- groups and also the
oracle O-LB5c, whose competing and cumulative members are read as "estimated" on a 5-fold fit
(study review C finding 1). Both laws draw continuous covariates, where the fix changes little
(simulation: 1.5% either way), but the recorded rows move. **Plan:** regenerate both studies in
full on the families PR's final code, in the same runner batch, rather than splice the moving
groups. Each registration compares every group's per-fit rows with the committed rows, lists the
groups that moved, and stops if a group outside the moving list moved (the expected list: the
groups above; anything else is a finding to diagnose before registering). Budget about 9 + 120
CPU-h. The `learner-assessment-families` slope cells (stage C, law S) read only the family size;
a sample of stage C keys refitted on the fixed code reproduces each key's committed family
(section 9, finding 9), so they stand. Law CS is regenerated in full after the families PR as
agreed.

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

## 9. Remediation of study review C (`study-review-declared-C.md`, run after fixes)

Code at tmle `aaf302c761`. Design tests 21 pass; weight tests 120 pass. After implementation review C3 (`impl-review-C3.md`) the declared commit is tmle `7f60fe2863`.

| finding | fix |
| --- | --- |
| 1 Major: O-LB5c moves too | Section 6 lists it; each Part A and B registration compares every group's rows with the committed rows and stops on a group outside the moving list. |
| 2 Major: no fold witness past `groups` | `test_the_steps_bin_within_each_fold` and `test_the_runs_bin_within_each_fold` (eight discrete cells, folds shifted: pooled edges split all eight, within-fold edges none); `test_a_cross_fitted_fit_cuts_its_groups_within_folds` on a 2-fold survival and CL fit (record edges per fold, every group keyed on a fold); `test_cross_fitted_mediation_and_atmle_members_cut_within_folds` (spy on `fold_key` in both modules). |
| 3 Major: F-CL reason | Restated in 1.5, the cell comment and `SIZE_CEILING_FITS`: the Bonferroni any-rate of ~16 exact members is 0.049, and F-CL is the family's only size cell. |
| 4 Minor: exact cells and stratified folds | `fold_key`'s docstring states the stratification tie (weak, first-order conservative; pooled O-S members 0.0508, O-SI 0.0514). Each fit records `chi_square`, its members on a chi-square reference; an exact cell counts such a fit against its ceiling (`gate_verdicts`). Probes: 0 on every group. |
| 5 Minor: S-CS__any from P0-C | Now the probe's 116/3,000; a design test holds P0-C's rate inside the probe's interval. Sizing unchanged (0.9593). |
| 6 Minor: D-CL-a changed two things | `VisitTerms(drop_l=True)`; re-probed 79/80. |
| 7 Minor: undeclared departures | No ATMLE oracle group (the engine takes declared mechanisms only through the trial fit's learners, and its references were decided by P0-C); no EP missingness product (EP routes one nuisance fit, F-EP); h under calibration alone is covered by D-S-h's reading; omission controls replaced by overconfident fits (1.3), with R-S-g as the omission reading. |
| 8 Minor: wording | For the docs at registration: R-AT-c as a reading of noisy spline weights with its interval; D-CL-c's x6 with x4's 173/200 as a probe; D-S-c at n = 4,000 against F-S at 2,000; every gated claim is about fits on the law's own terms. |
| 9 Minor: stage C families | 12 stage C keys (P-ok-M, P-hSL, P-hdrop at replicates 0, 50, 100, 150) refitted at the fixed code: every family 18, as committed. |
| 10 Nits | Smoke filled (7); the 1,000 exception stated (3); F-AT's spline treatment stated (1.4); coarse law wording (1.6). O-SI's record names are the study's slugs; the columns read the right members (the design test checks columns). |
