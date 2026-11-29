# Review of the static-1 calibration diagnosis (2026-11-29)

Independent review of `diagnosis.md`, at 875a173. Scripts and printed outputs are in
`rows/X5/scripts/diag1-review/`. No code was changed.

## Verdict

- **The tail is real, but it is not the cause.** The kurtosis and tail-share numbers are right,
  and they are the engine's IC. But the Wald interval built on that IC is calibrated at
  n = 2000: S iie SE ratio 0.966, coverage 0.948. The under-coverage comes from the TMLE
  targeting step, not from the law's tail as such.
- **With correct nuisances, TMLE under-covers and the one-step does not.** On the same fits
  (oracle h and r, 2,000 fresh draws, n = 2000), S iie reads:

  | estimator | SE ratio | coverage |
  | --- | --- | --- |
  | TMLE | 0.945 | 0.910 |
  | one-step | 0.991 | 0.951 |

  θ(1,0) reads 0.972 and 0.927 under TMLE, against 1.016 and 0.952 under the one-step. The TMLE's
  RMS SE/eff is 0.949 against 1.009, so its IC variance is about 10% low *in expectation*.
  Sampling a heavy tail cannot produce that, because the sample variance of the IC is unbiased.
- **"No defect" does not hold as stated.** There is no coding defect: the engine's SE is
  exactly sd(IC)/√n, and the IC is right at the truth. But the TMLE has a finite-sample weakness
  under heavy-tailed clever covariates. In a typical draw, one row carries 13% of the b-tilt's
  information (median), and 30% at the 90th percentile. The one-step comparator on the same fits
  shows that the weakness is the estimator's, not the law's.
- **The study-learner n = 8000 reading of 0.888 is SD-driven and partly chance.**
  - SE/eff barely moves: 0.920 at n = 2000 and 0.932 at n = 8000.
  - SD/eff rises: 0.944 at n = 2000 and 1.050 at n = 8000.
  - The fixed ridge C = 1 weakens relative to the likelihood as n grows, so the spline loses its
    tail shrinkage and inherits the oracle's TMLE miss. That is the learner converging, not
    learner misspecification.
  - It is not the spline basis: a GLM on the true logit reads the same as the oracle.
  - On 400 fresh draws at n = 8000 the study arm reads 0.974 (SD/eff 0.961). Pooled with the
    diag1 run, it is about 0.92.
- **Option 1 is not available under the guide, and option 2 is close to gaming.** I recommend a
  third route: an engine-level investigation of the targeting and variance step. Details are
  under "Recommendation".

## 1. The heavy-tail computations (question 1)

`grid_S_km20.txt` and `grid_S_km40.txt` (script `grid_ic.py`) run the engine's population fit on
the quadrature. That fit uses oracle g, q, h, r and b, and `GroupMean` pseudo-regressions.

- **The IC is the engine's, and it is right at the truth.**
  - ψ − truth ≤ 1e-15, and E[D] ≤ 1e-16.
  - sd(D) equals every `EFFICIENCY_BOUNDS` entry to 6 digits.
  - It is unchanged from 20 to 40 M2 nodes.
- **Truncation is negligible.** Cells where an oracle h or r falls below `BOUND` carry weight
  below 1e-6.
- **The kurtosis and tail shares reproduce exactly.**
  - Kurtosis: θ(1,0) 1,093, ide 569, iie 2,751, ite 5.
  - Tail shares, iie: 0.329 / 0.216 / 0.132 / 0.077.
  - Both are stable in the node count. The tail share is the share of E[D²] in the rarest mass
    1/n with the largest D².
- **The step from tail share to SE shortfall does not follow.** I sampled n draws of D from the
  discretized IC distribution and built mean ± 1.96 sd/√n, with no nuisance estimation
  (`pureic_*.txt`):

  | pure-IC Wald | n = 2000 | 8000 | 32000 |
  | --- | --- | --- | --- |
  | S iie: mean SE/eff, coverage | 0.968, 0.948 | 0.983, 0.949 | (θ(1,0) at 32000: 0.997, 0.955) |
  | S θ(1,0): mean SE/eff, coverage | 0.983, 0.953 | 0.991, 0.954 | |
  | S iie: RMS SE/eff | 1.005 | 0.995 | |

  - The tail costs only about 3% of the *mean* SE (Jensen), and it costs nothing in coverage.
  - Sv and S0 pure-IC rows are within 0.01 of 1 and cover 0.946 to 0.956.

## 2. Does the study estimator's SE ratio converge on S? (question 2)

`moments.py` (diag1 runs and the 4,000-draw pilot) and `onestep.py` with `onestep_analyze.py`
(fresh streams `x5s-review-n<n>`) give SD/eff, mean SE/eff and RMS SE/eff separately.

