# band-finite-sample: diagnosis of `longitudinal-sdr` `six_regimens__simultaneous_band`

Status: diagnosis, 2026-11-11, cloud thread "Fix six-regimen simultaneous band coverage".
Code: cleverly-tmle main `3fa0ff10`. Scripts in the thread's scratchpad (`band.py`, `band2.py`);
no artifact changed.

## Summary

| question | answer |
| --- | --- |
| reported coverage | 0.925, 99% exact interval 0.9085 to 0.9394, gate: inside the calibration band (0.92, 0.98). Not 0: the row's `truth` column is the zero of the max-t statistic and `mean_estimate` 1.697 is the mean max-t |
| reproduced | yes. All 2,000 replications refit from the study's own seeds and path (`_draw_band`, `discrete_fit(..., simultaneous=True)`); the max-t statistic equals the committed `estimate` column to 0.0 on every replication |
| bias | none. Every one of the 11 estimands has bias within 0.002 (MCSE about 0.001) |
| pointwise calibration | SE ratio 0.986 to 1.001; pointwise 95% coverage 0.9385 to 0.9500 |
| the estimates' joint law | Gaussian enough. Studentized by each estimand's true SD (the across-replication SD) the band at the oracle critical value covers **0.948** |
| the loss | entirely studentization. With the reported SE at the oracle critical value 2.693 it covers 0.931; the package critical value takes 0.006 more (0.925) |
| why the studentization loses | the SE is correlated with the error. `ey_regimen[always]` (truth 0.625, Kish count of the curve about 37 to 52, `SparseInfluenceWarning` fires): corr(psi_hat - psi, SE) = **-0.52**, SE coefficient of variation 0.073; `always vs never` -0.455. This is the binomial mean-variance coupling of a Wald interval for a probability above 0.5: a high estimate has a small SE. Upper tail beyond 2.68: 0.0095 against a nominal 0.0037 |
| multiplier Monte Carlo | the 2,000 Rademacher draws give the critical value an SD of about 0.034 from the draw alone (SD across replications 0.036 at 2,000 draws, 0.011 at 20,000). That costs 0.0045 coverage (0.925 to 0.9295 at 20,000 draws) |
| a `cleverly` defect | no defect in the band or the SE. The Wald band on the identity scale is the weak link at this n |

## Candidate corrections, read on the same 2,000 fits (post hoc: any choice must be re-run on fresh seeds)

The critical value of a max-t band is invariant to a per-estimand monotone delta-method transform
(each column of the curve is rescaled by its own slope and studentized again), so a transformed band
reuses the same critical value.

| band | package c (2,000 Rademacher) | Rademacher 20,000 | IC bootstrap-t (empirical, restudentized, 4,000) |
| --- | --- | --- | --- |
| identity scale (shipped) | 0.9250 | 0.9295 | 0.9290 |
| logit for the six means, identity contrasts | 0.9335 | 0.9350 | 0.9385 |
| logit means, atanh contrasts | 0.9375 | 0.9390 | 0.9430 |
| arcsine-sqrt means, identity contrasts | 0.9315 (oracle c 0.9335) | | |
| true SD, oracle c (ceiling) | 0.948 | | |

Other critical values read, identity scale: Mammen 20,000 0.9295; Mammen bootstrap-t 0.9285;
Gaussian-multiplier bootstrap-t 0.9260; oracle c 0.931. A bootstrap-t on the fixed curve alone does
not fix the cell: the coupling comes from the plug-in variance, and a scale change is what removes it.

## Related readings

- `X39-band-diagnosis.md` (2026-10): the same signature on the K = 5 three-level band. The estimates
  were fine with true SD (0.945); reported SE lost 0.024; Rademacher draws took 0.005 more.
- `tests/unit/test_band_shortfall_reading.py`: nine red band cells, all with oracle coverage 0.912
  to 0.939. Most are bands over probabilities (survival, regimen means, stratum means).
- The owner closes when "a re-declared cell, with its law or size declared before its run, or a
  small-sample interval correction with its own registered study passes" (`docs/roadmap.md`,
  red-cell owners).
