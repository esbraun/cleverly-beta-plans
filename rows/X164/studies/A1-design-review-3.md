# X164 A1: confirmation design review (review 3), 2026-12-09

Reviewer: fresh Opus 5.5 subagent at medium effort, on the Rev 4 branch (plan, `a1_read.py`,
`a1_design.py`, `a1_driver.py`, `_law5.py`) and the pilot in `/tmp/x164/a1pilot`. It ran the
self-test and the design test itself. Verdict: **approved with three should-fix items**. Review 2's
blockers (BL1, BL2), should-fix items (SF1-SF3) and nits (N1-N7) were confirmed resolved.

## Should-fix (all folded into Rev 5)

1. **G3 too strict.** Rev 4 failed a dense cell whose SE-ratio interval lay wholly below 1. At
   R = 6,000 that fires on a true ratio of 0.97 with probability 0.78, so a benign 3% finite-sample
   shortfall on the dense law would route a false F5 major. *Fix:* fail only when coverage
   < 0.935 or the interval lies wholly below 0.93; a cell wholly below 1 (or reaching below 0.93)
   with nominal coverage is red, diagnosed by a declared dense n = 8,000 rung (seeds
   260,000-265,999 and 270,000-275,999) read with the trend rule. Plateau routes major, unclear a
   non-major F5, shrinking or gone continues. Error rates are in the plan (benign paths read
   plateau at most 0.035).
2. **G2 wholly-below-1 cells closed A1 undiagnosed.** A 32,000 cell with nominal coverage and an
   SE-ratio interval wholly below 1 inside the band neither failed G2 nor joined the trend.
   *Fix:* such cells are *suspect* (`G2_suspect_cells`); they block the G2 close and join the
   trend as soft cells; a plateau only in soft cells routes a non-major F5.
3. **G1-no closed A1 despite a 32,000 failure.** *Fix:* G1 no closes A1 only when G2's coverage
   part passes and no cell is unwarned short; otherwise the read continues.

## Nits (folded in)

- W's boundary now matches G2's at 32,000 and above (< 0.935; <= 0.935 at 2,000 and 8,000).
- Completeness checks each horizon-5 cell's successful-fit count against the rung's replicates.
- The plan states that "close A1: slow" is unreachable when an unflagged cell fails at 32,000.
- The plan budgets the conditional 128,000 rung (the pilot's pace routes there with probability
  0.575, about 25 core-hours).
- G3 bias is reported per dense cell (bias / sd), with the cross-fitted SE ratio, not gated.

## Rev 5 checks

`a1_read.py --self-test` on the pilot: every check passes (`a1_selftest_rev5.log`), including the
new dense-red, dense-trend, suspect-cell and G1-no controls and 28 routing cases.
`a1_design.py`: `DESIGN TEST PASS` (`a1_design_rev5.log`).