| S iie, TMLE | SD/eff | mean SE/eff | RMS SE/eff | SE ratio | coverage |
| --- | --- | --- | --- | --- | --- |
| study, pilot 4,000 draws, n = 2000 | 0.944 | 0.920 | 0.928 | 0.975 | 0.931 |
| study, fresh 2,000 draws, n = 2000 | 0.912 | 0.923 | 0.931 | 1.011 | 0.950 |
| study, diag1 600 draws, n = 8000 | 1.050 | 0.932 | 0.935 | 0.888 | 0.918 |
| study, fresh 400 draws, n = 8000 | 0.961 | 0.936 | 0.939 | 0.974 | 0.932 |
| study, 300 draws, n = 32000 | 1.020 | 0.947 | 0.948 | 0.928 | 0.943 |
| oracle h/r, fresh 2,000 draws, n = 2000 | 0.989 | 0.934 | 0.949 | 0.945 | 0.910 |
| oracle h/r, fresh 400 draws, n = 8000 | 1.014 | 0.966 | 0.973 | 0.953 | 0.922 |
| one-step on the oracle h/r fits, n = 2000 | 0.990 | 0.981 | 1.009 | 0.991 | 0.951 |
| one-step on the oracle h/r fits, n = 8000 | 0.980 | 0.986 | 0.998 | 1.006 | 0.948 |

What the table shows:

- **The SE is the stable quantity.** The study's SE/eff runs 0.92, 0.93, 0.95 at n = 2000,
  8000, 32000. The movement in the SE ratio is the SD.
  - The diag1 SD/eff readings of 1.05 to 1.09 at 300 to 600 draws do not replicate on fresh
    draws: the oracle reads 0.989 at n = 2000 and 1.014 at n = 8000.
  - The study arm's pilot reading is at the unlucky end. Fresh draws read 1.011 and 0.950, about
    1.8 SD and 3 SD from the pilot. Pooled over 6,000 draws, S iie is about 0.987 and 0.937.
- **The SE ratio may reach 1 eventually, but no reading shows it.** The study's SE/eff is 0.947
  at n = 32000. Convergence comes through the oracle SE/eff (0.989 at 32000), and only slowly.
- **It is not a learner or penalty problem in the sense of a misspecified spline.** The ridge
  shrinks the tail at n = 2000: the study arm's b-tilt leverage has median 0.09, against 0.13 for
  the oracle, and its SD/eff is 0.91 to 0.94. As n grows the shrinkage fades, and the study arm
  takes on the oracle's TMLE miss.
- **On Sv and S0, the cause is the spline h/r, not the tail.** Their SE is 4 to 6% too large at
  n = 2000 (pilot study arm, SE/eff):

  | row | study arm | oracle h/r |
  | --- | --- | --- |
  | Sv iie | 1.055 | 1.014 |
  | Sv θ(1,0) | 1.048 | 1.006 |
  | S0 nie | 1.039 | 1.014 |

  SD/eff is 0.99 to 1.01 throughout. The excess is learner noise entering the IC variance
  (‖D̂ − D‖²), and it fades by n = 8000. The diagnosis's counter-example, S0 nte at 1.043, was
  noise in the 1,016-draw subset. The full pilot reads 1.017, with SE/eff 1.006.

## 3. Is a variance-estimator code defect ruled out? (question 3)

- **A wrapper or IC bug is ruled out.**
  - On all 6,000 fresh fits (2,000 draws × 3 arms), the engine SE equals
    sd(IC, ddof = 1)/√n to 1e-9.
  - At the truth on the grid, the IC's mean and variance are exact (section 1).
  - Light-tailed rows with oracle h and r have mean and RMS SE/eff of 1.00 to 1.02 and SD/eff
    about 1. These are S θ(1,1) and ite at n = 2000 and 8000, all of S0, and Sv at n = 8000.
  - `same_as_pilot.txt`: the review's study arm reproduces the pilot's own fits to 8 digits.
- **An estimator-level finite-sample defect is not ruled out. It is shown.**
  - On S, the IC at the *targeted* fit has a variance about 10% low in expectation, and its
    interval under-covers. The untargeted IC on the same folds and models has neither problem.
  - The one-step on the same fits covers at 0.951 to 0.957 (iie) and 0.952 to 0.959 (θ(1,0)) at
    n = 2000. This holds with oracle h and r and with all of g, q, h, r and b oracle.
  - Swapping only the SE recovers part of the gap (`hybrid.txt`). The TMLE estimate with the
    one-step SE covers S iie at 0.926, against 0.910 with the TMLE SE.
  - So the b and q tilts with heavy clever covariates move both the estimate's error and its SE.
    That pattern fits high-leverage rows being absorbed by the tilt. This mechanism is the
    review's inference: the one-step comparison establishes it in outline only. The leverage
    statistic in `onestep.py` is crude, and its relation to the SE gap shows only in the top
    decile.

## 4. Routing (question 4)

