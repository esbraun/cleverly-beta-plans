# X175 progress

## Current state

- 2026-12-07: auditing (thread "Audit omitted-variable sensitivity (X175)"), pinned cleverly-tmle
  `4e57880a`. C1 `promises.md` written. Probes p01 to p09 run (outputs in `probes/results/`).
  Findings so far: X175-F1 (major, crash: stratum-value benchmark). Candidate minors noted below.
- Scale: route `probes/scale/sens_route.py`; R0 cells for `bound`, `bound_plugin`, `benchmark`
  done; `simulated` and `calibration` running in the cloud thread.
- Scratch: `/tmp/x175` (cell outputs, paper text); delete at the end.
- Next: finish R0 cells, decide R1 cells (runner brief if over an hour), file minors,
  coverage.md, findings review.

## Candidate minors and nits (not yet filed)

- Gaussian outcome-axis calibration of `simulated_confounding` is the marginal correlation times
  sd(Y), which includes the covariate's path through the treatment; UG says "how much the outcome
  changes per standard deviation of it" (p05: W1 1.097 against a conditional 0.998).
- (withdrawn) `BenchmarkResult.rho` carries the sign of psi_short - psi_long, opposite to the
  paper's Remark 8 but the same as DoubleML 0.11.5 `utils/gain_statistics.py:111-122` ("slightly
  different to paper"); the library follows DoubleML, so not a finding.
- `benchmark(covariates=("W1", "W1"))` is accepted and prints "W1, W1".
- `omitted_confounding(cf_y=True)` is accepted as 1; `contour(grid_size=0)` returns an empty grid.
