# X175 progress

## Current state

- 2026-12-07: audit phase done on pinned cleverly-tmle `4e57880a`. `promises.md` (P1 to P31),
  probes p01 to p13 with outputs in `probes/results/`, `coverage.md` complete except the R1
  surface cell. Findings filed and reviewed: X175-F1 (major, stratum benchmark crash), X175-F2
  (blocker, calibration LP memory; fix owned by X143, thread "Cut sensitivity analysis memory
  (X143)"), X175-F3 (minor docs), X175-F4 (nit). Fix-table entries in TRACKER.
- F1 fix: cleverly-tmle #1028 (branch `claude/x175-f1-stratum-benchmark`), regression test in
  `tests/unit/test_omitted_variable_part_g.py`; implementation review and CI running. Then tell
  the coordinator.
- Scale: R0 cells and both R1 (CatBoost) cells done (`../X143/audit-evidence-X175.md`); the
  first R1 surface run was killed by a machine restart and rerun in full.
- Minors PR: cleverly-tmle #1032 (F3 user-guide sentence, F4 argument checks), reviewed.
- Next: merge #1028 then #1032 on green CI, then close the row. Scratch `/tmp/x175`; delete at the end.

## Candidate minors and nits (filed as X175-F3 and X175-F4)

- Gaussian outcome-axis calibration of `simulated_confounding` is the marginal correlation times
  sd(Y), which includes the covariate's path through the treatment; UG says "how much the outcome
  changes per standard deviation of it" (p05: W1 1.097 against a conditional 0.998).
- (withdrawn) `BenchmarkResult.rho` carries the sign of psi_short - psi_long, opposite to the
  paper's Remark 8 but the same as DoubleML 0.11.5 `utils/gain_statistics.py:111-122` ("slightly
  different to paper"); the library follows DoubleML, so not a finding.
- `benchmark(covariates=("W1", "W1"))` is accepted and prints "W1, W1".
- `omitted_confounding(cf_y=True)` is accepted as 1; `contour(grid_size=0)` returns an empty grid.
