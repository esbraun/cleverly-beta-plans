# X58b1 pilot record

Pilot commit `0cb5fd5b`, pilot-only seed `9_158_000_058`. Scripts: `x58b1_declared.py` (run) and
`x58b1_declared_report.py` (report). Logs: `step2_report.log`, `declared_report.log`.

## Steps 2 and 4 share a seed (design review m7)

- Step 2 read 5,200 draws per group. Step 4 read each group at its declared budget.
- Both steps used the same pilot seed. The first 400 rows of `crossfit_1500` in the two parts
  directories (`/home/claude/x58b1_step2_parts`, `/home/claude/x58b1_declared_parts`) carry the
  same estimates. Step 4 therefore contains step 2's draws and is not on fresh seeds relative to
  step 2.
- Step 2's predictive model at the declared budgets gave a study-wise 0.913, with five groups
  below target (`step2_report.log`).
- The budgets kept the rev 3.1 expected values of plan 13.6. Step 4 reads 1.000 at those budgets.
- Step 4's figure governs, because its interval half-widths equal the declared run's. At three
  times the data, every positive row lies at least 3.9 sampling SDs inside the band. The
  generated-design pair is the closest.

## Unit count (design review M1)

The report uses `G = 10`: six calibration groups, one type I group, the primary phase and two
negative controls. The pilot does not read the primary phase. Its pass probability, 0.99985 at
1,200 replicates, comes from a bootstrap of the 15,200 `crossfit_1500` replicates (0.9915 at 800).
