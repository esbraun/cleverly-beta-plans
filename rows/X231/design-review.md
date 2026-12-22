# X231 design review 1: `snmm-near-floor`

**Verdict: queue after fixes.** 0 blockers, 2 should-fix, 4 nits. Reviewed at cleverly-tmle `10e978b8`.
Probes used `SMOKE_SEED` only: 1,440 GLM band fits, 2,400 more on `balanced`, 348 over the other cells.
They overlap any smoke at the same replicate indices, never the declared draws.

## Gated cells

"Pass" is the chance that every gate of the cell passes at the best current estimate of its coverage and
root-mean-square (RMS) SE ratio. "Predictive" also averages the ratio over that estimate's own error.
Refusal gates pass with probability about 1: no probe fit was refused for an unclassified reason.

| cell, target | R | coverage, ratio used | pass | predictive | control power | fewest rows at the thin level |
| --- | --- | --- | --- | --- | --- | --- |
| rare0 first | 60,000 | 0.9491, 0.995 | >0.9999 | | >0.9999 | 6 (4 or 5 in training) |
| rare0 modifier | 60,000 | 0.9488, 0.995 | >0.9999 | | >0.9999 | 6 |
| rare1 modifier | 60,000 | 0.9484, 1.004 | >0.9999 | | >0.9999 | 6 |
| rare1 contrast | 60,000 | 0.9482, 1.006 | >0.9999 | | >0.9999 | 6 |
| r04b first | 60,000 | 0.9498, 1.009 | >0.9999 | | >0.9999 | 6 |
| r04b modifier | 60,000 | 0.9496, 1.010 | >0.9999 | | >0.9999 | 6 |
| dense, four targets | 20,000 | 0.947 to 0.955, 0.999 to 1.014 | >0.9999 each | | none declared | hundreds |
| band r04, n = 500 / 2,000 | 10,000 | 0.953, 0.992 / 0.956, 0.999 | 1.000 / 1.000 | 1.000 / 1.000 | none | 6 |
| band complement | 10,000 | 0.955, 0.996 / 0.955, 1.003 | 1.000 / 1.000 | 1.000 / 1.000 | none | 6 |
| band three_level | 10,000 | 0.953, 0.987 / 0.954, 0.984 | 1.000 / 1.000 | 0.999 / 0.998 | none | 6 |
| band product | 10,000 | 0.953, 1.004 / 0.958, 1.013 | 1.000 / 1.000 | 1.000 / 0.999 | none | 6 |
| band additive | 10,000 | 0.947, 0.990 / 0.950, 0.990 | 1.000 / 1.000 | 1.000 / 1.000 | none | 6 |
| **band balanced** | 10,000 | 0.946, 0.975 / 0.949, **0.961** | 1.000 / **0.966** | 0.987 / **0.864** | none | 9 / 7 |

- **All gated cells together: 0.965 plug-in, 0.85 predictive.** The declaration says 0.998. With both
  `balanced` GLM cells at 20,000 fits: 0.9999 and 0.955.
- **At nominal values** (coverage 0.95, ratio 1) every cell passes with probability above 0.999.
- **Control power** is the chance that the mutation gate passes. It is above 0.9999 for a true uncorrected
  coverage of 0.930 to 0.937 (pilot 1) and 0.995 even at 0.940.
- **Width and silence:** mean widening 1.0005 to 1.0007 against 1.005, and no warning in 30 dense fits.
- **Primary phase:** its floors are far away. The coverage floor passes with probability 0.99998 at 0.94,
  the bias margin is 11 Monte Carlo errors wide, and the mean SE ratio of about 0.95 sits in [0.80, 1.20].

## Should-fix

**S1. The band sizing uses the wrong correction, and one gated cell is thin on power. Changes the
declaration.** `size.py` multiplies each committed cell-floor interval by `(1 - 1/k_eff)^-1/2`. That is
the correction only when all the information sits in one level. In `balanced` both levels are thin
(k_eff = 7 is about 14 rows a side), so each row's leverage is about 1/28.

| quantity, `balanced` | n = 500 | n = 2,000 |
| --- | --- | --- |
| widening `size.py` assumes | 1.079 | 1.079 |
| widening measured (RMS SE, corrected over uncorrected) | 1.026 | 1.027 |
| five folds against ten, paired ratio (`size.py` reads the ten-fold arm `glm_k10`) | 0.990 | 0.991 |
| ratio `size.py` projects | 1.029 | 1.015 |
| ratio after both changes | 0.975 | 0.961 |

