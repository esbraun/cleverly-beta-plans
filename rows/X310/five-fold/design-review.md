# Design review: five-fold-cvtmle (X310), declared at fc26b38e

**Verdict: queue after fixes.** 0 blockers, 2 should-fix, 6 nits. Neither should-fix changes a law, seed, size, margin or cell.
Both change the declaration commit (one its code, one its docstring), so make them before the run.

## Pass probability and control power

My own calculation from the pilot rows: exact binomial sums for coverage, and a delta-method spread of the SE ratio that keeps the kurtosis and the noise
of the reported SE (`_misses` assumes a normal law and an exact mean SE). "Adverse" moves each pilot value one of its standard errors toward its worse side.
A miss below 1e-6 is written as pass 1.

| gated rows | n | draws | pass at pilot values | adverse | note |
| --- | --- | --- | --- | --- | --- |
| 10 primary binary (ate att atc ey1 ey0 ey_obs par paf rr or), each | 1,000 | 4,000 | 1 | 1 | largest adverse miss 2e-8 (ey_obs) |
| 7 primary continuous (ate att atc ey1 ey0 ey_obs par), each | 1,000 | 4,000 | 1 | 1 | largest adverse miss 2e-9 (ate) |
| double_robustness both_correct, outcome_correct | 700 | 4,000 | 1 | 1 | |
| double_robustness treatment_correct | 2,000 | 4,000 | 1 | 1 | |
| double_robustness both_wrong (control) | 700 | 4,000 | 1 | 1 | control power 1: bias -2.23 SD against 0.25 |
| root_n n_500, n_2000, n_8000, each | 500 to 8,000 | 4,000 | 1 | 1 | |
| root_n_rate empirical_sd | ladder | 3 x 4,000 | 1 | 1 | slope -0.512, Monte Carlo SD 0.006, room 0.125 |
| root_n_rate reported_se | ladder | 3 x 4,000 | not computed | | pilot slope -0.506; its noise is much smaller than the empirical slope's |
| interval_calibration | 2,000 | 10,000 | 1 | 0.983 | the only row that carries risk |
| type_i_error | 1,000 | 4,000 | 1 | 1 | a true size of 0.10 passes with probability 0.005 |
| power | 1,000 | 4,000 | 1 | 1 | exact-law power 0.9999987, pilot 1.000, floor 0.80 |
| crossfit_overfitting stacked_cvtmle | 500 | 4,000 | 1 | 1 | paired gain 0.385 against 0.15 |
| crossfit_overfitting in_sample_control (control) | 500 | 4,000 | 1 | 1 | control power 1: SE ratio 0.475 against 0.75 |
| default_fit simultaneous_band | 1,000 | 6,000 | 1 | 1 | joint coverage 0.956 |
| default_fit pointwise_joint_control (control) | 1,000 | 6,000 | 1 | 1 | control power 1: 0.877 against 0.95 |

**All together** (misses summed over 32 rows and the paired gain): above 0.999 at the pilot's values, 0.983 adverse. The design test gives 4e-8 and 0.0172 missed; mine are 6e-8 and 0.0168.
Two more checks:

- The property rows of the pilot, resampled to the declared sizes and read by the real `summarize_properties`, passed every row in 52 of 52 draws. The primary rows were not in this check.
- The adverse case is one standard error, not a bound. At two, the calibration cell passes with probability 0.15. Averaged over the pilot's error in that cell alone it passes
  with 0.94. The `n_2000` cell has the same law, learners and n, and read 0.998; pooling both gives 0.994. The target of 0.90 holds each way.

What the gates still refuse: an SE ratio of 0.93 or 1.07 passes calibration with probability 0.005; joint coverage 0.92 passes with 0.005 and 0.925 with 0.12;
primary coverage 0.90 passes with 0.005; a standardized bias of 0.25 passes with 0.005.

## Should-fix

### S1. Nothing at run time shows that the shared property phase ran one five-fold split
- `require_five_folds` guards the primary fits and the band fits. The shared phase (`five_fold_cvtmle_properties.py:91`) never calls it. That phase is 12 of the 14 fitted
  property cells and 54,000 of the 68,000 fits. The shared preflight reads the fold count only under `targeting_scheme == "fold"` (`cvtmle_properties.py:145`), which this study does not use.
- Probe: I ran the shared cells at three draws each with ten folds, with three repeats, and with fold evaluation. The preflight passed and nothing raised in all three.
- The design test (`test_five_fold_cvtmle_design.py:150`) catches ten folds. It reads `n_folds` and `cross_fit` only, so a repeated or a fold-evaluated fit passes it.
- `declaration.md` ("A fit whose split is not one plain five-fold split stops the run") and the design test's docstring ("a fit of another fold count stops the run") are therefore false for this phase.
- Not a blocker: the code as declared is right. One fit of each of the 11 cross-fitted cells realized `vfold`, 5 folds, 1 repeat, no strata, equal held-out parts.
- Smallest fix: in `generate_property_rows`, before the batch, fit each cross-fitted cell once and pass the result through `require_five_folds` (or wrap the factory so every fit is checked).
  In the design test, compare the settings of each cell's estimator with the ten-fold factory's and require that only `n_folds` differs, as `_moved` does for the primary.
- Changes the declaration: yes, its code. No number moves.

### S2. The "Use" rule can be read two ways after a red cell
- Docstring, `five_fold_cvtmle.py:27`: the two rows go to five folds "only if every gated cell passes", and then "a red cell that bears on one row alone keeps that row at ten folds". The second
  sentence lets the other row move with a red cell present. `declaration.md` repeats both.
- It does not say which cells bear on one row. All shared property cells draw bounded outcomes, so a red one could later be called a T02.continuous matter. It also does not say what a
  finite-sample calibration red does to the rows.