The guide condition is "a red calibration row is a finite-sample red only when the 99% interval of
its SE ratio contains 1, its coverage is consistent with 0.95, and the diagnosis finds no defect".
On the 4,000-draw pilot (`guide_rule.txt`):

| row | SE-ratio 99% interval | coverage z against 0.95 | qualifies |
| --- | --- | --- | --- |
| S θ(1,0) | [0.957, 1.014], contains 1 | −4.9 | no |
| S iie | [0.946, 1.003], contains 1 | −5.4 | no |
| S iie_rr | [0.945, 1.003], contains 1 | −5.7 | no |
| Sv θ(1,0) | [1.013, 1.073], excludes 1 | | no |
| Sv iie | [1.020, 1.083], excludes 1 | | no |
| S0 nie | [1.023, 1.083], excludes 1 | +3.0 | no |
| S0 nde | upper end 1.000 | | borderline |

S ide is inside both conditions and is not a departure.

- **Option 1 (finite-sample reds with an owner) is barred twice.**
  - No flagged row meets the guide's condition.
  - The "no defect" premise is contradicted by section 3.
  - Reverting static-4 S1 on this evidence would put an estimator weakness into an owner row.
    The guide forbids that ("an unfixed defect never ends as an owner row").
- **Option 2 (lighter-tailed laws) amounts to weakening the law until the cells pass.**
  - That is on the guide's never-game list.
  - The family would then certify an interval that is known to under-cover under strong
    mediator shift.
  - It would also cost every truth, limit and must-fail prediction in 5.2 and 5.3, and both
    pilots.
- **The other routes in the brief fail too.**
  - "Calibrate on S0, Sv and S_cont only, with S as a reading" is relabelling cells. It is
    acceptable only if the interval claim for S-type laws is withdrawn explicitly.
  - "A larger n for S" is unsound. The study arm moves *toward* the oracle's miss as the penalty
    fades.

## Recommendation

1. **Record the diagnosis.** It is not a learner misspecification and not a coding defect. It is
   a TMLE finite-sample targeting and variance weakness under heavy-tailed h/r density-ratio
   weights, shown by the one-step comparator on the same fits. The law is not the cause: the
   pure-IC Wald covers.
   - Keep law S unchanged.
   - Keep 5.3's learner sentence. The diagnosis is right that correct h and r is the wrong way:
     it widens the miss.
2. **Run a cheap paired check of remedies before any rerun.** Use S at n = 2000, oracle h/r and
   study arms, about 2,000 fresh draws, about 1.5 CPU-h. Candidates:
   - (a) the variance from the untargeted IC. The data so far say this is a partial fix: 0.910
     to 0.926.
   - (b) a weighted fluctuation, with the clever covariate's ratio moved into the tilt's weights.
   - (c) the one-step as the interval's centre.

   Then:
   - If one restores coverage with an unchanged limit, fix the engine. Add a nonzero witness: the
     S oracle-h/r cell, with coverage and RMS SE/eff as its reading. Re-pilot under a fresh
     declaration that records the change.
   - If none does, the shipping interval claim for S θ(1,0), iie and iie_rr is not made (5.6:
     the red calibration cell blocks it). The limitation is stated: under-coverage of about 0.91
     to 0.93 when a mediator-outcome confounder shifts a continuous mediator strongly.
   - Any route that ends with S as an owner row is a guide change, and Eric has to decide it.
     The coordinator cannot reach it by reverting static-4 S1.
3. **Treat Sv and S0 as a separate, learner-driven issue.** Their SE is conservative by 4 to 6%,
   from h/r spline noise, and their coverage is 0.957 to 0.960.
   - The guide's exits are a declared learner change under a fresh pilot, or living with a
     possible red that is not a finite-sample red.
   - Any change of C must come from a rule declared in advance, such as the internal CV that was
     already costed. A value tuned to pass is not acceptable. A stronger penalty would also mask
     the S weakness through tail shrinkage.
   - Re-read them once step 2 has settled the variance rule: an untargeted-IC SE is slightly
     larger.
4. **Treat the rate and efficiency readings on S iie as readings.** They read SE/eff 0.92 to
   0.95 at n = 500 to 32000, and they should be predicted from the step-2 outcome, not from the
   tail share.

## Reproduction and cost

- `grid_ic.py LAW KM [sim]` gives the moments, the tail shares, the truncation weight and the
  pure-IC Wald.
- `moments.py` re-reads the diag1 runs and the pilot raw file.
- `onestep.py` runs the TMLE against the one-step, with the leverage statistic. Its readers are
  `onestep_analyze.py` and `hybrid.py`.
- `same_as_pilot.py` checks the review's study arm against the pilot's fits.
- `guide_rule.py` applies the guide's finite-sample-red condition.
- The raw jsonl files are under the session scratchpad `review/`, and they are not committed.

CPU used: about 2.5 CPU-h.