At R = 10,000 the bootstrap interval is about 0.019 wide on each side, so the n = 2,000 cell must read
0.949 or more. The projected ratio's own Monte Carlo error is about 0.010. The direct five-fold probe reads
0.970 on 1,620 fits (error about 0.019), which agrees and does not settle it. The probable shortfall is nuisance
fitting in a cell of about 28 rows: in the pilot the same cell reads 0.88 uncorrected at two folds, 0.95 at
ten and 0.96 in sample. I found no defect in the correction.
The design test repeats the gap: it computes coverage gates only and asserts that the ratios pass "with
probability one" (`test_snmm_near_floor_design.py:98-113`), while `guide/studies.md`, "Sizing", asks it to
compute the joint pass.
*Fix:* set the two `balanced` GLM cells to 20,000 kept fits (about 1 CPU-hour more). Correct the projection,
the "0.998" and "0.976" sentences (`snmm_near_floor.py:55-60`), and compute the joint pass, SE ratios
included, in the design test. State the `balanced` ratio of about 0.96 before the run, so that a red there has
a declared reading. Do not move the band.

**S2. The spline arm's learner error is asserted and not measured. Changes the declaration.** The docstring
says of the spline bands "their shortfall is learner error" (`snmm_near_floor.py:51`). The rows hold no
nuisance error, which `guide/studies.md`, "Nuisances in estimator studies", asks an adaptive arm to report.
The spline and GLM cells also have different seed codes (10 to 21 and 30 to 41), so they cannot be compared
fit by fit. After the run nothing in the rows could support the sentence; only a refit from the seeds could.
*Fix:* let each spline cell read the draws of its GLM cell's first 2,400 replicates (one seed code for the pair), and
write one side column with the treatment model's RMS error against the law. If the column is too much work,
pair the draws and reword the sentence to "not attributed here".

## Nits

- **N1. Truth of the first blip in `r04b` (docstring only).** Lines 66-67 say the event K >= 6 leaves the
  truths unchanged. In `r04b` A2 depends on L2, which follows A1, so K >= 6 moves the first blip and the
  contrast by -0.003 (quadrature). That is 0.8% of the first blip's SD and 4% of the ungated contrast's, so no gate
  moves. The statement is exact for `rare0`, for `rare1` given K, and for every node-2 target.
- **N2. Monte Carlo errors.** Plan section 5 asks for one on every reported share. `attempt_table` gives
  only `se_kept`. The others follow from the published shares and `fitted` or `draws`. Adding columns
  does not change what is run.
- **N3. Levels in the bands.** The plan says every cell reports `ey_reference` and both levels. Band cells
  write their target only, and the rows cannot recover the rest. Say so in the plan, or write them.
- **N4. For the runner brief.** The run writes about 387,000 checkpoint files, one a kept fit. Archive them
  before a push. Measured rates give about 13 to 15 CPU-hours.

## Checks

1. **Law: no finding beyond N1.** I recomputed the truths by regression on pooled conditioned draws:
   `rare0` first 2.003 (0.002), second 0.500 (0.002), modifier 0.694 (0.011); `rare1` first 2.000 (0.002);
   `product` 0.714 (0.012). Every probability is positive. The conditional K law and the masses are right.
2. **Controls: no finding.** The six mutations target the variance, and each has power above 0.999.
3. **Pass probability: S1.**
4. **Something to measure: no finding.** The correction widens the rare targets by 1.08 to 1.09. The
   silence gate can fail: the same text match reads 1.000 on every thin cell.
5. **Declaration: S1, S2, N1.** Red reading, `gated` policy, bands and size are declared before the run.
6. **Nuisances: S2.** No cell gates or labels a learner.
7. **Machinery: no finding.** Keys of one length under separate roots; 8,000 distinct primary seeds;
   replayed keys give identical rows; the kept rule reads treatments and covariates, not the outcome;
   unclassified refusals count; an exhausted replicate stops the run (`AssertionError` is fatal). The
   property path ran end to end at a budget of 3, and the 24 design tests pass. The driver's own smoke
   skips the property phase, so smoke it through `generate_property_artifacts(budget=...)`.

Not checked: the whole driver at declared size, and the accounting with a recorded property failure.

Scripts: `study/band_probe.py` (fits), `study/joint.py` (the table), with `b1.pkl` and `b3.pkl`.