- Smallest fix, as one possible wording: primary binary rows and the two `default_fit` cells bear on `T02.binary` alone; primary continuous rows on `T02.continuous` alone; every shared
  property cell on both. A row moves only if every cell that bears on it passes. A finite-sample calibration red counts as red here.
- Changes the declaration: yes, its text. The reading must be fixed before the run.

## Nits (all optional)

1. `test_each_gate_reads_its_rows` turns 3 of the 16 property rows red and no primary row, but the module docstring says "each gate fails on a broken input". I broke 8 other property cells
   one at a time: each turned red, and losing the paired gain turned `property_passed` false. So the gates bite and only the test is short. Not the declaration.
2. `_misses` (line 234, 269) moves the in-sample control's SE ratio away from its ceiling (`copysign(..., ratio - 1)` lowers 0.475), and does not move the power row at all. No effect on the sums. Not the declaration.
3. `declaration.md` says the sum runs "over the 33 gated rows (all but the reported-SE slope)". There are 33 gated rows and the sum has 32. Notes only.
4. "No draw is shared with ... the sizing pilot": one 32-bit seed is in both the pilot's binary primary (1,000 draws) and this study's `n_8000` cell. The laws and sizes differ, and it is one of
   4,000 draws. Say "no stream". Docstring only.
5. "Taken from the two studies: ... every gate" leaves out the ten-fold `default_fit` primary scenario, which gates the pointwise intervals at `g_bounds="auto"`. Nothing is lost: on 40 samples the
   default fit and the primary fit agree to 4e-7 on all seven estimands, because the smallest fitted propensity is 0.068 and neither bound binds. State it. Docstring only.
6. `CONFIGURATION["g_bounds"]` is (0.025, 0.975), and the band cell runs `"auto"` (0.0229, 0.9771). The `default_fit` text says so only through "shipped default". Text only.

## Checks

1. **Laws.** Pass. The seven continuous truths, integrated on 20 million own draws, agree within 5e-5, and the ten binary ones within 3e-5. The property ATEs agree with a direct integral of the laws' means: 0.236875, 0.107205, 0.162858,
   0.046184, 0. Efficiency SD of the power law by quadrature: 0.21919, SE 0.00693 at n = 1,000, effect 6.7 SE. True propensities lie in 0.050 to 0.943 on the property laws and 0.032 to 0.973 on the
   continuous primary law, so none is clipped.
2. **Controls.** Pass, table above.
3. **Sizes.** Pass. The smallest arm of a training split has 180 rows (n = 500, four covariates) and 249 at n = 700.
4. **`_misses` against the verdict code.** The formulas and the adverse directions are right except nit 2. Clauses it leaves out:
   the union SE band (0.1, 10) of double_robustness; the SE-ratio sanity point (0.80, 1.20) of root_n; the reported_se slope. The first two sit far from the pilot values (0.98 to 1.02).
5. **Something to measure.** S1. In the primary and band phases a ten-fold or repeated fit raises, and `recordable` returns False for that error, so it stops the run instead of counting as a lost draw.
6. **Coverage of the claim.** Pass. I copied `src`, set both rows to 5 folds and refitted: all 10 binary, 7 continuous and 7 default-fit estimates and the band read supported at five folds, and so did
   `rank_exposures` (n = 4,000, three binary candidates, logistic learners, `n_folds=5`). Nothing outside the tables blocks it. The registration change must:
   - add the study to `evidence` of both rows, and set both entries of `MEASURED_FOLDS` to 5;
   - add `five_fold_cvtmle:simultaneous_coverage/default_fit__simultaneous_band` to `BAND_CELLS["T02.binary"]`. The directory and cell names fit the mapping test;
   - change `POINT_RATIOS["T02.binary"]`. A `RatioCell` holds one study. Left alone, a five-fold ratio would cite the ten-fold study;
   - correct the `exposure_ranking_support` docstring ("needs ten folds or more ... no cross-fitted run meets both conditions") and the tests in `test_support_fold_axis.py` that pin ten.
   The bare cells `binary`, `continuous` and `default_fit` already resolve through the ten-fold studies, so the citation test would not notice a missing five-fold study.
   `STUDIED_G_BOUNDS` stays: the primaries of both laws run (0.025, 0.975).
7. **Declaration.** The calibration reading matches guide/studies.md, and `reporting` is allowed. S2, nits 3 to 6.
8. **Nuisances.** Pass. No cell gates or labels a learner.
9. **Seeds.** Pass. All declared sample seeds were generated: no overlap between cells except the overfitting pair, none with `canonical-cvtmle` or the `default_fit` cells of `default-simultaneous-bands`,
   one with the pilot (nit 4). No study in the registry uses either root.
10. **Run path.** Pass. The driver's property step ran with injected failures in three shared cells: records, stamps, the pair rule and the rate-row stamp all worked. `summarize_properties` takes 5 s at the declared
    sizes. The run writes 68,000 primary and 66,000 property rows, about 5 MB by the pilot's file sizes. The two property loops use different checkpoint labels.

## Not checked

- No declared-size run, no kill and resume, and no `declared_run` guard. I read those paths, and read the output of the earlier two-replicate smoke in `/tmp/x310ff/smoke`.
- Overlap of individual seeds with registered studies other than the two ten-fold ones (roots only).
- The efficiency SD uses the law's own mean and propensity functions.
- The docs build, the fast suite, and theory beyond the two ten-fold studies. `tests/unit/test_five_fold_cvtmle_design.py` passes (15 tests, 31 s).

Probe scripts: `/tmp/x310ff/rev/`. Neither repo was edited.
